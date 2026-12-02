/**
 * DEV ONLY: /dev/livekit-test (not linked in the app, not in production builds).
 * LiveKit step 1: prove the audio path. One tap → token → join room → mic on.
 * The agent (backend/livekit_voice/agent.py) saves the first 10 s as a WAV.
 * Separate from the push-to-talk voice (MicButton, /ws/voice): shares no code with it.
 */
import React, { useEffect, useRef, useState } from 'react';
import { LocalAudioTrack, Room, RoomEvent, Track, createAudioAnalyser } from 'livekit-client';
import { getApiBaseUrl, getDefaultFetchOptions } from '../../config/apiConfig';

type TokenResponse = { url: string; token: string; room: string };

const LiveKitTestPage: React.FC = () => {
  const [lines, setLines] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [level, setLevel] = useState(0); // 0..1
  const roomRef = useRef<Room | null>(null);
  const meterRef = useRef<number | null>(null);
  const cleanupAnalyserRef = useRef<(() => Promise<void>) | null>(null);

  const log = (msg: string) =>
    setLines((prev) => [...prev, `${new Date().toLocaleTimeString()}  ${msg}`]);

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
      });
      if (!res.ok) throw new Error(`token request failed: ${res.status}${res.status === 401 ? ' (log in first)' : ''}`);
      const { url, token, room: roomName } = (await res.json()) as TokenResponse;
      log(`room ${roomName}`);

      const room = new Room();
      roomRef.current = room;
      room
        .on(RoomEvent.ParticipantConnected, (p) => log(`joined: ${p.identity}`))
        .on(RoomEvent.ParticipantDisconnected, (p) => log(`left: ${p.identity}`))
        .on(RoomEvent.Disconnected, (reason) => log(`disconnected (${reason ?? 'unknown'})`));

      await room.connect(url, token);
      log('connected');
      await room.startAudio(); // unlock audio playback for later steps
      await room.localParticipant.setMicrophoneEnabled(true); // stays on, no push-to-talk
      log('mic on, talk now (10 s)');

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
      <h1 className="mb-2 text-xl font-semibold">LiveKit test · step 1</h1>
      <p className="mb-4 text-sm opacity-80">
        Tap once, then talk for 10 seconds. The agent saves the first 10 s to
        backend/livekit_voice/recordings/&lt;room&gt;.wav.
      </p>
      <button
        type="button"
        onClick={start}
        disabled={busy}
        className="rounded-lg bg-[#355F58] px-5 py-3 text-white disabled:opacity-60"
      >
        {busy ? 'Listening…' : 'Start listening'}
      </button>
      <div className="my-4 h-3 overflow-hidden rounded-full bg-gray-300" aria-label="Mic level">
        <div className="h-full bg-[#355F58] transition-[width] duration-75" style={{ width: `${Math.min(100, level * 300)}%` }} />
      </div>
      <pre className="h-64 overflow-y-auto whitespace-pre-wrap rounded-md bg-[#1F2522] p-3 text-xs text-[#d6e2dc]">
        {lines.join('\n')}
      </pre>
    </div>
  );
};

export default LiveKitTestPage;
