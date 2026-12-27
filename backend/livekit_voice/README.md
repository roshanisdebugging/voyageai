# LiveKit voice prototype

- Step 1: prove the audio path (token route, /dev/livekit-test, agent joins the room).
- Step 2: the agent detects speech with the Silero VAD plugin (see "Step 2" below).
- Step 3: each utterance is transcribed by Sarvam and OpenAI in parallel, shown side by side
  on the test page (see "Step 3" below).
- Step 4: the Sarvam transcript goes to the voice brain (`backend/voice/agent.py`, through the
  backend), and the reply is shown on the test page as text (see "Step 4" below).
- Step 5: the reply is spoken with Sarvam TTS on the agent's own audio track (see "Step 5" below).
- Step 6: the reply plays from Sarvam's streaming TTS as it arrives (`TTS_STREAM`, see "Step 6" below).
- Speed: a faster LiveKit brain path, a cached "Ek second." on slow turns, a shorter end-of-speech silence (see "Speed").

The only voice transport. When it can't be used the page switches to typing (`backend/routers/voice_text.py`, below).

```
/dev/livekit-test ──POST /api/voice/token (login)──▶ backend (livekit_voice/token_route.py)
      │ join room, publish mic                        new room per call, identity = user id,
      ▼                                               token dispatches "cruiser-agent"
 LiveKit server ──job──▶ livekit_voice/agent.py ──▶ Silero VAD ──▶ log (+ recordings/<room>/utt-NNN.wav)
                                                        │ each utterance
                                                        ▼
                                  Sarvam STT ‖ OpenAI STT ──▶ data message "transcript" ──▶ test page
                                                        │ Sarvam text, one turn at a time
                                                        ▼
               backend POST /internal/voice/turn (127.0.0.1:8000) ──▶ voice brain ──▶ data message "reply"
                                                        │ reply_text
                                                        ▼
                              Sarvam TTS (tts_live.py) ──▶ agent audio track "cruiser-voice" ──▶ test page <audio>
```

Keys: `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` in `backend/.env` (both the app and the agent read it).
Step 3 also uses `SARVAM_API_KEY` and `OPENAI_API_KEY` from the same file.
Step 4 uses `AGENT_INTERNAL_SECRET` (both read it; never share or commit it) and, in the agent,
`BACKEND_INTERNAL_URL` (default `http://127.0.0.1:8000`: uvicorn directly, not nginx).

## Setup (once)

The full checklist for a new machine, with the settings and a check script, is
[docs/VOICE_SETUP.md](../../docs/VOICE_SETUP.md). In short:

```sh
# backend app: only needs livekit-api (already in requirements.txt)
cd backend
venv\Scripts\pip install -r requirements.txt

# agent: its own venv, because livekit-agents 1.9 needs openai 3 and the backend uses openai 2
cd backend\livekit_voice
python -m venv .venv
.venv\Scripts\pip install -r requirements-agent.txt
.venv\Scripts\python make_acks.py        # the pre-made spoken lines (a few short Sarvam calls, once)

# then, from backend/: everything in place? (never prints a key)
venv\Scripts\python -m scripts.check_voice_setup
```

## Run (three terminals)

The agent calls the backend at `BACKEND_INTERNAL_URL`, default `http://127.0.0.1:8000`: uvicorn itself, never
nginx or ngrok (they refuse `/internal/`). So uvicorn must listen on port 8000 (nginx on :80 can sit in front of it
for the app as usual). Running uvicorn on another port: set `BACKEND_INTERNAL_URL` to match.

```sh
# 1. agent worker (from backend/): uses the agent venv, dev mode
cd backend
.\run_livekit_agent.ps1
#    or, to also save each utterance as a WAV:
$env:VOICE_DEBUG_WAV = "1"; .\run_livekit_agent.ps1

# 2. normal backend (from backend/), on the port the agent calls
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 3. frontend (from frontend/)
npm run dev
```

The agent doesn't auto-reload (LiveKit removed that from `dev`): restart it after editing `agent.py`.

Log in to the app, then open http://localhost:5173/dev/livekit-test and tap **Start listening**.

## Step 2: speech detection (VAD)

The Silero model loads once per worker process (prewarm). Each mic track goes through the
plugin's VAD stream. Settings are in one block at the top of `agent.py`: activation threshold 0.6,
1.1 s silence ends a turn, 0.5 s prefix padding, 29 s max (longer speech is split into
contiguous pieces; 29 s + padding stays under Sarvam's 30 s limit), and under 0.5 s of speech
is dropped.

Log while you talk (`t=` is seconds of audio since the mic track started):
```
t=5.09s speech started
t=8.62s speech ended (duration 2.50 s) utt-001
t=13.50s speech started
t=14.83s dropped (too short, 0.29 s)
session voice-xxxx: audio 51.11 s, speech 38.46 s (75.3%), silence not sent 12.64 s, 4 utterances, 1 dropped
```
The session lines print when you leave the page.

`VOICE_DEBUG_WAV=1` (default off) saves each kept utterance to
`recordings/<room>/utt-001.wav`, `utt-002.wav`, ... (16 kHz, 16-bit mono). Each file holds about
0.5 s before the speech, the speech, and the ~1.1 s of silence the VAD waited before ending it.
Recordings are gitignored; delete them when done.

## Step 3: speech-to-text, two providers side by side

Each kept utterance (including both halves of a split) goes, with its padding, to Sarvam
(`stt_compare.py`), in a background task so the VAD never waits:
- **Sarvam** `saaras:v4`, REST `POST https://api.sarvam.ai/speech-to-text`, mode `translit`
  (Roman script), language `unknown` (auto-detect). Change `SARVAM_MODE` to `codemix` to get
  Hindi in Devanagari and English in Latin script. One keep-alive HTTP session per worker
  process, so only the first call of a session pays the TCP + TLS handshake.
- **OpenAI**, only with `STT_COMPARE=1` (in `backend/.env` or the shell): called in parallel, for
  side-by-side comparison. The same code as the voice test tools (`backend/voice/stt.py`,
  model `VOICE_STT_MODEL`, Hinglish hint). A result that is just the hint is marked `(echo)`.

`seconds` is the wall time of the HTTP call: connection (if new), upload, provider processing,
download. On a slow uplink the upload matters: a 16 kHz WAV is ~32 KB per second of audio.

A failure in one provider doesn't stop the other. Log per utterance (with `STT_COMPARE=1`):
```
utt-001 sarvam -> 'mujhe jaipur jaana hai' (0.61 s) | openai -> 'Mujhe Jaipur jaana hai.' (0.84 s)
session voice-xxxx stt: openai avg 0.84 s (2 ok, 0 errors) | sarvam avg 0.61 s (2 ok, 0 errors) | speech ended -> sent avg 0.90 s
```
The agent sends one reliable data message per utterance on the topic `transcript`:
`{"type": "transcript", "id": "utt-001", "results": {"sarvam": {"text", "language", "seconds", "error", "echo"}, "openai": {...}}}`.
`error` is a short code (e.g. `http_403:invalid_api_key_error`), never a key or a response body.
The test page lists them under the level meter. With `VOICE_DEBUG_WAV=1`, `utt-001.txt` next to
the WAV holds both results.

With `STT_COMPARE=1` every utterance is billed by both providers: stop the agent when you're done testing.

## Step 4: the voice brain

Pick a trip on the test page (optional). The token route checks the user owns it
(`ownership.find_owned_trip`, 404 otherwise) and puts the user and trip ids in the agent's dispatch
metadata, which only the server can set. The agent never takes a trip id from the browser.

After each transcript, the agent sends the Sarvam text to `POST /internal/voice/turn`
(`brain_route.py`). That runs the same brain turn as `/ws/voice` (`voice.pipeline.decide_reply`:
tools, Redis memory and pending items keyed by user + room), without TTS. It also checks trip ownership
again and applies the same per-user rate limits (shared with the mic button: 15 a minute, 100 a day).
The reply goes to the page on the topic `reply`:
`{"type": "reply_meta", "id": "utt-003", "reply_text", "ui_actions", "action", "note", "pending_confirmation", "llm_ms", "tool_ms", ...}`
(`/ws/voice`'s reply field names, without audio), or `{"type": "error", "id", "stage": "brain", "code"}`.

- **Order:** one brain call at a time per call, in the order speech ended (`BrainTurns` in `agent.py`).
  STT still runs in parallel; a later utterance whose STT finishes first waits its turn.
- **Split utterances** (29 s max) are one brain turn: the first part's text is held and joined with
  the continuation's. If the VAD is quiet for 1.5 s without a continuation, the held part goes alone.
- **Empty / echo transcripts** skip the brain: no reply, a log line only.
- **Leaving the page:** queued turns are skipped, then `/internal/voice/end` clears the call's memory.

Log per turn, and per session:
```
utt-001 brain 1.84 s (backend 1.80 s, waited 0.00 s) | speech ended -> reply sent 3.10 s | navigate:itinerary
session voice-xxxx brain: brain avg 1.84 s (2 ok, 0 errors, 0 skipped) | speech ended -> reply sent avg 3.10 s
```

**`/internal/` is never public.** The agent calls uvicorn directly on 127.0.0.1. The proxies return 404
for `/internal/` (`deploy/nginx/proxy.conf` for Docker; add the same line to the local nginx in front
of :8000/:8001, which is outside this repo). The route also refuses any request carrying proxy headers
(`X-Forwarded-For`, `X-Real-IP`, `Forwarded`), and needs the `X-Agent-Secret` header.

## Step 5: the agent speaks

After the reply text is sent (`reply_meta`, so the text and ui_actions show at once), the agent turns
`reply_text` into speech with `tts_live.py`, which reuses `backend/tts_service.py` exactly as the mic button
does: the same `SARVAM_TTS_MODEL`, `VOICE_TTS_SPEAKER`, `SARVAM_TTS_PACE`, `SARVAM_TTS_SAMPLE_RATE`, the
480-character cut, never cached (`use_cache=False`), off with `VOICE_TTS_ENABLED=false`. One keep-alive HTTP
session per worker process. The voice language follows the reply's words, as in `/ws/voice` (the backend sends
it as `tts_language`).

The audio goes out on the agent's own track (`rtc.AudioSource` at `SARVAM_TTS_SAMPLE_RATE`, created once per
session), in 20 ms frames at real-time pace. Replies are spoken one at a time, in order; TTS for the next reply
starts while the previous one plays. The page plays the track through an `<audio>` element and shows
"Cruiser is speaking" (LiveKit's active-speaker event). For each reply the agent also sends
`{"type": "reply_audio", "id", "tts_ms", "tts_error"}` on `reply` when the audio starts, or at once if TTS
failed (the text reply stands, the session carries on).

**Speak guard (until barge-in, step 7).** The mic stays on. Speech that *starts* while the agent's audio is
playing, or within `SPEAK_GUARD_TAIL_S` (0.5 s) after it played out, is ignored and logged
(`speech ignored (agent speaking)`), so the agent can't answer its own voice. `SPEAK_GUARD=0` turns it off.
The browser's echo cancellation (on by default; the app turns noise suppression and auto gain off,
`frontend/src/voice/livekit/audioSettings.ts`) removes most of the agent's voice from the mic, since Chrome uses the tab's WebRTC playback as its
reference; the guard covers what leaks through on a loud speaker. The cost: you can't interrupt Cruiser yet,
and a reply started within 0.5 s of it finishing is ignored. If it still answers itself on loud speakers,
raise `SPEAK_GUARD_TAIL_S`.

Log per turn, and at the end of the session the whole chain:
```
utt-001 tts 0.62 s (1.45 s of audio) | speech ended -> first audio 3.10 s
session voice-xxxx chain: stt avg 0.61 s | brain avg 1.90 s | tts avg 0.62 s (2 ok, 0 errors) | total (speech ended -> first audio) avg 3.20 s
```
(Step 6 changed both lines; see below.)

## Step 6: streaming TTS

`TTS_STREAM` (default `1`) speaks each reply from Sarvam's HTTP stream (`POST /text-to-speech/stream`) instead of
waiting for the whole WAV: `output_audio_codec=linear16` (raw 16-bit PCM, no header), `speech_sample_rate=24000`
(the agent's track is created at 24000 Hz), the speaker always sent, the same model, pace, 480-character cut and
language rule (with the same one-time hi-IN retry for a Hindi voice that refuses en-IN). Playback starts at the first
chunk; an odd byte at a chunk's end is carried into the next one. aiohttp, one HTTP session per agent session.

- The HTTP status is checked before anything is read as audio (errors come as JSON; only their code is kept).
- Fails **before** any audio with 401/402/403/429: no fallback, `tts_error` `sarvam: http_429 <code>` etc.
  Any other failure before audio (another status, a timeout, no audio): the step 5 REST call, once.
  If the server had closed an idle kept-alive connection before answering, the stream is re-sent once first.
- Breaks **after** audio started: what arrived is played, then it stops; counted as a TTS error; never replayed.
- At most two streams open per session: the one playing and the next one buffering. When the session ends (user
  left, idle/max timer, rate limit) every open stream is cancelled and queued ones never start.
- Warm-up at session start: one GET on `https://api.sarvam.ai/` without the key or any text (nothing can be
  synthesized or billed), so the first reply doesn't pay the TLS handshake.
- `reply_audio.tts_ms` = time to the first chunk; `reply_audio_done` adds `tts_total_ms` (and `tts_error` if the
  stream broke). `TTS_STREAM=0` = exactly the step 5 REST path (and the track at `SARVAM_TTS_SAMPLE_RATE`).

```
utt-001 tts first chunk 0.45 s, done 1.20 s (5.10 s of audio), 0 gaps | speech ended -> first audio 3.70 s
session voice-xxxx chain: stt avg 0.39 s | brain avg 2.81 s | tts first chunk avg 0.45 s (3 ok, 0 errors), done avg 1.30 s, 0 gaps, 0 rest fallbacks | total (speech ended -> first audio) avg 3.70 s
```

## Speed: fast brain path, cached acknowledgement, end-of-speech silence

Settings (backend/.env; the agent reads its own at start, the backend at reload):

| Setting | Default | What it does |
|---|---|---|
| `LIVEKIT_FAST` | `1` | The LiveKit brain's fast path (below). `0` = the previous LiveKit path exactly. `/ws/voice` never uses it. |
| `VAD_MIN_SILENCE_S` | `0.8` | Silence that ends a turn (was 1.1). A pause this long inside a sentence splits it; `0.9` or `1.1` to try. |
| `ACK_AFTER_S` | `1.5` | Play the cached ack if the brain hasn't answered this long after the end of speech (STT time included; never sooner than 0.5 s after the brain call starts). `0` = off. |
| `ACK_TEXT_HI` / `_EN` / `_BN` | `Ek second.` / `One moment.` / `এক সেকেন্ড।` | The ack's words (then run `make_acks.py` again). |

Fast path (`brain_route.py`, `voice_answer(fast=True)`):
- The trip's ownership check and its context load start at once, in one DB session (ownership checked once, not
  twice), while the rate limits are checked; the context keeps loading while the brain reads its Redis state.
- answer_question: while Gemini is known to be unavailable (grounded 429 / 400 / 403 / timeout, plain 429 /
  timeout), no Gemini request is made on the turn: OpenAI answers (with the "Details may vary" note) and timings /
  prices get "no facts", as before. The state is the Redis key `voice:gemini:skip`, shared by both uvicorn
  processes. A background probe (lock key `voice:gemini:probe`, at most one per 10 minutes across processes)
  re-tests grounded Gemini; only a success clears the skip. To force a re-test: delete both keys.
- Parallel guard + answer: while that skip is on (and the question is not a timings / prices one), the OpenAI answer
  starts at the same time as the cost guard, in a small pool (`lk-answer`, 4 slots; all busy -> guard first, then
  answer, as before). It is used only after the guard allows (travel, or emergency as before). On refuse / unknown /
  guard error the answer is dropped unread: not spoken, not saved, not logged, never sent to Gemini; the user hears
  the same decline line. Saves about 0.9 s per answered turn; a refused turn costs one small OpenAI call (~170 input +
  ~16 output tokens). Gemini answering (skip off) and `LIVEKIT_FAST=0` keep the old order. Test:
  `python -m tests.test_voice_parallel_answer`.
- The Guide history of an answer is saved in a background thread (allowed, successful turns only).
- `POST /internal/voice/warm` (called by the agent when a session starts): OpenAI `GET /v1/models` (no tokens),
  two DB `SELECT 1`, Redis `PING`. Nothing billed.
- The backend logs a `[VOICE] livekit turn=... steps limits= demo= trip= state= route= trip_ctx= memory= model=
  save= [guard= grounded= plain= openai= openai_wait= history=]` line per turn (ms; `openai_wait` = the wait for a parallel answer after the guard); the agent logs `brain X s (backend Y s +
  checks Z s, hop W s, ...)`.

Cached acknowledgement (`acks.py`): run once, from this folder: `.venv\Scripts\python make_acks.py` (one short
Sarvam call per language; files in `ack_cache/`, gitignored; a voice change makes them not match, and the agent
logs `no ack for <lang>`). No TTS call during a session. Played only when: the brain hasn't answered after
`ACK_AFTER_S`, nothing is playing or queued, the user isn't speaking and no other utterance is waiting. The real
reply is queued after it (never mixed); if the reply's first audio is ready while more than 0.15 s of ack is left,
the ack fades out (40 ms) and stops. Each ack logs `ack_delay_ms` (how long the ready reply waited for it). The
speak guard and the idle timer treat it as agent speech.

## The real mic button: the mic switch (step 10)

**`MIC_OPTION=livekit | normal`** in backend/.env (unset or anything else = normal: everyone types; restart uvicorn after changing it).
After login the page asks `GET /api/voice/engine`, which answers `{"engine": "livekit"}` only when `MIC_OPTION=livekit`
AND the user is in `LIVEKIT_VOICE_ALLOWED_USERS` AND LiveKit is configured (`LIVEKIT_URL` / `_API_KEY` / `_API_SECRET`
and `AGENT_INTERNAL_SECRET`), else `{"engine": "normal"}` (nothing else is revealed; login; 30 a minute per user, Redis
down -> 503). The token route obeys `MIC_OPTION` too (403 when it isn't `livekit`): `MIC_OPTION=normal` is a real
kill switch. Order on the page (`src/voice/voiceEngine.ts`): the per-browser override
`localStorage.setItem('cruiser_voice_engine', 'livekit' | 'text')`, then the route, then
`VITE_VOICE_ENGINE` (only when the route doesn't exist: 404), then text; any route failure = text. Nothing is drawn
while asking (at most 4 s).

**Never a dead mic:** if LiveKit can't start (no https, its code not loading, the mic blocked / missing / broken, any
token refusal but 401, the room connect, publishing, no agent in 10 s) or a session breaks (the agent gone, the
connection lost, `session_end` with an error reason), the page switches to a text input that says why, with "Back to the
mic" to try again. It posts to `/api/voice/text/turn`, `/control` and `/end` (`backend/routers/voice_text.py`): the same
functions as `/internal/voice/*` (`brain_route.run_voice_turn`...), but the user is the login session's. Replies are
text only. Limits: the same 15 a minute / 100 a day per user as spoken turns, then `VOICE_TEXT_GLOBAL_PER_DAY` (default
2000, 0 = none) typed turns a day over all users, after which everyone gets "Voice is busy right now. Please try again
later." Spoken turns don't count towards it.

One tap starts a session and the mic stays on; the next tap ends it. The pill says "Mic on · Listening / Thinking /
Speaking" for the whole session, the button has a red dot, and "Heard: <words>" shows for about 3 s after each sentence.
Frontend: `src/voice/voiceEngine.ts`, `src/voice/livekit/liveKitVoice.ts` (session), `useLiveKitVoice.ts` (hook),
`liveKitMessages.ts` (agent messages -> `src/voice/voiceMessages.ts`'s, so MicButton's own handler runs ui_actions, the note, the
Confirm card and errors). `livekit-client` is its own chunk, downloaded only in livekit mode.

**Who:** the token route serves only with `MIC_OPTION=livekit`, and only the user ids in `LIVEKIT_VOICE_ALLOWED_USERS`
(backend/.env, comma-separated). Unset or empty = nobody (403), so the dev test page needs both too. Then 10 tokens a minute per user (Redis down -> 503).

**Context (`voice_context`, page -> agent):** screen, open trip, location (only if the browser has granted it), the
place page on screen, the voice language; sent after joining and whenever one changes. The agent keeps the latest and
attaches the one current when each sentence *ended* to its brain turn. All hints: the backend checks them as
for typed turns (`_parse_location`, `_screen_place`, `normalize_choice`), and the trip is ownership-checked
against the signed user on every turn and every confirm. The user and the conversation (the room) never come from
the page; the agent drops page messages from anyone but the session's user, over 2 KB, or over 10 a second.

**Confirm card (`voice_control`):** `{type: "confirm" | "cancel" | "draft_done", pending_id, request_id}` -> the agent
-> `POST /internal/voice/control` -> `confirm_result` back on `voice_control`. Saying
"haan" works through the normal brain turn.

**New agent messages:** `reply_audio_done` (played out: the page goes back to listening), `turn_skipped` (nothing usable
heard), `session_end` (`idle` | `max_length` | `rate_limited` | `demo_limit`); brain errors carry the backend's `message`.

**Always-on mic safety:** the agent ends the session after `VOICE_IDLE_TIMEOUT_S` (120) without speech and nothing being
answered or spoken, after `VOICE_MAX_SESSION_S` (600) in total, or on `rate_limited` / `demo_limit` (each further
sentence would still cost STT): it says why on `voice_control`, then deletes the room. The page has backup timers
(150 s / 630 s), gives up if no agent joins within 10 s, asks for the mic before the token (a denial costs no session),
and shows "Reconnecting..." while LiveKit restores a dropped connection. A closed tab leaves the room (livekit-client on
pagehide; otherwise LiveKit times the participant out) and the agent clears the call's memory.

## Step 9: failures, the STT cap, structured logs

When a stage fails the agent says a **pre-made line** (`acks.py` `DEFAULT_LINES`, made once by `make_acks.py`, so a
failure never needs TTS; gender-neutral; hi / en / bn by the page's voice language, else the last STT language):

| Fails | What happens (`Health`) | Ends the session with |
|---|---|---|
| speech-to-text | the 1st failure in a row: "stt_failed" line; the 2nd: quiet | `stt_down` after 3 in a row |
| backend unreachable / timeout / 5xx | "backend_failed" line each time | `backend_down` after 2 in a row |
| the LLM (reply `error_code` llm_error / llm_transient_twice / rate_limited) | the same line **instead of** the brain's text (no file: the text is spoken) | `llm_down` after 2 in a row |
| other brain errors (403, brain_failed, ...) | the line | never |
| TTS | the page shows the reply's text; once, "Voice replies unavailable, showing text" | never |
| the agent itself (crash, killed, Ctrl+C) | the page switches to typing: "Voice stopped." (the agent sends `{"type": "alive"}` every 5 s; 15 s without any agent message ends the session on the page) | (no agent) |
| no agent joins in 10 s | the page switches to typing, and says why | - |

`rate_limited` / `demo_limit` brain errors still end the session at once, as before. A participant that disappears
without hanging up (network, signal lost, a reconnect) gets `VOICE_RECONNECT_GRACE_S` (20 s) to come back
(`LeaveGrace`); a hang-up ends at once.

**STT cap** (`SttBudget`): at most `VOICE_STT_PER_MIN` (20) speech-to-text calls per session in any minute,
utterances and barge-in checks together; reaching it says the "stt_limit" line and ends the session (`stt_limit`).
Inside the agent only (no backend route, no Redis).

**Structured logs** (counts, timings and codes only, never words): `voice_turn {json}` per turn (pieces, audio_ms,
stt_ms, language, brain / backend / pre / waited ms, reply_after_ms, action, error codes, ack, tts chars / audio s /
first / total ms / error, outcome) and `voice_session {json}` at the end (minutes, end_reason, STT calls and audio
seconds incl. barge-in checks, TTS calls / chars / audio seconds, brain turns and errors, acks, lines, barge-in counts,
health counts, cap refusals, reconnect waits). OpenAI token counts are not recorded (the backend doesn't read them).

## Echo mode: test the audio path only

`VOICE_ECHO_MODE=1` takes the brain off the voice path (no trips, no itineraries); `ECHO_MODE=raw|fixed|transcript`
chooses what the agent sends back. Raw needs only the three `LIVEKIT_*` variables:

```sh
VOICE_ECHO_MODE=1 ECHO_MODE=raw .venv/Scripts/python agent.py dev   # agent
.venv/Scripts/python dev_token.py                                    # token + /dev/livekit-test link
.venv/Scripts/python test_loopback.py --expect raw -n 10            # headless round trip (no browser)
```

Run order, the test page, the acceptance numbers and the manual device matrix: [docs/ECHO_TESTING.md](../../docs/ECHO_TESTING.md).

## Not done yet

A relevance gate for the always-on mic (anything said nearby becomes a turn; big actions still need a Confirm);
LiveKit minute tracking and Redis totals; a backend STT route.
