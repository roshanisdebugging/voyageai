# LiveKit voice: setting up a machine

The checklist to run the always-on LiveKit voice from a clean checkout. The push-to-talk voice (`/ws/voice`) needs
only the backend and is not covered here. Details of how the agent works: `backend/livekit_voice/README.md`.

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
- [ ] `frontend/.env`: `VITE_VOICE_ENGINE=livekit` to make the app's mic button use LiveKit (default: push-to-talk).

## 4. The pre-made spoken lines (once per machine and voice)

```powershell
cd backend\livekit_voice
.venv\Scripts\python make_acks.py
```

`make_acks.py --list` first prints every text and whether its file exists (no Sarvam call). Then: a few short Sarvam
TTS calls (3 acks + 9 failure lines), one per file, only for files that don't exist yet. Without the line files the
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
| `BARGE_IN` | may be `1` (with headphones) | unset (off) unless browser echo cancellation is verified |
| `VOICE_STT_PER_MIN` | default 20 | default 20 (or lower) |
| `AGENT_INTERNAL_SECRET` | its own | a new random value |
| `LIVEKIT_URL` / `_API_KEY` / `_API_SECRET` | dev project | ideally a separate project |
| `LIVEKIT_VOICE_ALLOWED_USERS` | your test ids | the real allowed ids |
| `BACKEND_INTERNAL_URL` | default | the backend's internal address (never the public URL) |
| `DATABASE_URL`, Redis | local | the server's |
| `ALLOWED_ORIGINS`, `TRUSTED_PROXY_HOPS`, `ENVIRONMENT`, `COOKIE_DOMAIN` | localhost values | the server's |
| `VITE_VOICE_ENGINE` (frontend) | as you test | as decided |

On a server also:
- the proxy in front of the backend returns 404 for `/internal/` (`deploy/nginx/proxy.conf`);
- run the agent with `start`, not `dev` (`.\run_livekit_agent.ps1 start`; on Linux: `python agent.py start`). On
  Linux each session is its own process (~200 MB) and `start` keeps idle ones warm; set the number to what the
  machine can hold;
- the agent prints `privacy: debug wav off, stt compare off, barge-in off, transcripts in log off, debug store off`
  at start and at every session: all must say `off`;
- `recordings/`, `ack_cache/`, `logs/`, `keys/` and every `.env` stay out of images (`backend/.dockerignore`).
