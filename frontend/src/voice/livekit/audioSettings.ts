/**
 * The LiveKit voice's audio knobs and readouts, as pure functions (unit-tested: tests/liveKitAudio.test.mjs).
 *
 * Capture (getUserMedia constraints), settable at runtime from the test page or by URL parameter, because the right
 * answer differs per scenario: on a speaker echoCancellation MUST be on; on headphones noiseSuppression and
 * autoGainControl often HURT speech-to-text. channelCount is always 1.
 * Default for the app's mic: echoCancellation on, noiseSuppression and autoGainControl off.
 *   ?ec=0|1  ?ns=0|1  ?agc=0|1
 * Publish (Opus): dtx (silence suppression; can clip speech onsets), red (redundant audio, helps on lossy links),
 * and the bitrate preset. They apply when the mic is published, so a change takes effect on the next session.
 *   ?dtx=0|1  ?red=0|1  ?preset=speech|music|musicHighQuality
 * Devices: null = follow the system default.
 */

export type PresetName = 'speech' | 'music' | 'musicHighQuality';
/** Opus target bitrates of livekit-client's AudioPresets (for display; the real one is in the stats). */
export const PRESET_BITRATE: Record<PresetName, number> = { speech: 24_000, music: 48_000, musicHighQuality: 64_000 };

export interface CaptureSettings { echoCancellation: boolean; noiseSuppression: boolean; autoGainControl: boolean }
export interface PublishSettings { dtx: boolean; red: boolean; preset: PresetName }
export interface AudioSettings {
  capture: CaptureSettings;
  publish: PublishSettings;
  inputDeviceId: string | null;    // null = follow the system default
  outputDeviceId: string | null;
}

export const DEFAULT_SETTINGS: AudioSettings = {
  capture: { echoCancellation: true, noiseSuppression: false, autoGainControl: false },
  publish: { dtx: true, red: true, preset: 'speech' },
  inputDeviceId: null,
  outputDeviceId: null,
};

const flag = (v: string | null): boolean | undefined => (v === '1' || v === 'true' ? true : v === '0' || v === 'false' ? false : undefined);

/** URL parameters over `base` (unknown values are ignored, never guessed). */
export function settingsFromQuery(search: string, base: AudioSettings = DEFAULT_SETTINGS): AudioSettings {
  const q = new URLSearchParams(search);
  const pick = (key: string, cur: boolean) => flag(q.get(key)) ?? cur;
  const preset = q.get('preset');
  return {
    ...base,
    capture: {
      echoCancellation: pick('ec', base.capture.echoCancellation),
      noiseSuppression: pick('ns', base.capture.noiseSuppression),
      autoGainControl: pick('agc', base.capture.autoGainControl),
    },
    publish: {
      dtx: pick('dtx', base.publish.dtx),
      red: pick('red', base.publish.red),
      preset: preset === 'speech' || preset === 'music' || preset === 'musicHighQuality' ? preset : base.publish.preset,
    },
  };
}

/** getUserMedia / createLocalAudioTrack options: the three toggles, mono, and the device when one is chosen. */
export function captureOptions(s: CaptureSettings, deviceId: string | null) {
  return {
    echoCancellation: s.echoCancellation,
    noiseSuppression: s.noiseSuppression,
    autoGainControl: s.autoGainControl,
    channelCount: 1,
    ...(deviceId ? { deviceId: { exact: deviceId } } : {}),
  };
}

// ---- devices ----
export interface DeviceLike { deviceId: string; groupId?: string; label?: string; kind?: string }

/**
 * The concrete device behind the system default. Chrome lists a "default" entry whose groupId is the real device's;
 * a track opened on "default" stays on the device it opened, so following the default means switching to that
 * concrete id. Without a "default" entry (Firefox, Safari) the first device is the default. null: no devices.
 */
export function resolveDefaultDevice(devices: DeviceLike[]): string | null {
  const real = devices.filter((d) => d.deviceId && d.deviceId !== 'default' && d.deviceId !== 'communications');
  const def = devices.find((d) => d.deviceId === 'default');
  if (def) {
    const same = def.groupId ? real.find((d) => d.groupId === def.groupId) : undefined;
    return same?.deviceId ?? 'default';
  }
  return real[0]?.deviceId ?? null;
}

/**
 * After a device change: where the input (or output) should be. selected = the user's choice (null: follow default),
 * active = what is in use now. -> {target, lost}: target null = stay; lost = the chosen device disappeared (the choice
 * is dropped, and the default is used).
 */
export function deviceAfterChange(devices: DeviceLike[], selected: string | null, active: string | null):
  { target: string | null; lost: boolean } {
  const present = (id: string | null) => !!id && devices.some((d) => d.deviceId === id);
  const lost = !!selected && !present(selected);
  const want = selected && !lost ? selected : resolveDefaultDevice(devices);
  return { target: want && want !== active ? want : null, lost };
}

// ---- WebRTC stats (getStats every 2 s) ----
type Stat = Record<string, unknown> & { type?: string; kind?: string; mediaType?: string };
const num = (v: unknown): number | null => (typeof v === 'number' && Number.isFinite(v) ? v : null);

export interface OutboundStats {
  packetsSent: number | null; bytesSent: number | null; retransmits: number | null; targetBitrate: number | null;
  // the SFU's view of what we send (remote-inbound-rtp)
  remoteLost: number | null; remoteJitterMs: number | null; rttMs: number | null;
}
export interface InboundStats {
  packetsReceived: number | null; packetsLost: number | null; jitterMs: number | null;
  jitterBufferDelayMs: number | null;   // average per emitted sample (jitterBufferDelay / jitterBufferEmittedCount)
  concealedSamples: number | null; concealmentEvents: number | null; totalSamplesReceived: number | null;
}

const audio = (s: Stat) => (s.kind ?? s.mediaType) === 'audio';

/** The local mic's sender report -> outbound numbers (null: no audio outbound-rtp yet). */
export function parseOutbound(stats: Iterable<Stat>): OutboundStats | null {
  const all = Array.from(stats);
  const out = all.find((s) => s.type === 'outbound-rtp' && audio(s));
  if (!out) return null;
  const remote = all.find((s) => s.type === 'remote-inbound-rtp' && audio(s));
  return {
    packetsSent: num(out.packetsSent), bytesSent: num(out.bytesSent),
    retransmits: num(out.retransmittedPacketsSent), targetBitrate: num(out.targetBitrate),
    remoteLost: remote ? num(remote.packetsLost) : null,
    remoteJitterMs: remote && num(remote.jitter) !== null ? (remote.jitter as number) * 1000 : null,
    rttMs: remote && num(remote.roundTripTime) !== null ? (remote.roundTripTime as number) * 1000 : null,
  };
}

/** The agent's audio receiver report -> inbound numbers (null: no audio inbound-rtp yet). */
export function parseInbound(stats: Iterable<Stat>): InboundStats | null {
  const s = Array.from(stats).find((x) => x.type === 'inbound-rtp' && audio(x));
  if (!s) return null;
  const delay = num(s.jitterBufferDelay);
  const emitted = num(s.jitterBufferEmittedCount);
  return {
    packetsReceived: num(s.packetsReceived), packetsLost: num(s.packetsLost),
    jitterMs: num(s.jitter) !== null ? (s.jitter as number) * 1000 : null,
    jitterBufferDelayMs: delay !== null && emitted ? (delay / emitted) * 1000 : null,
    concealedSamples: num(s.concealedSamples), concealmentEvents: num(s.concealmentEvents),
    totalSamplesReceived: num(s.totalSamplesReceived),
  };
}

/** Percent of packets lost (0..100) from received + lost counters; null when nothing was counted yet. */
export function lossPercent(received: number | null, lost: number | null): number | null {
  if (received === null || lost === null || received + lost <= 0) return null;
  return (100 * Math.max(0, lost)) / (received + Math.max(0, lost));
}

/** The brief's "good network" bar: packetsLost < 1 %, jitter < 30 ms, concealment events about 0 (<= 2 a session). */
export function inboundVerdict(s: InboundStats | null): { ok: boolean; why: string[] } {
  if (!s) return { ok: false, why: ['no inbound audio stats yet'] };
  const why: string[] = [];
  const loss = lossPercent(s.packetsReceived, s.packetsLost);
  if (loss !== null && loss >= 1) why.push(`packet loss ${loss.toFixed(2)} %`);
  if (s.jitterMs !== null && s.jitterMs >= 30) why.push(`jitter ${s.jitterMs.toFixed(0)} ms`);
  if (s.concealmentEvents !== null && s.concealmentEvents > 2) why.push(`${s.concealmentEvents} concealment events`);
  return { ok: why.length === 0, why };
}
