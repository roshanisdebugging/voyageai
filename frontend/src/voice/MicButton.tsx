import React, { useCallback, useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { createPortal } from 'react-dom';
import { useLocation, useNavigate } from 'react-router-dom';
import { Keyboard, Loader2, Mic, MicOff } from 'lucide-react';
import { useAuth } from '../auth/AuthContext';
import { useToast } from '../components/common/UndoToast';
import type { VoiceServerMessage } from './voiceMessages';
import { textVoice } from './textVoice';
import { TextVoicePanel, type TextBubble } from './TextVoicePanel';
import { runUiActions, type UiActionHandlers } from './uiActions';
import { clearTurn, recordTurn } from './heardTurn';
import { ConfirmCard } from './ConfirmCard';
import { isReviewShowing, requestSubmitReview, TRIP_CREATED } from './reviewState';
import { useTrip } from '../features/trip/TripContext';
import { useNavigation } from '../context/NavigationContext';
import { useApp } from '../context/AppContext';
import { deviceLocation, useDeviceLocation } from '../services/useDeviceLocation';
import { GoogleMapsAttribution } from '../components/common/GoogleMapsAttribution';
import { useAppDispatch } from '../store/hooks';
import { fetchSavedPlaces } from '../store/reducers/savedPlacesSlice';
import { fetchUserTrips } from '../store/reducers/tripsSlice';
import { wsClient } from '../services/wsClient';
import { getScreenPlace, SAVED_PLACES_CHANGED } from './screenPlace';
import { VoiceLanguageChip } from './VoiceLanguageSelect';
import { useConfirmSlot, useReportConfirm } from './voiceDock';
import { liveStatusFor, type LivePhase, type MicStatus } from './micStatus';
import { canRetryLiveVoice, currentVoiceEngine, loadVoiceEngine, resetVoiceEngine, retryLiveVoice, subscribeVoiceEngine, takeFallbackNotice } from './voiceEngine';
import { askVoiceEngine } from './voiceEngineApi';
import { liveKitVoice } from './livekit/liveKitVoice';
import { useLiveKitVoice } from './livekit/useLiveKitVoice';
import { roundLocation } from './livekit/liveKitMessages';

type Phase = 'idle' | 'starting' | 'recording' | 'waiting' | 'speaking';

// The voice engine (voiceEngine.ts), fixed for a mount of MicButtonInner. "livekit": one tap starts an always-on session
// (livekit/liveKitVoice.ts), the next tap ends it. "text": the button opens a typed input (textVoice.ts), used whenever
// LiveKit can't be. Both send the same messages, so one handler runs ui_actions, the note, the Confirm card and errors.
// A LiveKit failure switches to "text": MicButton remounts the inner component (key), so LIVE never changes in a mount.
// A live session's phase drawn with the button's looks.
const LIVE_LOOK: Record<LivePhase, Phase> = {
  idle: 'idle', connecting: 'starting', reconnecting: 'starting', listening: 'recording', thinking: 'waiting', speaking: 'speaking',
};

const newId = () => `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 7)}`;

type MicPlace = 'shell' | 'wizard';

const MicButtonInner: React.FC<{ raised: boolean; inlineTarget: HTMLElement | null; place: MicPlace; live: boolean }> = ({ raised, inlineTarget, place, live: LIVE }) => {
  const engine = LIVE ? liveKitVoice : textVoice;
  const location = useLocation();
  const navigate = useNavigate();
  const { currentTrip, trips, setCurrentTripId, refetchItinerary, fetchPackageData } = useTrip();
  // The device's current location, sent with a typed turn for "how far is X"; read when the app opens
  const deviceLoc = useDeviceLocation();
  // LiveKit engine only (does nothing otherwise): its state, and the context it sends to the agent.
  const live = useLiveKitVoice(LIVE, { pathname: location.pathname, tripId: currentTrip?.id ?? null, location: deviceLoc.reading ?? null });
  const { setMapFocusTarget } = useNavigation();
  const { openSwapAssistant } = useApp();
  const dispatch = useAppDispatch();
  // The message handler is subscribed once: read the latest trips / setters through a ref.
  const tripApiRef = useRef({ trips, currentTrip, setCurrentTripId, setMapFocusTarget, refetchItinerary, fetchPackageData, openSwapAssistant, dispatch });
  useEffect(() => {
    tripApiRef.current = { trips, currentTrip, setCurrentTripId, setMapFocusTarget, refetchItinerary, fetchPackageData, openSwapAssistant, dispatch };
  }, [trips, currentTrip, setCurrentTripId, setMapFocusTarget, refetchItinerary, fetchPackageData, openSwapAssistant, dispatch]);
  const { showToast } = useToast();
  const [note, setNote] = useState<string | null>(null);
  const [noteAttribution, setNoteAttribution] = useState<string | null>(null);
  // Step 4: the Confirm card ({id, summary} from the server); Confirm == saying "haan".
  const [confirmCard, setConfirmCard] = useState<{ id: string; summary: string; title?: string } | null>(null);
  const [confirmBusy, setConfirmBusy] = useState(false);
  const confirmKindRef = useRef<'confirm' | 'cancel' | null>(null);
  const confirmSlot = useConfirmSlot(); // desktop: the card's own place in the assistant panel
  const noteTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => () => { if (noteTimerRef.current) clearTimeout(noteTimerRef.current); }, []);
  const conversationId = useRef(`conv_${newId()}`);

  // Text engine: the input's panel. After a failed live session it opens by itself and says why.
  const [textOpen, setTextOpen] = useState(false);
  const [textBusy, setTextBusy] = useState(false);
  const [draft, setDraft] = useState('');
  const [bubble, setBubble] = useState<TextBubble | null>(null);
  const [panelConfirmSlot, setPanelConfirmSlot] = useState<HTMLElement | null>(null);
  useReportConfirm(Boolean(confirmCard) && !panelConfirmSlot);
  const sentRef = useRef('');
  useEffect(() => {
    if (LIVE) return;
    const why = takeFallbackNotice();
    if (!why) return;
    setBubble({ tone: 'info', text: why });
    setTextOpen(true);
  }, [LIVE]);

  // Users see the message as a toast; the technical why is only in the console (see the "error" handler).
  const report = useCallback((message: string) => {
    showToast({ message, tone: 'error' });
  }, [showToast]);

  // Step 5: reload what a voice change touched (the open screen updates without a manual reload).
  const refresh = useCallback((what: 'itinerary' | 'expenses' | 'saved_places') => {
    const api = tripApiRef.current;
    const tripId = api.currentTrip?.id;
    if (what === 'itinerary' && tripId) {
      void api.refetchItinerary(tripId);
      // The trip itself may have changed too (its budget: voice set_trip_budget / optimize_budget).
      void api.dispatch(fetchUserTrips({ force: true }));
    }
    else if (what === 'expenses' && tripId) void api.fetchPackageData(tripId);
    else if (what === 'saved_places') {
      void api.dispatch(fetchSavedPlaces({ force: true }));
      window.dispatchEvent(new Event(SAVED_PLACES_CHANGED));
    }
  }, []);

  // ui_action handlers shared by voice replies and Confirm-button results.
  const handlers = useCallback((): UiActionHandlers => ({
    navigate: (to) => navigate(to),
    // Step 3: "Hawa Mahal dikhao" -> the map shows a pin and the distance (the navigate to /map follows).
    mapFocus: ({ lat, lng, name, placeId }) => tripApiRef.current.setMapFocusTarget({
      id: placeId || `voice-${lat}-${lng}`, name, coordinates: [lat, lng], zoom: 15, highlight: true, pin: true,
    }),
    // "Hawa Mahal ke paas restaurant": the places become the map's markers and cards (navigate to /map follows).
    mapResults: ({ title, places }) => tripApiRef.current.setMapFocusTarget({
      id: `voice-results-${Date.now()}`, name: title, coordinates: [places[0].lat, places[0].lng],
      results: { title, places },
    }),
    // Only an ID from the user's own loaded trips; anything else is ignored.
    openTrip: (tripId) => {
      if (!tripApiRef.current.trips.some((t) => t.id === tripId)) return false;
      tripApiRef.current.setCurrentTripId(tripId);
      return true;
    },
    // Step 4: the filled, editable review page (the existing wizard); "haan" presses its Proceed.
    openReview: (prefill) => navigate('/trips/new', { state: { prefill } }),
    submitReview: requestSubmitReview,
    // Step 5: the existing swap sheet for the open trip's activity; the sheet's own Confirm applies it.
    // Only for one of the user's own loaded trips (the voice action may name a trip that isn't the open one).
    openSwap: ({ tripId, activityId, activityName, dayNumber }) => {
      const trip = tripApiRef.current.trips.find((t) => t.id === tripId);
      if (!trip) return;
      tripApiRef.current.openSwapAssistant({
        tripId: trip.id, activityId, activityName, selectedDay: dayNumber, destination: trip.destination?.name,
      });
    },
    refresh,
    // Small actions: Undo (tap only, 5 s) runs the allowlisted /ws/app action, then reloads the screen.
    undoToast: ({ message, action, payload }) => showToast({
      message,
      undo: async () => {
        await wsClient.sendRequest(action, payload);
        refresh(action === 'trips:set_activity_done' ? 'itinerary' : 'saved_places');
      },
    }),
  }), [navigate, refresh, showToast]);

  // The transcript strip listens beside the handler below: display only, cleared on logout.
  useEffect(() => {
    const off = engine.onMessage(recordTurn);
    return () => { off(); clearTurn(); };
  }, [engine]);

  // Server messages
  useEffect(() => {
    return engine.onMessage((msg: VoiceServerMessage) => {
      if (msg.type === 'transcript') {
        // The turn continues: the reply follows.
      } else if (msg.type === 'reply') {
        // Echo mode (the transport test): no itinerary, ui_actions or Confirm card on the LiveKit path. The echo agent
        // sends none; anything that still arrives is logged and dropped, never acted on.
        if (LIVE && liveKitVoice.getState().echo) {
          console.warn('[voice] echo mode: a reply message was ignored', { turnId: msg.turn_id, action: msg.action });
          return;
        }
        const turnId = msg.turn_id;
        // Why a turn failed (LLM / tool): the reason is in the console, not just "error".
        if (msg.action === 'error') {
          console.error('[voice] turn failed', {
            turnId, action: msg.action, error_code: msg.error_code, error_detail: msg.error_detail,
            llm_ms: msg.llm_ms,
          });
        }
        // Step 4: a reply with a pending confirmation shows the Confirm card; any other reply closes it.
        const pc = msg.pending_confirmation;
        setConfirmCard(pc && typeof pc.id === 'string' && typeof pc.summary === 'string'
          ? { id: pc.id, summary: pc.summary.slice(0, 1500), title: typeof pc.title === 'string' ? pc.title.slice(0, 60) : undefined }
          : null);
        setConfirmBusy(false);
        // A note (e.g. "Details badal sakti hain.") is shown as small text for a few seconds, never spoken.
        if (noteTimerRef.current) clearTimeout(noteTimerRef.current);
        setNote(typeof msg.note === 'string' && msg.note ? msg.note.slice(0, 120) : null);
        setNoteAttribution(msg.note && msg.note_attribution === 'Google Maps' ? 'Google Maps' : null);
        if (msg.note) noteTimerRef.current = setTimeout(() => setNote(null), 6000);
        // Step 2: run the agent's ui_actions (e.g. open the map).
        runUiActions(msg.ui_actions, handlers());
        if (LIVE) return; // the agent speaks it on its own audio track (liveKitVoice tracks speaking / listening)
        setTextBusy(false);
        setBubble(msg.reply_text ? { tone: 'reply', text: msg.reply_text } : null);
      } else if (msg.type === 'confirm_result') {
        if (LIVE && liveKitVoice.getState().echo) return;   // echo mode: no confirmations
        // Answer to the Confirm / Cancel buttons.
        const kind = confirmKindRef.current;
        confirmKindRef.current = null;
        setConfirmBusy(false);
        setConfirmCard(null);
        if (msg.ok && kind === 'confirm') {
          runUiActions(msg.ui_actions, handlers());
          // Steps 5/6: a confirmed expense / rebuild / smart change says what happened (the trip wizard shows its own progress).
          if (msg.reply_text && !(msg.ui_actions || []).some((a) => a.type === 'submit_review')) showToast({ message: msg.reply_text });
        } else if (msg.ok && kind === 'cancel') {
          report(msg.reply_text || 'Okay, nothing changed.');
        } else if (!msg.ok && kind === 'confirm') {
          report(msg.reply_text || 'Nothing to confirm any more.');
        }
      } else if (msg.type === 'error') {
        console.error('[voice] error', { code: msg.code, message: msg.message, detail: msg.detail, turnId: msg.turn_id });
        if (LIVE) {
          report(msg.message); // the session goes on (liveKitVoice handles its own state)
          return;
        }
        setTextBusy(false);
        setBubble({ tone: 'error', text: msg.message });
        setDraft((d) => d || sentRef.current); // the words come back, to send again
        setTextOpen(true);
      } else if (msg.type === 'live_info') {
        // LiveKit: a reply whose voice failed is shown as text (and once, "Voice replies unavailable, showing text").
        showToast({ message: msg.text, durationMs: Math.min(12_000, 4_000 + msg.text.length * 40) });
      }
    });
  }, [report, handlers, showToast, engine, LIVE]);

  // Step 4: the wizard created the trip (Proceed by tap or by voice): the voice draft goes too.
  useEffect(() => {
    const onCreated = () => {
      setConfirmCard(null);
      engine.draftDone(conversationId.current);
    };
    window.addEventListener(TRIP_CREATED, onCreated);
    return () => window.removeEventListener(TRIP_CREATED, onCreated);
  }, [engine]);

  const onConfirmTap = () => {
    if (!confirmCard || confirmBusy) return;
    confirmKindRef.current = 'confirm';
    setConfirmBusy(true);
    if (!engine.confirm(conversationId.current, confirmCard.id, currentTrip?.id ?? null)) {
      setConfirmBusy(false);
      confirmKindRef.current = null;
      report('Voice connection lost. Tap Proceed on the review page instead.');
    }
  };
  const onCancelTap = () => {
    if (!confirmCard || confirmBusy) return;
    confirmKindRef.current = 'cancel';
    setConfirmBusy(true);
    if (!engine.cancel(conversationId.current, confirmCard.id)) {
      setConfirmBusy(false);
      setConfirmCard(null);
      confirmKindRef.current = null;
    }
  };

  // Close the voice session when the button goes away (logout, leaving the app).
  useEffect(() => () => engine.close(), [engine]);

  const handleTap = () => {
    void deviceLocation.ensureFresh(); // re-read if older than a minute (never blocks)
    if (LIVE) liveKitVoice.toggle(); // start the session (mic stays on) or end it
    else setTextOpen((open) => !open);
  };

  const onTextSend = () => {
    // Step 4: on the wizard's review step the agent must know that "haan" means Proceed.
    const screen = location.pathname === '/trips/new' && isReviewShowing() ? '/trips/new#review' : location.pathname;
    const sent = textVoice.send(conversationId.current, draft, {
      screen, trip_id: currentTrip?.id ?? null, location: roundLocation(deviceLoc.reading),
      screen_place: location.pathname.startsWith('/details/') ? getScreenPlace() : null,
    });
    if (!sent) return;
    sentRef.current = draft;
    setDraft('');
    setBubble(null);
    setTextBusy(true);
  };

  const label = !LIVE ? (textOpen ? 'Close the text input' : 'Type to the assistant')
    : live.phase === 'idle' ? 'Start voice. The mic stays on until you tap again.'
    : live.phase === 'connecting' ? 'Connecting'
    : `Mic on, ${live.phase}. Tap to turn the mic off.`;
  // The pill next to the mic: it shows for the whole session ("Mic on · ..."), then why it ended for a few seconds.
  // A notice (a device change, playback blocked, why it ended) shows over the session's phase for its few seconds.
  const status: MicStatus | null = LIVE ? live.notice ?? liveStatusFor(live.phase) : null;
  const look: Phase = LIVE ? LIVE_LOOK[live.phase] : textBusy ? 'waiting' : 'idle';
  const liveOn = LIVE && live.phase !== 'idle';

  const inline = inlineTarget !== null;
  // The wizard has no bottom nav: sit above its Proceed button, and above the Confirm card while it shows.
  const micBottom = place === 'wizard'
    ? `calc(env(safe-area-inset-bottom, 0px) + ${confirmCard && !textOpen ? 236 : 104}px + var(--voice-strip-h, 0px))`
    : `calc(var(--bottom-nav-h) + env(safe-area-inset-bottom, 0px) + ${raised ? 80 : 12}px + var(--voice-strip-h, 0px))`;
  const button = (
    <button
      type="button"
      onClick={handleTap}
      aria-label={label}
      title={label}
      aria-pressed={LIVE ? liveOn : undefined}
      aria-expanded={LIVE ? undefined : textOpen}
      data-voice-state={look}
      // A live session stays tappable (to turn the mic off) except while it connects.
      disabled={LIVE && live.phase === 'connecting'}
      className={`${inline ? 'size-11 shrink-0 rounded-lg' : 'fixed z-[var(--z-floating)] right-4 size-14 rounded-full shadow-lg'}${LIVE && inline ? ' relative' : ''} flex flex-col items-center justify-center press-scale transition-colors disabled:cursor-wait ${
        look === 'recording'
          ? 'bg-rose-600 text-white ring-4 ring-rose-300/60 animate-pulse'
          : look === 'speaking'
          ? 'bg-[#355F58] dark:bg-emerald-600 text-white ring-4 ring-[#355F58]/30 dark:ring-emerald-400/30'
          : 'bg-white dark:bg-zinc-900 text-[#355F58] dark:text-emerald-400 border border-[#D9DEDA] dark:border-zinc-700'
      }`}
      style={inline ? undefined : { bottom: micBottom }}
    >
      {liveOn && (
        // Live session: a red dot on the button in every state, so it is always clear the mic is on.
        <span data-mic-on className="absolute -top-0.5 -right-0.5 size-3 rounded-full bg-rose-600 ring-2 ring-white dark:ring-zinc-900" aria-hidden="true" />
      )}
      {look === 'recording' ? (
        <Mic className="size-5 fill-current" aria-hidden="true" /> // Listening: a filled mic (the tap stops it)
      ) : look === 'speaking' ? (
        <span className="flex items-center gap-[3px]" aria-hidden="true">
          {[0, 150, 300, 450].map((delay) => (
            <span key={delay} className="voice-wave-bar" style={{ animationDelay: `${delay}ms` }} />
          ))}
        </span>
      ) : !LIVE ? (
        <Keyboard className={inline ? 'size-5' : 'size-6'} aria-hidden="true" />
      ) : look === 'idle' ? (
        live.notice?.tone === 'error'
          ? <MicOff className={inline ? 'size-5' : 'size-6'} aria-hidden="true" />
          : <Mic className={inline ? 'size-5' : 'size-6'} aria-hidden="true" />
      ) : (
        <Loader2 className="w-6 h-6 animate-spin" aria-hidden="true" />
      )}
    </button>
  );

  const noteText = note && <>{note}{noteAttribution && <GoogleMapsAttribution className="block mt-0.5" />}</>;

  return (
    <>
      {!LIVE && textOpen && (
        <TextVoicePanel
          value={draft}
          onChange={setDraft}
          onSend={onTextSend}
          onClose={() => setTextOpen(false)}
          onRetryVoice={canRetryLiveVoice() ? retryLiveVoice : undefined}
          busy={textBusy}
          bubble={bubble}
          note={noteText}
          confirmSlotRef={setPanelConfirmSlot}
          floating={!inline}
          bottom={inline ? undefined : `calc(${micBottom} + 64px)`}
        />
      )}
      {confirmCard && (
        <ConfirmCard
          summary={confirmCard.summary}
          title={confirmCard.title}
          busy={confirmBusy}
          onConfirm={onConfirmTap}
          onCancel={onCancelTap}
          bottom={place === 'wizard' ? 'calc(env(safe-area-inset-bottom, 0px) + 12px)' : undefined}
          container={panelConfirmSlot ?? confirmSlot}
        />
      )}
      {noteText && (LIVE || !textOpen) && (
        <p
          role="status"
          data-voice-note
          className="fixed z-[var(--z-floating)] right-4 max-w-[220px] px-2.5 py-1 rounded-lg bg-white/95 dark:bg-zinc-900/95 border border-[#D9DEDA] dark:border-zinc-700 text-[11px] text-[#5F6863] dark:text-zinc-400 shadow-sm"
          // The map sets --mic-note-bottom so the note stays off Google's attribution.
          style={{ bottom: `var(--mic-note-bottom, calc(${micBottom} + 64px))` }}
        >
          {noteText}
        </p>
      )}
      {LIVE && live.echo && (
        // Echo mode: never confused with the real assistant. Shown from the first sign of it (the engine answer, the
        // token or the agent), in and out of a session.
        <div
          data-echo-badge
          role="status"
          className={`fixed z-[var(--z-floating)] px-2.5 py-1 rounded-md bg-red-600 text-white text-[11px] font-extrabold tracking-wider uppercase shadow-lg ring-2 ring-white/80 pointer-events-none ${inline ? 'left-1/2 -translate-x-1/2' : 'right-4'}`}
          style={inline ? { top: 'calc(env(safe-area-inset-top, 0px) + 8px)' } : { bottom: `calc(${micBottom} + 64px)` }}
        >
          Echo mode · {live.echo}
        </div>
      )}
      {LIVE && live.heard && (
        // What the always-on mic picked up, for about 3 s.
        <HeardLine
          key={live.heard.id}
          text={live.heard.text}
          className={inline ? 'left-1/2 -translate-x-1/2' : 'right-4'}
          style={inline ? { top: 'calc(env(safe-area-inset-top, 0px) + 52px)' } : { bottom: `calc(${micBottom} + 104px)` }}
        />
      )}
      {status && (
        <MicStatusPill
          status={status}
          // Floating mic: left of it (in place of the language chip). Inline mic (Guide, map): top centre of the screen.
          className={inline ? 'left-1/2 -translate-x-1/2' : ''}
          style={inline
            ? { top: 'calc(env(safe-area-inset-top, 0px) + 12px)' }
            : { right: 'calc(1rem + 3.5rem + 0.5rem)', bottom: `calc(${micBottom} + 0.75rem)` }}
        />
      )}
      {/* The voice language (Auto / हिन्दी / English), left of the floating mic; also in More > Voice language. */}
      {!inline && !status && (
        <VoiceLanguageChip
          className="fixed z-[var(--z-floating)]"
          style={{ right: 'calc(1rem + 3.5rem + 0.5rem)', bottom: `calc(${micBottom} + 0.375rem)` }}
        />
      )}
      {inlineTarget ? createPortal(button, inlineTarget) : button}
    </>
  );
};

const PILL_TONE: Record<MicStatus['tone'], string> = {
  starting: 'bg-white text-[#355F58] border-[#D9DEDA] dark:bg-zinc-900 dark:text-emerald-300 dark:border-zinc-700',
  listening: 'bg-rose-50 text-rose-700 border-rose-300 dark:bg-rose-950 dark:text-rose-200 dark:border-rose-800',
  processing: 'bg-amber-50 text-amber-800 border-amber-300 dark:bg-amber-950 dark:text-amber-200 dark:border-amber-800',
  speaking: 'bg-emerald-50 text-[#355F58] border-emerald-300 dark:bg-emerald-950 dark:text-emerald-200 dark:border-emerald-800',
  error: 'bg-rose-600 text-white border-rose-700 dark:bg-rose-700 dark:border-rose-500',
  info: 'bg-white text-[#5F6863] border-[#D9DEDA] dark:bg-zinc-900 dark:text-zinc-300 dark:border-zinc-700',
};

/** LiveKit engine: "Heard: <words>", fading out after about 3 s (liveKitVoice clears it at 3 s). */
const HeardLine: React.FC<{ text: string; className?: string; style?: React.CSSProperties }> = ({ text, className = '', style }) => {
  const [fading, setFading] = useState(false);
  useEffect(() => {
    const t = setTimeout(() => setFading(true), 2_400);
    return () => clearTimeout(t);
  }, []);
  return (
    <p
      data-voice-heard
      className={`fixed z-[var(--z-floating)] max-w-[min(280px,calc(100vw-2rem))] px-2.5 py-1 rounded-lg bg-white/95 dark:bg-zinc-900/95 border border-[#D9DEDA] dark:border-zinc-700 text-[11px] text-[#1F2522] dark:text-zinc-200 shadow-sm pointer-events-none transition-opacity duration-500 ${fading ? 'opacity-0' : 'opacity-100'} ${className}`}
      style={style}
    >
      <span className="font-semibold">Heard: </span>{text}
    </p>
  );
};

/** The mic's state in words (not only a colour): listening / thinking / speaking, or what went wrong. */
const MicStatusPill: React.FC<{ status: MicStatus; className?: string; style?: React.CSSProperties }> = ({ status, className = '', style }) => (
  <div
    role={status.tone === 'error' ? 'alert' : 'status'}
    aria-live={status.tone === 'error' ? 'assertive' : 'polite'}
    data-mic-status={status.tone}
    className={`fixed z-[var(--z-floating)] flex items-center gap-2 px-3 py-1.5 rounded-full border shadow-md text-xs font-semibold max-w-[min(280px,calc(100vw-6rem))] pointer-events-none ${PILL_TONE[status.tone]} ${className}`}
    style={style}
  >
    {status.tone === 'listening' ? (
      <span className="relative flex size-2.5 shrink-0" aria-hidden="true">
        <span className="absolute inline-flex size-full rounded-full bg-rose-500 opacity-75 animate-ping motion-reduce:animate-none" />
        <span className="relative inline-flex size-2.5 rounded-full bg-rose-600 dark:bg-rose-400" />
      </span>
    ) : status.tone === 'speaking' ? (
      <span className="flex items-center gap-[2px] h-3 shrink-0" aria-hidden="true">
        {/* .voice-wave-bar is unlayered CSS, so the smaller size goes inline (a utility class would lose). */}
        {[0, 150, 300].map((delay) => <span key={delay} className="voice-wave-bar" style={{ animationDelay: `${delay}ms`, height: 12, width: 2 }} />)}
      </span>
    ) : status.tone === 'error' || status.tone === 'info' ? (
      <MicOff className="size-3.5 shrink-0" aria-hidden="true" />
    ) : (
      <Loader2 className="size-3.5 shrink-0 animate-spin motion-reduce:animate-none" aria-hidden="true" />
    )}
    <span className={`${status.tone === 'error' ? '' : 'whitespace-nowrap'} tabular-nums leading-snug`}>{status.text}</span>
  </div>
);

/**
 * Only after login. `raised` stacks it above the floating AI button when that one is shown; `place` is "wizard" on
 * the full-screen trip wizard. Mounted once above the routes (see micLayout.tsx), so page changes keep the session.
 */
export const MicButton: React.FC<{ raised?: boolean; inlineTarget?: HTMLElement | null; place?: MicPlace }> = ({
  raised = true,
  inlineTarget = null,
  place = 'shell',
}) => {
  const { isAuthenticated, authUser } = useAuth();
  const engineKind = useSyncExternalStore(subscribeVoiceEngine, currentVoiceEngine);
  const userId = authUser?.id ?? null;
  // Step 10: which mic this user gets (voiceEngine.ts), asked once after login; forgotten on logout.
  useEffect(() => {
    if (!isAuthenticated || !userId) {
      resetVoiceEngine();
      return;
    }
    void loadVoiceEngine(userId, askVoiceEngine);
  }, [isAuthenticated, userId]);
  // engineKind null = still asking (at most 4 s): nothing drawn yet.
  return isAuthenticated && engineKind
    ? <MicButtonInner key={engineKind} live={engineKind === 'livekit'} raised={raised} inlineTarget={inlineTarget} place={place} />
    : null;
};
