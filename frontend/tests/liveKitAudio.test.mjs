// LiveKit audio knobs and readouts (src/voice/livekit/audioSettings.ts): URL settings, capture options,
// following the system default device, device changes, WebRTC stats parsing and the network verdict.
// Run from frontend/: npm test
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadTs } from './tsload.mjs';

const src = join(dirname(fileURLToPath(import.meta.url)), '..', 'src');
let failed = 0, total = 0;
const check = (name, ok, detail = '') => { total++; if (!ok) failed++; console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${detail !== '' && !ok ? `  [${detail}]` : ''}`); };
const J = (v) => JSON.stringify(v);

const A = await loadTs(join(src, 'voice', 'livekit', 'audioSettings.ts'));
const { DEFAULT_SETTINGS, settingsFromQuery, captureOptions, resolveDefaultDevice, deviceAfterChange,
  parseOutbound, parseInbound, lossPercent, inboundVerdict } = A;

// 1. URL settings
let s = settingsFromQuery('');
check('no params = defaults', J(s) === J(DEFAULT_SETTINGS), J(s));
s = settingsFromQuery('?ec=1&ns=0&agc=false&dtx=0&red=1&preset=music');
check('toggles from the URL', s.capture.echoCancellation && !s.capture.noiseSuppression && !s.capture.autoGainControl
  && !s.publish.dtx && s.publish.red && s.publish.preset === 'music', J(s));
s = settingsFromQuery('?ec=maybe&preset=loud');
check('unknown values are ignored', s.capture.echoCancellation === DEFAULT_SETTINGS.capture.echoCancellation
  && s.publish.preset === DEFAULT_SETTINGS.publish.preset, J(s));
check('default capture: ec on, ns and agc off', J(DEFAULT_SETTINGS.capture) === J({ echoCancellation: true, noiseSuppression: false, autoGainControl: false }), J(DEFAULT_SETTINGS.capture));
s = settingsFromQuery('?ns=1&agc=1');
check('ns and agc can still be turned on by URL', s.capture.noiseSuppression && s.capture.autoGainControl && s.capture.echoCancellation, J(s));
check('defaults are not mutated', DEFAULT_SETTINGS.capture.noiseSuppression === false && DEFAULT_SETTINGS.publish.dtx === true);

// 2. capture options
let o = captureOptions({ echoCancellation: true, noiseSuppression: false, autoGainControl: false }, null);
check('mono, toggles passed, no device = default', o.channelCount === 1 && o.echoCancellation && !o.noiseSuppression && !('deviceId' in o), J(o));
o = captureOptions(DEFAULT_SETTINGS.capture, 'mic-2');
check('a chosen device is exact', o.deviceId?.exact === 'mic-2', J(o));

// 3. the system default device
const chrome = [
  { deviceId: 'default', groupId: 'g-head', label: 'Default - Headset' },
  { deviceId: 'communications', groupId: 'g-lap', label: 'Communications - Laptop' },
  { deviceId: 'lap', groupId: 'g-lap', label: 'Laptop mic' },
  { deviceId: 'head', groupId: 'g-head', label: 'Headset mic' },
];
check('Chrome: default -> the concrete device of its group', resolveDefaultDevice(chrome) === 'head');
check('Chrome: default with no matching group -> "default"', resolveDefaultDevice([{ deviceId: 'default', groupId: 'x' }, { deviceId: 'a', groupId: 'y' }]) === 'default');
check('no "default" entry (Firefox/Safari): the first device', resolveDefaultDevice([{ deviceId: 'a' }, { deviceId: 'b' }]) === 'a');
check('no devices: null', resolveDefaultDevice([]) === null);

// 4. after a device change
let r = deviceAfterChange(chrome, null, 'lap');
check('following the default: move to the new default', r.target === 'head' && !r.lost, J(r));
r = deviceAfterChange(chrome, null, 'head');
check('already on the default: stay', r.target === null && !r.lost, J(r));
r = deviceAfterChange(chrome, 'lap', 'lap');
check('a chosen device still present: stay', r.target === null && !r.lost, J(r));
const unplugged = [{ deviceId: 'default', groupId: 'g-lap' }, { deviceId: 'lap', groupId: 'g-lap' }];
r = deviceAfterChange(unplugged, 'head', 'head');
check('chosen device unplugged: lost, go to the default', r.target === 'lap' && r.lost, J(r));

// 5. stats
const report = [
  { type: 'outbound-rtp', kind: 'video', packetsSent: 1 },
  { type: 'outbound-rtp', kind: 'audio', packetsSent: 500, bytesSent: 40000, retransmittedPacketsSent: 2, targetBitrate: 24000 },
  { type: 'remote-inbound-rtp', kind: 'audio', packetsLost: 3, jitter: 0.004, roundTripTime: 0.12 },
  { type: 'inbound-rtp', kind: 'audio', packetsReceived: 990, packetsLost: 10, jitter: 0.012,
    jitterBufferDelay: 48, jitterBufferEmittedCount: 960, concealedSamples: 480, concealmentEvents: 1, totalSamplesReceived: 96000 },
];
const out = parseOutbound(report);
check('outbound: audio sender only', out.packetsSent === 500 && out.bytesSent === 40000 && out.retransmits === 2 && out.targetBitrate === 24000, J(out));
check('outbound: SFU view in ms', out.remoteLost === 3 && Math.abs(out.remoteJitterMs - 4) < 1e-9 && Math.abs(out.rttMs - 120) < 1e-9, J(out));
check('outbound: none yet -> null', parseOutbound([{ type: 'outbound-rtp', kind: 'video' }]) === null);
const inb = parseInbound(report);
check('inbound: counters', inb.packetsReceived === 990 && inb.packetsLost === 10 && inb.concealmentEvents === 1 && inb.concealedSamples === 480, J(inb));
check('inbound: jitter and buffer delay in ms', Math.abs(inb.jitterMs - 12) < 1e-9 && Math.abs(inb.jitterBufferDelayMs - 50) < 1e-9, J(inb));
check('inbound: mediaType (older Chrome) also counts', parseInbound([{ type: 'inbound-rtp', mediaType: 'audio', packetsReceived: 1 }])?.packetsReceived === 1);
check('inbound: no emitted samples -> buffer delay null', parseInbound([{ type: 'inbound-rtp', kind: 'audio', jitterBufferDelay: 1, jitterBufferEmittedCount: 0 }]).jitterBufferDelayMs === null);

// 6. loss and verdict
check('loss %', Math.abs(lossPercent(990, 10) - 1) < 1e-9);
check('loss: nothing counted -> null', lossPercent(0, 0) === null && lossPercent(null, 1) === null);
let v = inboundVerdict(inb);
check('1 % loss fails the bar', !v.ok && v.why.some((w) => w.startsWith('packet loss')), J(v));
v = inboundVerdict({ ...inb, packetsLost: 2 });
check('good link passes', v.ok, J(v));
v = inboundVerdict({ ...inb, packetsLost: 0, jitterMs: 31, concealmentEvents: 5 });
check('jitter and concealment named', !v.ok && v.why.length === 2, J(v));
check('no stats: not ok', !inboundVerdict(null).ok);

console.log(`\n${total - failed}/${total} passed`);
process.exit(failed ? 1 : 0);
