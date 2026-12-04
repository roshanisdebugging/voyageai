# 🌍 VoyageAI / Tour Guide Platform

An AI-powered travel planning and itinerary management platform built with a **FastAPI** backend, **PostgreSQL** relational database, and modern **React / TypeScript** frontend.

---

## 📌 Table of Contents
- [Run everything with Docker](#-run-everything-with-docker-one-command)
- [Overview](#overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Authentication & Security Model](#authentication--security-model)
- [Tech Stack](#tech-stack)
- [Prerequisites](#prerequisites)
- [Local Setup & Installation](#local-setup--installation)
  - [1. Database Configuration](#1-database-configuration)
  - [2. Backend Setup](#2-backend-setup)
  - [3. Frontend Setup](#3-frontend-setup)
- [Database Schema & Maintenance](#database-schema--maintenance)
- [API Reference](#api-reference)
- [Environment Variables](#environment-variables)
- [Troubleshooting](#troubleshooting)

---

## 🐳 Run everything with Docker (one command)

The whole app, voice included: Postgres, Redis, the API, the itinerary worker, the web app and an nginx proxy.

```sh
git clone <this repo> voyageai && cd voyageai
cp .env.example .env          # then fill in the keys you have (see the comments in the file)
docker compose up -d
```

Open **http://localhost:8080**. The first build takes a few minutes. `docker compose ps` shows the services; all of them should become `healthy`.

- **Only one port** is published: `PUBLIC_PORT` (default 8080). Postgres, Redis and the API are reachable only inside Docker.
- **Keys** come only from `.env` (gitignored). Every other setting has a default in `docker-compose.yml`. A missing key never crashes the app: that feature says "key not set", and the backend log lists missing keys at start (`[KEYS] not set: ...`).
- **The database** is always the fresh compose Postgres. A `DATABASE_URL` in `.env` (e.g. Neon) is ignored.

### Demo mode (default on)

With `DEMO_MODE=true` the app opens straight into a seeded demo account with a ready sample trip (made-up data), with no login screen. The account is created once at startup (`test@gmail.com` / `test123`, set by `DEMO_USER_EMAIL` / `DEMO_USER_PASSWORD`). The credentials live only in the backend, never in the web app.
- The demo account has daily limits: `DEMO_TRIPS_PER_DAY` (3), `DEMO_ITINERARY_CALLS_PER_DAY` (5) and `DEMO_VOICE_MINUTES_PER_DAY` (5).
- Booking requests are only saved (`BOOKING_NOTIFY_ENABLED=false`). If emails are switched on, demo mode sends them only to `DEMO_NOTIFY_EMAIL`, never to the partner.
- Demo mode refuses to start on an external database unless `ALLOW_DEMO_WITH_EXTERNAL_DB=true`.
- `DEMO_MODE=false` gives the normal login screen.

### Voice and the microphone

Browsers allow the microphone only on **https** or **localhost**.
- On `http://localhost:8080` voice works.
- On a plain `http://<server-ip>:8080` the mic button says "Mic ke liye https chahiye". Put the site behind https (below).
- Voice uses OpenAI for listening (`OPENAI_API_KEY`) and Sarvam for the spoken reply (`SARVAM_API_KEY`). Both calls go out from the backend container. The language selector (Auto / हिन्दी / English / বাংলা) works the same as outside Docker.
- **Barge-in (LiveKit voice agent, `backend/livekit_voice/agent.py`):** off by default (`BARGE_IN=0`: speech that starts while the agent speaks is ignored). `BARGE_IN=1` in `backend/.env` lets you talk over a reply: it pauses at 0.3 s of speech and stops for good only when Sarvam hears at least 2 of your words. **Headphones recommended; with speakers keep `BARGE_IN=0` unless browser echo cancellation is verified**, because the agent can hear its own reply and cut itself off. Tuning: `BARGE_IN_PAUSE_S`, `BARGE_IN_COMMIT_S`, `BARGE_IN_MIN_DBFS`, `BARGE_IN_MIN_WORDS`, `BARGE_IN_RESUME_S`, `BARGE_IN_CHECK_WAIT_S` (never resume while a check runs; wait at most this long, default 2.0 s), `BARGE_IN_CHECKS_PER_MIN`. `BARGE_IN_ECHO_MATCH` (own-echo word check) is `off` by default; set a share such as `0.6` to try it.

### On a live server

1. Install Docker, then clone, create `.env` and run `docker compose up -d` as above.
2. In `.env`, set `PUBLIC_URL=https://your.domain` (the address people open; it is allowed for API calls and voice).
3. Give it https, using one of:
   - **A domain:** put a TLS proxy (Caddy, nginx + certbot, a load balancer) in front of `PUBLIC_PORT`, and set `PROXY_HOPS=2`.
   - **A Cloudflare tunnel:** `cloudflared tunnel --url http://localhost:8080` (or a named tunnel to `PUBLIC_PORT`). Set `PUBLIC_URL` to the tunnel's https address and `PROXY_HOPS=2`, then `docker compose up -d` again.
   - **ngrok:** `ngrok http 8080` (the same port as `PUBLIC_PORT`), then open the `https://….ngrok-free.app` address it prints. The frontend and the backend are both behind it, so there's no URL to put into the frontend. Voice works on the tunnel address without setting `PUBLIC_URL`, because the backend accepts a voice socket from the same address it was opened on. Set `PROXY_HOPS=2` and run `docker compose up -d`. Don't use `--host-header=rewrite`: voice needs the original host. Free ngrok shows a warning page the first time; click "Visit Site".
4. If the mic says "Voice is address se allowed nahi hai", the page's address isn't allowed: put it in `PUBLIC_URL` (or `ALLOWED_ORIGINS`) and run `docker compose up -d` again.
5. Logs: `docker compose logs -f backend worker`. Status: `docker compose ps`. Update: `git pull && docker compose up -d --build`.

`/api/admin/*`, `/metrics` and the API docs are not reachable through the proxy (404).

---

## 🚀 Overview

The Tour Guide platform allows travelers to generate intelligent itineraries, manage accommodations, calculate trip budgets, and communicate with an AI travel assistant. User isolation is enforced at the database level using server-managed, 7-day persistent `HttpOnly` sessions.

---

## ✨ Key Features

1. **Secure Session-Based Authentication**:
   - Explicit signup (`Name`, `Email`, `Password`).
   - Secure server-side hashing with `bcrypt`.
   - 7-day persistent session managed via secure, `HttpOnly`, `SameSite=Lax` cookies.
   - Zero storage of auth tokens or sensitive identifiers in `localStorage`.

2. **Personalized Onboarding & Preferences**:
   - Travel styles, transport preferences, activity interests, and budget levels.
   - Flexible onboarding flow (fill details or skip).

3. **AI Trip Planner & Itinerary Builder**:
   - Day-by-day activity breakdown with places of interest.
   - Integrated travel logistics (stays, transport, and expenses).

4. **Dedicated AI Travel Assistant (Chat)**:
   - Persistent chat session isolated per user.
   - Contextual travel advice and itinerary adjustments.

5. **Multi-User Data Isolation**:
   - Strict session binding: Every endpoint extracts user identity from the server cookie (`voyageai_session`).
   - Prevents cross-user data leakage.

---

## 🏛 System Architecture

```text
[ Browser / Client (React + TS) ]
        │
        │ HTTP Requests (credentials: 'include')
        ▼
   [ FastAPI Backend ]
        │
        ├── Session Verification via SHA-256(voyageai_session)
        ├── Bcrypt Password Verification
        │
        ▼
   [ PostgreSQL Database ]
        ├── auth_users (Credentials & identities)
        ├── sessions (Active session tokens, hashed)
        ├── user_profiles (Personal information & onboarding state)
        ├── user_preferences (Travel choices & budget parameters)
        ├── trips & itineraries (Isolated travel plans)
        └── chat_messages (Personalized AI assistant history)
```

---

## 🔒 Authentication & Security Model

- **No Dummy Defaults**: Registration requires valid `name`, `email`, and `password`.
- **Database Hashing**: Passwords stored as one-way `bcrypt` hashes; session tokens stored as SHA-256 digests (`token_hash`).
- **Cookie Flags**:
  - `HttpOnly`: Prevents client-side JavaScript access (mitigating XSS).
  - `SameSite=Lax`: Mitigates CSRF attacks.
  - `Max-Age=604800`: 7-day session lifetime.
- **Client Handling**: Fetch requests use `credentials: 'include'` to pass cookies automatically. No user IDs are passed as query parameters (`?user_id=...`).

---

## 🛠 Tech Stack

- **Backend**: Python 3.10+, FastAPI, SQLAlchemy, Pydantic, Passlib (`bcrypt`), Uvicorn
- **Database**: PostgreSQL
- **Frontend**: React, TypeScript, Vite, Tailwind CSS
- **AI Engine**: LLM integrations for trip and itinerary generation

---

## 📋 Prerequisites

Before getting started, ensure you have the following installed on your machine:
- [Python 3.10+](https://www.python.org/downloads/)
- [Node.js 18+](https://nodejs.org/) and `npm`
- [PostgreSQL](https://www.postgresql.org/download/) running locally or accessible via remote URI
- [Git](https://git-scm.com/)

---

## ⚙️ Local Setup & Installation

On Linux with Docker Compose, run `make dev` from the repo root once your
`backend/.env`, `backend/.venv`, `frontend/.env`, and frontend dependencies are set up.
It starts PostgreSQL and Redis in Docker, then runs FastAPI, the itinerary worker,
and Vite locally. Open [the app](http://localhost:5173) or [API docs](http://localhost:8000/docs).
To use the Compose database, point `DATABASE_URL` in `backend/.env` at local
PostgreSQL using the database name and credentials configured for the `db` service.

| Command | What it does |
| --- | --- |
| `make dev` | Starts the stack and streams labeled logs. Press Ctrl+C to stop the API, worker, and Vite. |
| `make doctor` | Checks dependencies, local env files, Docker access, and ports 8000 and 5173. |
| `make stop` | Stops the PostgreSQL and Redis containers and preserves their data. |

### 1. Database Configuration

1. Start your PostgreSQL service.
2. Create a new database:
   ```sql
   CREATE DATABASE tourguide_db;
   ```

---

### 2. Backend Setup

1. Open a terminal and navigate to the `backend` directory:
   ```bash
   cd tour-guide/backend
   ```

2. Create and activate a Python virtual environment:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. Install required Python packages:
   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file in `backend/`:
   ```env
   DATABASE_URL=postgresql://postgres:yourpassword@localhost:5432/tourguide_db
   SECRET_KEY=your_super_secret_session_key
   COOKIE_DOMAIN=localhost
   ENVIRONMENT=development
   ```

5. Initialize the database schema:
   ```bash
   python -c "from database import init_db; init_db()"
   ```

6. Start the FastAPI development server:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```
   *The API will be available at `http://localhost:8000` (Swagger docs: `http://localhost:8000/docs`).*

---

### 3. Frontend Setup

1. Open a new terminal and navigate to the frontend directory:
   ```bash
   cd tour-guide/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create a `.env` file in the `frontend` root:
   ```env
   VITE_API_BASE_URL=http://localhost:8000
   ```

4. Launch the frontend development server:
   ```bash
   npm run dev
   ```
   *The web client will open at `http://localhost:5173` (or the port specified by Vite).*

---

## 🗄 Database Schema & Maintenance

### Key Tables
- `auth_users`: Core user accounts (`id`, `email`, `password_hash`, `provider`, `status`).
- `sessions`: Active login sessions (`id`, `token_hash`, `user_id`, `expires_at`, `revoked_at`).
- `user_profiles`: User profile data (`user_id`, `first_name`, `last_name`, `onboarding_status`).
- `user_preferences`: Travel preferences (`travelStyles`, `dietaryPreferences`, `budgetLevel`).
- `trips` & `itineraries`: Trip details, days, and scheduled activities.
- `chat_messages`: Conversation threads with the assistant.

### Resetting / Wiping Test Data
To wipe all user data, sessions, and trips while keeping table definitions intact, run this script inside `backend/`:

```powershell
@'
from database import engine
from sqlalchemy import text

tables = [
    "chat_messages", "trip_expenses", "trip_transports", "trip_stays",
    "itinerary_activities", "itinerary_days", "itineraries", "trips",
    "user_preferences", "user_profiles", "sessions", "auth_users"
]

with engine.begin() as conn:
    for tbl in tables:
        try:
            conn.execute(text(f"TRUNCATE TABLE {tbl} CASCADE;"))
            print(f"Cleared: {tbl}")
        except Exception as e:
            print(f"Skipping {tbl}: {e}")

print("Database cleared successfully.")
'@ | Out-File -Encoding utf8 wipe_db.py; python wipe_db.py; Remove-Item wipe_db.py
```

---

## 📡 API Reference (Core Auth & User Flow)

| Method | Endpoint | Description | Auth Required |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Register user with `name`, `email`, `password`. Sets 7-day session cookie. | No |
| `POST` | `/api/auth/login` | Authenticate using `email` and `password`. Issues 7-day session cookie. | No |
| `GET` | `/api/auth/me` | Validates session cookie and retrieves current user profile. | Yes (Cookie) |
| `POST` | `/api/auth/logout` | Revokes the current session and clears the cookie. | Yes (Cookie) |
| `POST` | `/api/user/preferences` | Save or update onboarding travel preferences. | Yes (Cookie) |
| `GET` | `/api/trips` | Returns all trips belonging to the authenticated user. | Yes (Cookie) |
| `GET` | `/api/chat/messages` | Returns chat history for the active user. | Yes (Cookie) |

---

## 🔧 Environment Variables Summary

Concierge intent routing uses a structured Flash-Lite classifier before paid
answer generation.

### Backend (`backend/.env`)
```env
DATABASE_URL=postgresql://<username>:<password>@<host>:<port>/<dbname>
SECRET_KEY=<random-32-character-secret>
ENVIRONMENT=development
COOKIE_DOMAIN=localhost
GEMINI_API_KEY=<gemini-api-key>
COST_GUARD_BACKEND=gemini
COST_GUARD_MODEL=gemini-3.5-flash-lite
GOOGLE_MAPS_SERVER_KEY=<google-maps-server-key>   # Places, Geocoding, Routes (server only)
```

### Frontend (`frontend/.env`)
```env
VITE_API_BASE_URL=http://localhost:8000
VITE_GOOGLE_MAPS_BROWSER_KEY=<google-maps-browser-key>   # the map (Maps JavaScript API)
```

The map uses two Google keys: a **server** key (`GOOGLE_MAPS_SERVER_KEY`, backend only) and a **browser** key
(`VITE_GOOGLE_MAPS_BROWSER_KEY`, built into the frontend, visible to anyone). Keep them separate and restrict
both before real users. Copy `backend/.env.example` to `backend/.env` and `frontend/.env.example` to
`frontend/.env`; there is no root `.env.example` (docker-compose will get built-in defaults in a later step).
On Netlify, set the browser key in the site's environment variables.
The old names `GOOGLE_MAPS_API_KEY`, `GOOGLE_MAP_DEMO_KEY` and `VITE_GOOGLE_MAP_DEMO_KEY` still work for one
release and log a warning. Check the setup with `python -m scripts.check_keys` from `backend/`
(no network calls; `--strict` before real users).

---

## ❓ Troubleshooting

1. **401 Unauthorized across all requests**:
   - Ensure your client fetch call includes `credentials: 'include'`.
   - Verify that your browser is not blocking third-party/localhost cookies.
   - Check if the session in the `sessions` table has expired or has a populated `revoked_at` timestamp.

2. **CORS / Cookie Rejection**:
   - In `backend/main.py`, verify `CORSMiddleware` configuration includes:
     - `allow_credentials=True`
     - Exact frontend origin (e.g., `["http://localhost:5173", "http://localhost:3000"]`, not wildcard `*`).

3. **Database Connection Errors**:
   - Verify PostgreSQL service is active (`Get-Service postgresql*` on Windows).
   - Ensure the database name in `DATABASE_URL` matches the created database.
