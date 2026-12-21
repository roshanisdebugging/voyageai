# Echo mode: testing the LiveKit audio path

Echo mode proves one thing: **mic in → agent hears → agent speaks → you hear**, with nothing else in the way. The
agent never calls the brain (`/internal/voice/turn`), so there are no trips, itineraries, confirmations or UI actions.
The trip path is still in the repo; `VOICE_ECHO_MODE=0` (the default) runs it exactly as before.

Code: `backend/livekit_voice/echo_config.py`, `echo_session.py`, `dev_token.py`, `test_loopback.py`; the page is
`frontend/src/voice/livekit/LiveKitTestPage.tsx` (`/dev/livekit-test`, dev builds only). The earlier test page with
the trip picker is `/dev/livekit-brain-test`.

## The three modes

| `ECHO_MODE` | What the agent does | Needs | Speak guard |
|---|---|---|---|
| `raw` | Mic PCM frames go straight back out on its track. No VAD, STT or TTS. | Only `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` | off |
| `fixed` | VAD; at the end of each utterance it says `ECHO_FIXED_TEXT` (Sarvam TTS). No STT. | + `SARVAM_API_KEY` | on |
| `transcript` (default) | VAD → Sarvam STT → publishes the transcript → Sarvam TTS says that text back. | + `SARVAM_API_KEY` | on |

At start the agent prints one line listing what echo mode turned off (barge-in, STT compare, acks, failure lines,
voice debug store, and in raw the speak guard), with their old values. In raw it also prints the sample rates: input
and output must both be 48000 Hz, and the agent stops loudly on the first frame if they are not.

**Raw mode on a laptop speaker will feed back** (the agent plays your mic into the room, the mic picks it up, and so
on). Use wired headphones for raw. Echo cancellation in the browser reduces it but is not built for a 0-delay copy.

## Run order

All commands from `backend/livekit_voice/` with the agent venv (`.venv/Scripts/python`). The shell wins over
`backend/.env`.

### Raw: three env vars and nothing else running

No uvicorn, no Postgres, no Redis, no frontend login.

```sh
# 1. the agent (terminal 1)
VOICE_ECHO_MODE=1 ECHO_MODE=raw .venv/Scripts/python agent.py dev
# 2. a token + test-page link (terminal 2)
.venv/Scripts/python dev_token.py
# 3. the frontend dev server (terminal 3, from frontend/), then open the printed link:
#    http://localhost:5173/dev/livekit-test?url=...&token=...
npm run dev
```

The page joins with the token from the link and does not ask the backend. The token is a secret for its lifetime
(1 hour): don't paste it anywhere public. If another agent (for example your normal `agent.py dev`) is registered on
the same LiveKit project, give the test one its own name in **both** terminals: `LIVEKIT_AGENT_NAME=cruiser-echo-test`.

### Fixed and transcript

Same steps, with `ECHO_MODE=fixed` or `ECHO_MODE=transcript`, and `SARVAM_API_KEY` set (in `backend/.env` or the
shell). Optional: `ECHO_FIXED_TEXT="..."`.

### Through the real app mic

To test the floating mic button (`MicButton` → `liveKitVoice.ts`) instead of the test page: set `VOICE_ECHO_MODE=1`
and `ECHO_MODE` for **both** the agent and uvicorn, with `MIC_OPTION=livekit` (the kill switch still applies). Restart
both. In echo mode `/api/voice/token` skips the allowlist, the trip lookup and the rate limiter; login is still
required. The app shows a red **ECHO MODE · transcript** badge above the mic, the "Heard: …" line, and nothing else:
no itinerary, no navigation, no confirm card.

### Headless (no browser, no human)

```sh
.venv/Scripts/python test_loopback.py --expect raw -n 10                    # raw: sine sweep, RTT + similarity
.venv/Scripts/python test_loopback.py --expect transcript -n 10 --wav clip.wav   # end of input -> first audio
```

It measures this process → LiveKit → agent → LiveKit → this process. It does **not** include the browser's capture,
playout or the sound device; a real browser adds those on top.

### Speech-to-text alone: REST against Sarvam Realtime

`stt_stream_probe.py` sends the agent's own recordings both ways, one right after the other in the same run. Both see
the same network, so the difference between them holds on a bad line too. The agent does not use this file.

```sh
.venv/Scripts/python stt_stream_probe.py --label hotspot --rounds 3        # about 1 min and Rs 0.55 a round
.venv/Scripts/python stt_stream_probe.py --pool --report recordings/stage1/hotspot-*.jsonl
```

It needs a clip list, `recordings/stage1_clips.txt` (gitignored, like the recordings): one `<wav> <tag>` per line, with
the tag `one-word` for one-word turns. Every time is from the end of the turn (the clip's last sample, after the VAD's
silence) to the transcript.

## What you should see and hear

### Headphones on (wired)

| Step | See | Hear |
|---|---|---|
| Page opens | Red ECHO MODE badge once the agent says its mode; devices listed | nothing |
| Start | Status connected; local meter moves when you speak; applied constraints readout (EC/NS/AGC, channelCount 1, sample rate) | nothing |
| raw: speak | Local and remote meters move together, remote slightly behind | Your own voice back about 0.3–0.5 s later |
| fixed: speak, stop | VAD state speaking → ended; a row in the utterance table | "Main aapki aawaz sun paa raha hoon." |
| transcript: speak, stop | "Heard: …" with your words; a timing row (speech / stt / tts_first / first_frame / gaps) | Your words, said by the TTS voice |
| Speak test line (fixed/transcript) | A `test-NNN` row; page-side tap → audible time | The fixed line |
| Stats panel | Updates every 2 s; verdict green | — |

### Headphones off (laptop speaker + laptop mic)

| Mode | Expected |
|---|---|
| raw | **Feedback / howl or a repeating echo.** Known-bad; stop the session. Not a bug. |
| fixed, transcript | Works. The speak guard ignores speech that starts while the agent talks, so its own voice doesn't trigger a new turn. Echo cancellation must be on (`?ec=1`, the default). |

## Acceptance numbers

| Check | Threshold | How measured |
|---|---|---|
| raw round trip | median < 300 ms | `test_loopback.py --expect raw` |
| fixed: Speak test line → first audio | < 800 ms | test page (needs a browser) |
| transcript: end of speech → first audio | median < 1.5 s | `test_loopback.py --wav` and the page's table |
| Network | packetsLost < 1 %, jitter < 30 ms, concealmentEvents ≈ 0 | test page stats panel |
| Headphones plug / unplug | session survives | manual, matrix below |

The harness's "end of input" is the last sample of the clip, so its numbers include the VAD's silence window
(`VAD_MIN_SILENCE_S`, default 0.8 s; your `backend/.env` may set more). The agent's own `first_frame` is measured
from when the VAD declared the end of speech.

## Manual matrix

Modes × devices × events. For each cell: what you should see, hear, and what the stats should say. "Survives" means
the room stays connected, no new token is needed, and the next utterance works.

Devices: **W** = wired headphones, **B** = Bluetooth headset, **L** = laptop speaker + mic.

| Event | raw · W | raw · B | raw · L | fixed / transcript · W | fixed / transcript · B | fixed / transcript · L |
|---|---|---|---|---|---|---|
| Start clean | Hear yourself ~0.3–0.5 s late; stats green | Same, plus 100–200 ms more Bluetooth delay; mic may drop to the hands-free profile (narrowband, 16 kHz) | **Feedback. Known bad.** | Reply after each utterance; gaps 0 | Reply; HFP quality on the mic | Works; no self-trigger (speak guard) |
| Plug in headphones mid-session | Log: devices changed; input/output follow the new default; audio continues | Same on connect | Switches to headphones; feedback stops | Follows; next utterance works | Follows | Follows |
| Unplug mid-session | Falls back to the laptop; **raw then feeds back** | Same on disconnect | — | Falls back to laptop; survives | Survives | — |
| Switch output in the dropdown | Remote audio moves within ~1 s; `ActiveDeviceChanged` in the log | Same | Same | Same | Same | Same |
| Mute / unmute (track) | Remote meter goes flat, then returns; packetsSent stops then resumes (DTX) | Same | Same | No utterances while muted | Same | Same |
| Background tab 30 s | Audio continues (Chrome doesn't throttle audio); meters freeze (rAF) and catch up | Same | Same | Utterances still processed | Same | Same |
| Kill Wi-Fi 5 s | "Reconnecting"; then reconnected; packetsLost rises once, then stable | Same | Same | Reconnects; an utterance spoken during the outage is lost | Same | Same |
| Kill Wi-Fi > 20 s | Session ends ("user left" after the agent's grace) | Same | Same | Same | Same | Same |

Known-bad cells: raw on L (feedback), raw after unplugging to L (feedback). Bluetooth adds latency and may lower mic
quality; it is not expected to meet the raw < 300 ms bar.
