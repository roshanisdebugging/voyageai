/**
 * DEV ONLY: /dev/livekit-brain-test (not linked in the app, not in production builds). Until the echo work this was
 * /dev/livekit-test; that path is now the transport test page (LiveKitTestPage.tsx). Kept unchanged, reachable here,
 * until the trip / brain path is rebuilt.
 * Pick a trip (optional), tap once → token (the trip is ownership-checked there) → join room → mic on.
 * The agent (backend/livekit_voice/agent.py) detects speech, sends each utterance's transcript on the
 * topic "transcript" (Sarvam; OpenAI too with STT_COMPARE=1), then the voice brain's reply on "reply":
 * {"type": "reply_meta", "id", reply_text, ui_actions, action, note, pending_confirmation, ...} or
 * {"type": "error", "id", "stage": "brain", "code"}. Shown here as text; ui_actions are not run.
 * Step 5: the agent speaks the reply on its own audio track (played through the <audio> element below), and
 * sends {"type": "reply_audio", "id", "tts_ms", "tts_error"} on "reply" when the audio starts or TTS fails.
 * Separate from the push-to-talk voice (MicButton, /ws/voice): shares no code with it.
 */
import React, { useEffect, useRef, useState } from 'react';
import { LocalAudioTrack, Room, RoomEvent, Track, createAudioAnalyser } from 'livekit-client';
import type { Participant } from 'livekit-client';
import { getApiBaseUrl, getAuthHeaders, getDefaultFetchOptions } from '../../config/apiConfig';

type TokenResponse = { url: string; token: string; room: string; trip_id: string | null };
type TripOption = { id: string; title?: string; destination?: { name?: string } | null; startDate?: string; endDate?: string };
type SttResult = { text: string; language: string | null; seconds: number | null; error: string | null; echo?: boolean };
type TranscriptMessage = { type: 'transcript'; id: string; results: Record<string, SttResult | undefined> };
// The same field names as /ws/voice's "reply" (voiceSocket.ts), without the audio fields.
type ReplyMeta = {
  type: 'reply_meta';
  id: string;
  ids?: string[]; // a split utterance answered as one turn
  reply_text: string;
  ui_actions?: Array<{ type: string; [key: string]: unknown }>;
  action?: string;
  llm_ms?: number;
  tool_ms?: number;
  note?: string | null;
  note_attribution?: string;
  pending_confirmation?: { id: string; summary: string; title?: string } | null;
  error_code?: string;
  error_detail?: string;
};
type BrainError = { type: 'error'; id: string; stage: 'brain'; code?: string };
type ReplyMessage = ReplyMeta | BrainError;
type ReplyAudio = { type: 'reply_audio'; id: string; tts_ms: number; tts_error: string | null };

const PROVIDERS = [['sarvam', 'Sarvam'], ['openai', 'OpenAI']] as const;
const decoder = new TextDecoder();

const ResultCell: React.FC<{ r?: SttResult }> = ({ r }) => {
  if (!r) return <div className="text-gray-400">—</div>;
  if (r.error) return <div className="text-red-600">error: {r.error}</div>;
  return (
    <div>
      <div>{r.text || <span className="text-gray-400">(nothing heard)</span>}</div>
      <div className="text-xs opacity-60">
        {r.seconds !== null ? `${r.seconds.toFixed(2)} s` : ''}
        {r.echo ? ' · (echo of the hint)' : ''}
      </div>
    </div>
  );
};

const ReplyBox: React.FC<{ r: ReplyMessage; audio?: ReplyAudio }> = ({ r, audio }) => {
  if (r.type === 'error') {
    return <div className="text-red-600">brain error{r.code ? `: ${r.code}` : ''}</div>;
  }
  return (
    <div className="space-y-1">
      <div>
        <span className="font-semibold">Reply: </span>
        {r.reply_text || <span className="text-gray-400">(empty)</span>}
      </div>
      <div className="text-xs opacity-70">
        action {r.action ?? '—'} · llm {r.llm_ms ?? 0} ms · tool {r.tool_ms ?? 0} ms
        {r.ids && r.ids.length > 1 ? ` · one turn for ${r.ids.join(' + ')}` : ''}
      </div>
      {audio && (
        <div className={`text-xs ${audio.tts_error ? 'text-red-600' : 'opacity-70'}`}>
          {audio.tts_error ? `voice failed: ${audio.tts_error}` : `voice: tts ${audio.tts_ms} ms`}
        </div>
      )}
      {r.ui_actions && r.ui_actions.length > 0 && (
        <pre className="whitespace-pre-wrap rounded bg-gray-100 p-2 text-xs">ui_actions {JSON.stringify(r.ui_actions, null, 1)}</pre>
      )}
      {r.note && (
        <div className="text-xs italic opacity-80">
          note: {r.note}
          {r.note_attribution ? ` (${r.note_attribution})` : ''}
        </div>
      )}
      {r.pending_confirmation && (
        <div className="rounded border border-amber-400 bg-amber-50 p-2 text-xs">
          Needs confirmation{r.pending_confirmation.title ? ` · ${r.pending_confirmation.title}` : ''}: {r.pending_confirmation.summary}
          <span className="opacity-60"> (Confirm/Cancel buttons come at the hardening step)</span>
        </div>
      )}
      {r.error_code && <div className="text-xs text-red-600">brain error_code {r.error_code}</div>}
    </div>
  );
};

const LiveKitBrainTestPage: React.FC = () => {
  const [lines, setLines] = useState<string[]>([]);
  const [rows, setRows] = useState<TranscriptMessage[]>([]);
  const [replies, setReplies] = useState<Record<string, ReplyMessage>>({});
  const [voices, setVoices] = useState<Record<string, ReplyAudio>>({});
  const [agentSpeaking, setAgentSpeaking] = useState(false);
  const [audioBlocked, setAudioBlocked] = useState(false);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const [trips, setTrips] = useState<TripOption[]>([]);
  const [tripId, setTripId] = useState('');
  const [busy, setBusy] = useState(false);
  const [level, setLevel] = useState(0); // 0..1
  const roomRef = useRef<Room | null>(null);
  const meterRef = useRef<number | null>(null);
  const cleanupAnalyserRef = useRef<(() => Promise<void>) | null>(null);
  const listRef = useRef<HTMLDivElement | null>(null);
  // Sarvam always; OpenAI only once a row has it (agent started with STT_COMPARE=1).
  const columns = PROVIDERS.filter(([key]) => key === 'sarvam' || rows.some((row) => row.results[key]));
  const grid = columns.length > 1 ? 'grid-cols-[4.5rem_1fr_1fr]' : 'grid-cols-[4.5rem_1fr]';

  const log = (msg: string) =>
    setLines((prev) => [...prev, `${new Date().toLocaleTimeString()}  ${msg}`]);

  // The user's trips for the picker (the server checks ownership again when the token is made).
  useEffect(() => {
    fetch(`${getApiBaseUrl()}/api/trips`, getDefaultFetchOptions())
      .then((res) => (res.ok ? res.json() : Promise.reject(new Error(`trips: ${res.status}`))))
      .then((list: TripOption[]) => setTrips(Array.isArray(list) ? list : []))
      .catch((err: Error) => log(`could not load trips (${err.message})`));
  }, []);

  // Newest row is at the bottom: keep it in view.
  useEffect(() => {
    if (listRef.current) listRef.current.scrollTop = listRef.current.scrollHeight;
  }, [rows, replies, voices]);

  // Leave the room and stop the meter when the page closes.
  useEffect(() => () => {
    if (meterRef.current !== null) window.clearInterval(meterRef.current);
    void cleanupAnalyserRef.current?.();
    void roomRef.current?.disconnect();
  }, []);

  // Everything happens inside the click (browser autoplay / mic rules).
  const start = async () => {
    setBusy(true);
    try {
      log('fetching token…');
      const res = await fetch(`${getApiBaseUrl()}/api/voice/token`, {
        ...getDefaultFetchOptions(),
        method: 'POST',
        headers: { ...getAuthHeaders(), 'Content-Type': 'application/json' },
        body: JSON.stringify({ trip_id: tripId || null }),
      });
      if (!res.ok) {
        const why = res.status === 401 ? ' (log in first)' : res.status === 404 ? ' (trip not found)' : '';
        throw new Error(`token request failed: ${res.status}${why}`);
      }
      const { url, token, room: roomName, trip_id: checkedTrip } = (await res.json()) as TokenResponse;
      log(`room ${roomName}, trip ${checkedTrip ?? 'none'}`);

      const room = new Room();
      roomRef.current = room;
      room
        .on(RoomEvent.ParticipantConnected, (p) => log(`joined: ${p.identity}`))
        .on(RoomEvent.ParticipantDisconnected, (p) => log(`left: ${p.identity}`))
        .on(RoomEvent.Disconnected, (reason) => log(`disconnected (${reason ?? 'unknown'})`))
        .on(RoomEvent.DataReceived, (payload, _participant, _kind, topic) => {
          if (topic !== 'transcript' && topic !== 'reply') return;
          try {
            const msg = JSON.parse(decoder.decode(payload)) as TranscriptMessage | ReplyMessage | ReplyAudio;
            if (topic === 'transcript' && msg.type === 'transcript') setRows((prev) => [...prev, msg]);
            if (topic === 'reply' && (msg.type === 'reply_meta' || msg.type === 'error')) {
              setReplies((prev) => ({ ...prev, [msg.id]: msg }));
            }
            if (topic === 'reply' && msg.type === 'reply_audio') {
              setVoices((prev) => ({ ...prev, [msg.id]: msg }));
            }
          } catch {
            log(`could not read a ${topic} message`);
          }
        })
        // Step 5: the agent's voice track -> the page's <audio> element (the tap above unlocked autoplay).
        .on(RoomEvent.TrackSubscribed, (track, _pub, participant) => {
          if (track.kind !== Track.Kind.Audio || !audioRef.current) return;
          track.attach(audioRef.current);
          log(`playing ${participant.identity}'s audio`);
        })
        .on(RoomEvent.TrackUnsubscribed, (track) => {
          if (track.kind === Track.Kind.Audio) track.detach();
        })
        .on(RoomEvent.ActiveSpeakersChanged, (speakers: Participant[]) => {
          setAgentSpeaking(speakers.some((p) => p.identity !== room.localParticipant.identity));
        })
        .on(RoomEvent.AudioPlaybackStatusChanged, () => setAudioBlocked(!room.canPlaybackAudio));

      await room.connect(url, token);
      log('connected');
      await room.startAudio(); // unlock audio playback (the agent's voice)
      await room.localParticipant.setMicrophoneEnabled(true); // stays on, no push-to-talk
      log('mic on, talk now');

      // Level meter from the local mic track.
      const mic = room.localParticipant.getTrackPublication(Track.Source.Microphone)?.track;
      if (mic instanceof LocalAudioTrack) {
        const { calculateVolume, cleanup } = createAudioAnalyser(mic);
        cleanupAnalyserRef.current = cleanup;
        meterRef.current = window.setInterval(() => setLevel(calculateVolume()), 60);
      }
    } catch (err) {
      log(`ERROR ${err instanceof Error ? err.message : String(err)}`);
      setBusy(false);
    }
  };

  return (
    <div className="mx-auto max-w-xl p-6 font-sans">
      <h1 className="mb-2 text-xl font-semibold">LiveKit test · step 5</h1>
      <p className="mb-4 text-sm opacity-80">
        Pick a trip, tap once, then talk. Each sentence appears below, transcribed by Sarvam (and by OpenAI
        when the agent runs with STT_COMPARE=1), followed by the voice brain&apos;s reply, which Cruiser
        then speaks.
      </p>
      <audio ref={audioRef} autoPlay className="hidden" />
      <label className="mb-3 block text-sm">
        Trip{' '}
        <select
          value={tripId}
          onChange={(e) => setTripId(e.target.value)}
          disabled={busy}
          className="ml-2 rounded border border-gray-300 px-2 py-1"
        >
          <option value="">No trip</option>
          {trips.map((t) => (
            <option key={t.id} value={t.id}>
              {t.title || t.destination?.name || t.id}
              {t.startDate ? ` · ${t.startDate}${t.endDate ? ` – ${t.endDate}` : ''}` : ''}
            </option>
          ))}
        </select>
      </label>
      <button
        type="button"
        onClick={start}
        disabled={busy}
        className="rounded-lg bg-[#355F58] px-5 py-3 text-white disabled:opacity-60"
      >
        {busy ? 'Listening…' : 'Start listening'}
      </button>
      {audioBlocked && (
        <button
          type="button"
          onClick={() => void roomRef.current?.startAudio()}
          className="ml-3 rounded-lg border border-[#355F58] px-4 py-3 text-[#355F58]"
        >
          Enable audio
        </button>
      )}
      {agentSpeaking && <span className="ml-3 text-sm font-semibold text-[#355F58]">Cruiser is speaking…</span>}
      <div className="my-4 h-3 overflow-hidden rounded-full bg-gray-300" aria-label="Mic level">
        <div className="h-full bg-[#355F58] transition-[width] duration-75" style={{ width: `${Math.min(100, level * 300)}%` }} />
      </div>
      <div ref={listRef} className="mb-4 max-h-[32rem] overflow-y-auto rounded-md border border-gray-300 text-sm">
        <div className={`sticky top-0 grid ${grid} gap-3 bg-gray-100 px-3 py-2 font-semibold`}>
          <div>#</div>
          {columns.map(([key, label]) => <div key={key}>{label}</div>)}
        </div>
        {rows.length === 0 && <div className="px-3 py-2 text-gray-400">No speech yet.</div>}
        {rows.map((row) => (
          <div key={row.id} className="border-t border-gray-200 px-3 py-2">
            <div className={`grid ${grid} gap-3`}>
              <div className="font-mono text-xs">{row.id}</div>
              {columns.map(([key]) => <ResultCell key={key} r={row.results[key]} />)}
            </div>
            {replies[row.id] && (
              <div className="mt-2 ml-[5.25rem]">
                <ReplyBox r={replies[row.id]} audio={voices[row.id]} />
              </div>
            )}
          </div>
        ))}
      </div>
      <pre className="h-64 overflow-y-auto whitespace-pre-wrap rounded-md bg-[#1F2522] p-3 text-xs text-[#d6e2dc]">
        {lines.join('\n')}
      </pre>
    </div>
  );
};

export default LiveKitBrainTestPage;
