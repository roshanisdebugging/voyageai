# LiveKit voice prototype

- Step 1: prove the audio path (token route, /dev/livekit-test, agent joins the room).
- Step 2: the agent detects speech with the Silero VAD plugin (see "Step 2" below).

Separate from the push-to-talk voice (`/ws/voice`, `backend/voice/`, `MicButton`), which is unchanged.

```
/dev/livekit-test ──POST /api/voice/token (login)──▶ backend (livekit_voice/token_route.py)
      │ join room, publish mic                        new room per call, identity = user id,
      ▼                                               token dispatches "cruiser-agent"
 LiveKit server ──job──▶ livekit_voice/agent.py ──▶ Silero VAD ──▶ log (+ recordings/<room>/utt-NNN.wav)
```

Keys: `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET` in `backend/.env` (both the app and the agent read it).

## Setup (once)

```sh
# backend app: only needs livekit-api (already in requirements.txt)
cd backend
venv\Scripts\pip install -r requirements.txt

# agent: its own venv, because livekit-agents 1.9 needs openai 3 and the backend uses openai 2
cd backend\livekit_voice
python -m venv .venv
.venv\Scripts\pip install -r requirements-agent.txt
```

## Run (three terminals)

```sh
# 1. agent worker (from backend/): uses the agent venv, dev mode
cd backend
.\run_livekit_agent.ps1
#    or, to also save each utterance as a WAV:
$env:VOICE_DEBUG_WAV = "1"; .\run_livekit_agent.ps1

# 2. normal backend, as usual (from backend/)
uvicorn main:app --reload --host 0.0.0.0 --port 80

# 3. frontend (from frontend/)
npm run dev
```

The agent doesn't auto-reload (LiveKit removed that from `dev`): restart it after editing `agent.py`.

Log in to the app, then open http://localhost:5173/dev/livekit-test and tap **Start listening**.

## Step 2: speech detection (VAD)

The Silero model loads once per worker process (prewarm). Each mic track goes through the
plugin's VAD stream. Settings are in one block at the top of `agent.py`: activation threshold 0.6,
0.8 s silence ends a turn, 0.5 s prefix padding, 30 s max (longer speech is split into
contiguous pieces), and under 0.5 s of speech is dropped.

Log while you talk (`t=` is seconds of audio since the mic track started):
```
t=5.09s speech started
t=8.32s speech ended (duration 2.50 s)
t=13.50s speech started
t=14.53s dropped (too short, 0.29 s)
session voice-xxxx: audio 51.11 s, speech 38.46 s (75.3%), silence not sent 12.64 s, 4 utterances, 1 dropped
```
The session line prints when you leave the page.

`VOICE_DEBUG_WAV=1` (default off) saves each kept utterance to
`recordings/<room>/utt-001.wav`, `utt-002.wav`, ... (16 kHz, 16-bit mono). Each file holds about
0.5 s before the speech, the speech, and the ~0.8 s of silence the VAD waited before ending it.
Recordings are gitignored; delete them when done. No audio is sent anywhere yet.

## Not done yet

Rate limit on the token route (TODO in `token_route.py`), STT, agent logic, TTS.
