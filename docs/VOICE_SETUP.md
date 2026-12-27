# LiveKit voice: setting up a machine

The checklist to run the always-on LiveKit voice from a clean checkout. Without it users type
instead, which needs only the backend. Details of how the agent works: `backend/livekit_voice/README.md`.

## 1. What you need first

- [ ] Python **3.10** (both venvs were built and tested with 3.10.11) and Node (for the frontend).
- [ ] Windows: keep the checkout in a short path (e.g. `D:\tour-guide`) or enable long paths. The agent's
      `onnxruntime` (Silero VAD) has deeply nested files, and `pip install` fails with "No such file or directory ...
      Windows Long Path support" under a long folder.
- [ ] Postgres and Redis reachable from the backend (as for the rest of the app).
- [ ] A LiveKit Cloud project: its `wss://` URL, an API key and its secret.
- [ ] A Sarvam API key (speech-to-text, the spoken replies, the pre-made lines) and an OpenAI API key (the brain).

## 2. Install

From the repo root:

```powershell
# backend (the app, the token route, the brain)
cd backend
python -m venv venv
venv\Scripts\pip install -r requirements.txt

# the agent: its own venv (livekit-agents 1.9 needs openai 3; the backend uses openai 2)
cd livekit_voice
python -m venv .venv
.venv\Scripts\pip install -r requirements-agent.txt     # the Silero VAD model comes with it: no download
cd ..\..\frontend
npm install
```

## 3. Settings

- [ ] Create `backend/.env` (gitignored). Every voice setting is listed, **names only**, in
      `backend/livekit_voice/voice.env.example`; the required ones are at its top:
      `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`, `LIVEKIT_VOICE_ALLOWED_USERS`, `AGENT_INTERNAL_SECRET`,
      `SARVAM_API_KEY`, `OPENAI_API_KEY`, `DATABASE_URL` (plus Redis if not on localhost:6379).
- [ ] `AGENT_INTERNAL_SECRET`: a new long random string per machine, e.g.
      `python -c "import secrets; print(secrets.token_urlsafe(32))"`. Never reuse the laptop's on a server.
- [ ] `LIVEKIT_VOICE_ALLOWED_USERS`: the user ids allowed to start a LiveKit session (empty = nobody).
- [ ] `MIC_OPTION=livekit` in `backend/.env` to give the allowed users the LiveKit mic (unset or `normal` = everyone
      types; restart uvicorn after changing it). See "The mic switch" below.
- [ ] `frontend/.env`: `VITE_VOICE_ENGINE` is no longer needed (used only with an older backend without
      `/api/voice/engine`).

### Beta languages

Tamil, Malayalam, Telugu, Kannada, Marathi, Gujarati, Punjabi and Odia are on by default, marked "beta" in the language
selector. No native speaker has reviewed them (their strings are in `docs/lang_review/`). Only the LiveKit voice offers
them; the text input doesn't.

| Setting | Where | Unset | A list (`ta,ml`) | Empty (`NAME=`) |
|---|---|---|---|---|
| `VOICE_BETA_LANGUAGES` | `backend/.env` | all eight | only those | none |
| `VITE_VOICE_BETA_LANGUAGES` | `frontend/.env`, or the build's environment | all eight | only those | none |

To turn them off, set both. After a change: restart uvicorn and the agent, and restart `npm run dev` or rebuild the
frontend.

## 4. The pre-made spoken lines (once per machine and voice)

```powershell
cd backend\livekit_voice
.venv\Scripts\python make_acks.py --lang hi,en,bn          # shows the number of calls; makes nothing
.venv\Scripts\python make_acks.py --lang hi,en,bn --yes    # makes them
```

`make_acks.py --list` first prints every text and whether its file exists (no Sarvam call). Then: a few short Sarvam
TTS calls (3 acks + 9 failure lines for Hindi, English and Bengali), one per file, only for files that don't exist yet.
Each beta language needs 4 more: add its code to `--lang`. Without the line files the
failures are still shown on the page, just not spoken. The files go in
`ack_cache/` (gitignored, never copied into an image). Run it again after changing the TTS voice, model, pace, sample
rate or any line's text.

## 5. Check

```powershell
cd backend
venv\Scripts\python -m scripts.check_voice_setup              # with uvicorn running (step 6, terminal 2)
venv\Scripts\python -m scripts.check_voice_setup --no-backend # before the backend runs
```

It checks both venvs, the Silero model, the pre-made audio, every required setting (prints `set` / `MISSING`, never
a value), which privacy / barge-in switches are on, and that the agent can reach the backend with the right secret
(`/internal/voice/warm`: the backend's OpenAI, DB and Redis answer; nothing billed). It ends with `READY` or says
what to fix.

## 6. Run (four terminals)

```powershell
# 1. backend, on port 8000: the agent calls http://127.0.0.1:8000 (BACKEND_INTERNAL_URL) directly, never nginx
cd backend; uvicorn main:app --reload --host 0.0.0.0 --port 8000
# 2. the queue worker (itineraries)
cd backend; venv\Scripts\python worker.py
# 3. the agent worker (prints "privacy: ..." first)
cd backend; .\run_livekit_agent.ps1
# 4. frontend
cd frontend; npm run dev
```

The agent does not reload itself: restart it (Ctrl+C, then `.\run_livekit_agent.ps1`) after changing `agent.py` or
`backend/.env`. uvicorn with `--reload` picks up backend code at once; after editing `.env`, restart it.

## 7. Laptop vs server: settings that must differ

| Setting | Laptop (testing) | Server |
|---|---|---|
| `VOICE_DEBUG_WAV`, `STT_COMPARE`, `VOICE_LOG_TRANSCRIPTS` | may be `1` | unset (off) |
| `VOICE_DEBUG_STORE`, `VOICE_DEBUG_DATABASE_URL`, `VOICE_DEBUG_AUDIO_DIR` | may be set (local DB) | unset |
| `VOICE_TEXT_GLOBAL_PER_DAY` | default 2000 | what a day of typed turns may cost you |
| `BARGE_IN` | may be `1` (with headphones) | unset (off) unless browser echo cancellation is verified |
| `VOICE_STT_PER_MIN` | default 20 | default 20 (or lower) |
| `AGENT_INTERNAL_SECRET` | its own | a new random value |
| `LIVEKIT_URL` / `_API_KEY` / `_API_SECRET` | dev project | ideally a separate project |
| `LIVEKIT_VOICE_ALLOWED_USERS` | your test ids | the real allowed ids |
| `BACKEND_INTERNAL_URL` | default | the backend's internal address (never the public URL) |
| `DATABASE_URL`, Redis | local | the server's |
| `ALLOWED_ORIGINS`, `TRUSTED_PROXY_HOPS`, `ENVIRONMENT`, `COOKIE_DOMAIN` | localhost values | the server's |
| `MIC_OPTION` | `livekit` | `normal` until decided; `livekit` only with the agent worker running there |
| `VITE_VOICE_ENGINE` (frontend / Netlify build env) | unset (or as you test) | unset |

On a server also:
- the proxy in front of the backend returns 404 for `/internal/` (`deploy/nginx/proxy.conf`);
- run the agent with `start`, not `dev` (`.\run_livekit_agent.ps1 start`; on Linux: `python agent.py start`). On
  Linux each session is its own process (~200 MB) and `start` keeps idle ones warm; set the number to what the
  machine can hold;
- the agent prints `privacy: debug wav off, stt compare off, barge-in off, transcripts in log off, debug store off`
  at start and at every session: all must say `off`;
- `recordings/`, `ack_cache/`, `logs/`, `keys/` and every `.env` stay out of images (`backend/.dockerignore`).

## The mic switch (`MIC_OPTION`)

Which mic a user gets, decided by the backend (`GET /api/voice/engine`, asked once after login):

| `MIC_OPTION` | user in `LIVEKIT_VOICE_ALLOWED_USERS` | LiveKit configured (`LIVEKIT_URL`, `_API_KEY`, `_API_SECRET`, `AGENT_INTERNAL_SECRET`) | the user gets |
|---|---|---|---|
| `livekit` | yes | yes | LiveKit |
| `livekit` | no, or the list is empty | any | typing |
| `livekit` | yes | something missing | typing |
| `normal`, unset, anything else | any | any | typing (the token route refuses LiveKit too) |

- Turn LiveKit off for everyone: `MIC_OPTION=normal` (or remove it), then restart uvicorn. Pages already open switch
  at their next LiveKit start (the token is refused and they fall back to typing).
- On the page the order is: the per-browser override `localStorage.setItem('cruiser_voice_engine', 'livekit')` (or
  `'text'`), then the backend's answer, then `VITE_VOICE_ENGINE` (only if the backend has no such route), then text.
  The override cannot get around the backend: with `MIC_OPTION=normal` or a user not on the list, the token is refused
  and the page falls back to typing with "Live voice isn't available. You can type instead."
- `MIC_OPTION=livekit` needs the agent worker running; without it the page switches to typing after 10 s.
- Typed turns (`/api/voice/text/*`) work whatever `MIC_OPTION` is. They have the same limits per user as spoken ones, plus
  `VOICE_TEXT_GLOBAL_PER_DAY` (`backend/.env`, default 2000, 0 = none) a day over all users: past it everyone gets
  "Voice is busy right now. Please try again later."
