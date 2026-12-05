import React, { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { AlertCircle, ArrowDown, ArrowUp, Backpack, Bus, CalendarDays, Check, Compass, Copy, Landmark, Loader2, MapPin, Navigation, Pill, RefreshCw, Square, Utensils } from 'lucide-react';
import { VoiceLanguageChip } from '../../../voice/VoiceLanguageSelect';
import { useVoiceAnchor } from '../../../voice/useVoiceAnchor';
import { setConfirmSlot } from '../../../voice/voiceDock';
import { useToast } from '../../common/UndoToast';
import type { GuidePlace } from '../../../services/guideStream';
import type { ActionCardData, ChatMsg } from '../TourGuidePage';
import { Markdown } from './Markdown';
import { PlaceGrid, SuggestionCard, type SuggestionCardState } from './ReplyCards';
import { failedLine, isRealMessage, isRetryChip, lengthNote, placeholderText, plainText, suggestions, MAX_CHARS, type GuideMode, type SuggestionKind } from './chatModel';
import '../../../styles/desktop-guide.css';

export interface GuideDesktopProps {
  /** The AI Guide screen (not the side panel on another page): the mic sits in the composer. */
  page: boolean;
  micSlotRef?: React.Ref<HTMLDivElement>;
  messages: ChatMsg[];
  historyLoading: boolean;
  input: string;
  onInput: (value: string) => void;
  loading: boolean;
  /** Sends the composer's text, or `text`; `retryOf` replaces the failed question. */
  onSend: (text?: string, retryOf?: string) => void;
  onStop: () => void;
  mode: GuideMode;
  onMode: (mode: GuideMode) => void;
  hasTrip: boolean;
  tripName: string;
  locationName: string;
  conversationRef: React.RefObject<HTMLDivElement | null>;
  followRef: React.RefObject<boolean>;
  onShowPlace: (place: GuidePlace) => void;
  onShowPlaces: (places: GuidePlace[]) => void;
  cardState: (card: ActionCardData) => SuggestionCardState;
  onAddCard: (card: ActionCardData) => void;
  onUseLocation: (question?: string) => void;
  locating: boolean;
  /** Opens the Pro screen, offered beside the too-long note. */
  onUpgrade: () => void;
}

const SUGGESTION_ICONS: Record<SuggestionKind, React.ElementType> = {
  food: Utensils, sights: Landmark, explore: Compass, health: Pill, plan: CalendarDays, travel: Bus, pack: Backpack,
};

const MAX_INPUT_HEIGHT = 6 * 24 + 16; // six lines and the padding

const cardPlace = (card: ActionCardData): GuidePlace | null =>
  typeof card.latitude === 'number' && typeof card.longitude === 'number'
    ? { name: card.title, lat: card.latitude, lng: card.longitude, distance_m: null, rating: null, open_now: null }
    : null;

/** Under a reply. "Show all on map" is only for a list: a single place already has its own on the card. */
const ReplyActions: React.FC<{ text: string; latest: boolean; onAllOnMap?: () => void }> = ({ text, latest, onAllOnMap }) => {
  const [copied, setCopied] = useState(false);
  const { showToast } = useToast();
  useEffect(() => {
    if (!copied) return;
    const t = setTimeout(() => setCopied(false), 1600);
    return () => clearTimeout(t);
  }, [copied]);
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(plainText(text));
      setCopied(true);
    } catch {
      showToast({ message: "Couldn't copy. Select the text instead.", tone: 'error' });
    }
  };
  return (
    <div className="d-gc-actions" data-latest={latest || undefined}>
      <button type="button" onClick={copy}>
        {copied ? <Check className="size-3.5" aria-hidden="true" /> : <Copy className="size-3.5" aria-hidden="true" />}
        <span role="status">{copied ? 'Copied' : 'Copy'}</span>
      </button>
      {onAllOnMap && <button type="button" onClick={onAllOnMap}><MapPin className="size-3.5" aria-hidden="true" /> Show all on map</button>}
    </div>
  );
};

const Dots: React.FC<{ label: string }> = ({ label }) => (
  <div role="status" aria-label={label} className="d-gc-dots"><span /><span /><span /></div>
);

export const GuideDesktop: React.FC<GuideDesktopProps> = ({
  page, micSlotRef, messages, historyLoading, input, onInput, loading, onSend, onStop, mode, onMode, hasTrip, tripName,
  locationName, conversationRef, followRef, onShowPlace, onShowPlaces, cardState, onAddCard, onUseLocation, locating, onUpgrade,
}) => {
  const shown = messages.filter(isRealMessage);
  const empty = shown.length === 0;
  const lastIndex = shown.length - 1;
  const note = lengthNote(input.length);
  const canSend = Boolean(input.trim()) && !loading && input.length <= MAX_CHARS;

  const [away, setAway] = useState(false);
  const [composer, setComposer] = useState<HTMLDivElement | null>(null);
  // The mic's "Listening" and "Heard" lines sit just above the composer on the Guide screen.
  useVoiceAnchor(page ? composer : null, 'above');

  const measure = () => {
    const el = conversationRef.current;
    if (!el || !el.clientHeight) return;
    const atEnd = el.scrollHeight - el.clientHeight - el.scrollTop < 48;
    followRef.current = atEnd;
    setAway(!atEnd);
  };
  // Cards can grow after a reply is in (the itinerary arrives, the panel opens): keep following, or offer the jump.
  const column = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = conversationRef.current;
    if (!el || !column.current) return;
    const observer = new ResizeObserver(() => {
      if (!el.clientHeight) return;
      if (followRef.current) el.scrollTop = el.scrollHeight;
      setAway(el.scrollHeight - el.clientHeight - el.scrollTop >= 48);
    });
    observer.observe(column.current);
    return () => observer.disconnect();
  }, [conversationRef, followRef]);
  const jump = () => {
    const el = conversationRef.current;
    if (!el) return;
    followRef.current = true;
    el.scrollTop = el.scrollHeight;
    setAway(false);
  };

  const box = useRef<HTMLTextAreaElement>(null);
  useLayoutEffect(() => {
    const el = box.current;
    if (!el) return;
    el.style.height = 'auto';
    el.style.height = el.scrollHeight ? `${Math.min(el.scrollHeight, MAX_INPUT_HEIGHT)}px` : '';
  }, [input, page]);

  const submit = () => { if (canSend) onSend(); };
  // Retry with the question still in the box sends the box, so a second failure gives the text back again.
  const retry = (m: ChatMsg) => {
    const question = m.metadata?.retryText;
    if (!question) return;
    if (input.trim() === question) onSend(undefined, m.metadata?.retryOf);
    else onSend(question, m.metadata?.retryOf);
  };

  return (
    <div className={`d-guide d-gc ${page ? 'd-gc-page' : 'd-gc-side'}`}>
      <header className="d-gc-head">
        <div className="d-gc-column">
          <h1>Jarvis</h1>
          <div role="group" aria-label="Guide mode" className="d-gc-mode">
            <button type="button" aria-pressed={mode === 'local'} onClick={() => onMode('local')}
              title={locationName ? `Using your location: ${locationName}` : 'Using your location'}>Local</button>
            {hasTrip && (
              <button type="button" aria-pressed={mode === 'trip'} onClick={() => onMode('trip')} title={tripName || 'Your trip'}>Trip</button>
            )}
          </div>
          {page && <div className="d-gc-voice"><span aria-hidden="true">Voice</span><VoiceLanguageChip className="d-gc-language" /></div>}
        </div>
      </header>

      <div className="d-gc-stage">
        <div ref={conversationRef} className="d-gc-log" role="log" aria-label="Conversation with Jarvis" aria-live="polite" tabIndex={0} onScroll={measure}>
          <div ref={column} className="d-gc-column">
            {empty && historyLoading && <Dots label="Loading your conversation" />}
            {empty && !historyLoading && (
              <div className="d-gc-empty">
                <h2>Where to today?</h2>
                <ul className="d-rise">
                  {suggestions(mode, tripName).map((s) => {
                    const Icon = SUGGESTION_ICONS[s.kind];
                    return (
                      <li key={s.kind}>
                        <button type="button" onClick={() => onSend(s.ask)} disabled={loading}>
                          <Icon className="size-4" aria-hidden="true" /><span>{s.ask}</span>
                        </button>
                      </li>
                    );
                  })}
                </ul>
              </div>
            )}

            {shown.map((m, i) => {
              const isUser = m.role === 'user' || m.sender === 'user';
              const content = m.text || m.content || '';
              if (isUser) return <div key={m.id || i} className="d-gc-user"><div><Markdown content={content} /></div></div>;
              if (m.id?.startsWith('err_')) {
                return (
                  <div key={m.id} className="d-gc-error" role="alert">
                    <AlertCircle className="size-4 shrink-0" aria-hidden="true" />
                    <p>{failedLine(m.metadata?.retryText || '', input)}</p>
                    <button type="button" onClick={() => retry(m)} disabled={loading}><RefreshCw className="size-3.5" aria-hidden="true" /> Retry</button>
                  </div>
                );
              }
              const card = m.card || m.metadata?.card;
              const places = m.metadata?.places || [];
              const point = card?.title ? cardPlace(card) : null;
              const onAllOnMap = places.length > 1 ? () => onShowPlaces(places) : undefined;
              const chips = i === lastIndex ? (m.chips || m.metadata?.chips || []).filter((c) => !isRetryChip(c)) : [];
              return (
                <article key={m.id || i} className="d-gc-reply">
                  {m.streaming && !content ? <Dots label="Jarvis is answering" /> : <div aria-busy={m.streaming || undefined}><Markdown content={content} /></div>}
                  {m.incomplete && (
                    <p className="d-gc-cut">
                      {m.metadata?.error === 'STOPPED' ? 'Stopped. Not saved.' : 'Answer cut off. Not saved.'}
                      {m.metadata?.retryText && <button type="button" onClick={() => retry(m)} disabled={loading}>Retry</button>}
                    </p>
                  )}
                  {!m.streaming && <PlaceGrid places={places} emergency={m.metadata?.emergency} onShowOnMap={onShowPlace} />}
                  {card?.title && (
                    <SuggestionCard card={card} state={cardState(card)} onAdd={() => onAddCard(card)}
                      onShowOnMap={point ? () => onShowPlace(point) : undefined} />
                  )}
                  {i === lastIndex && m.metadata?.needs_location && (
                    <button type="button" className="d-btn d-btn-soft mt-3" onClick={() => onUseLocation(m.metadata?.retryText)} disabled={loading || locating}>
                      {locating
                        ? <><Loader2 className="size-4 animate-spin motion-reduce:animate-none" aria-hidden="true" /> Getting your location…</>
                        : <><Navigation className="size-4" aria-hidden="true" /> Use my location</>}
                    </button>
                  )}
                  {!m.streaming && content && <ReplyActions text={content} latest={i === lastIndex} onAllOnMap={onAllOnMap} />}
                  {chips.length > 0 && (
                    <div className="d-gc-chips">
                      {chips.map((chip) => <button key={chip} type="button" disabled={loading} onClick={() => onSend(chip)}>{chip}</button>)}
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        </div>
        {away && !empty && (
          <button type="button" className="d-gc-jump" onClick={jump}><ArrowDown className="size-4" aria-hidden="true" /> Jump to latest</button>
        )}
      </div>

      <div className="d-gc-foot">
        <div className="d-gc-column">
          {/* The voice Confirm card's place on this screen. */}
          {page && <div ref={setConfirmSlot} data-confirm-slot className="empty:hidden" />}
          <div ref={setComposer}>
            <form className="d-gc-composer" data-over={note?.over || undefined} onSubmit={(e) => { e.preventDefault(); submit(); }}>
              <textarea ref={box} rows={1} value={input} aria-label="Message Jarvis" aria-invalid={note?.over || undefined}
                placeholder={placeholderText(mode, locationName, tripName)}
                onChange={(e) => onInput(e.target.value)}
                onKeyDown={(e) => {
                  // While an input method is composing (Hindi, Bengali), Enter belongs to it.
                  if (e.key !== 'Enter' || e.shiftKey || e.nativeEvent.isComposing) return;
                  e.preventDefault();
                  submit();
                }} />
              <div className="d-gc-tools">
                {page && <div ref={micSlotRef} data-voice-orb="composer" title="Speak in Hindi, Bengali or English. Spoken replies aren't listed in the chat." />}
                {/* Two different elements: if Stop became Send under the same click, the click would send the question again. */}
                {loading
                  ? <button key="stop" type="button" className="d-gc-send" onClick={(e) => { e.preventDefault(); onStop(); }} aria-label="Stop answer" title="Stop"><Square className="size-3.5 fill-current" aria-hidden="true" /></button>
                  : <button key="send" type="submit" className="d-gc-send" disabled={!canSend} aria-label="Send message" title="Send"><ArrowUp className="size-4" aria-hidden="true" /></button>}
              </div>
            </form>
          </div>
          {note
            ? (
              <p className="d-gc-hint" data-over={note.over || undefined} role="status">
                {note.text}
                {note.over && <button type="button" className="d-gc-upgrade" onClick={onUpgrade}>Upgrade</button>}
              </p>
            )
            : <p className="d-gc-hint">Jarvis can be wrong. Check hours before you go.</p>}
        </div>
      </div>
    </div>
  );
};
