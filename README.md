# NicheTrend Agent — Complete Setup Guide

A production-ready autonomous X (Twitter) social media agent. Discovers niche trends, generates human-sounding posts, and manages an approval queue.

---

## Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Where to get your API Keys](#where-to-get-your-api-keys)
- [Step-by-Step Setup](#step-by-step-setup)
  - [Option A: Manual Setup (No Docker)](#option-a-manual-setup-no-docker)
  - [Option B: Docker Setup (Easier)](#option-b-docker-setup-easier)
- [Using the App](#using-the-app)
- [Project Structure](#project-structure)
- [API Reference](#api-reference)
- [Deployment (Production)](#deployment-production)
- [Common Issues](#common-issues)
- [Costs](#costs)

---

## Features

- A full-stack web app (Next.js frontend + FastAPI backend)
- An AI agent that discovers trending topics in your niche
- Auto-generated posts and replies using Google Gemini
- Manual approval mode (you review before anything posts)
- Safety guards: duplicate detection, rate limits, banned phrases
- Background scheduler that runs every 30–60 minutes

---

## Prerequisites

Install these first if you don't have them:

| Tool | Where to get it |
|------|----------------|
| **Python 3.11** | [python.org/downloads](https://www.python.org/downloads/) |
| **Node.js 18+** | [nodejs.org](https://nodejs.org) |
| **PostgreSQL 15+** | [postgresql.org/download](https://www.postgresql.org/download/) OR use Docker |
| **Git** | [git-scm.com](https://git-scm.com) |
| **Docker** (optional) | [docker.com/get-started](https://www.docker.com/get-started) |

---

## Where to get your API Keys

Do this first before starting the setup.

### 1. Gemini API Key (Free)
- Go to: [Google AI Studio](https://aistudio.google.com/apikey)
- Click "Create API Key"
- Copy it → this is your `GEMINI_API_KEY`

### 2. X (Twitter) Developer Credentials
- Go to: [X Developer Portal](https://developer.x.com/en/portal/dashboard)
- Click "Create Project" → create an App inside it
- Under "User authentication settings":
  - Enable **OAuth 2.0**
  - Set Type: **Web App**
  - Callback URL: `http://localhost:8000/api/x/callback`
  - Website URL: `http://localhost:3000`
- Go to "Keys and Tokens"
  - Copy "Client ID" → this is `X_CLIENT_ID`
  - Copy "Client Secret" → this is `X_CLIENT_SECRET`
- Required permissions to request: **Read + Write**

> **Note:** X free tier allows ~500k tweet reads/month and posting. You need at least "Basic" ($100/month) for the search API in production. For MVP testing, the app works with mock data if no X account is connected.

### 3. JWT Secret Key
Generate this yourself. Run this in your terminal:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```
Copy the output → this is your `JWT_SECRET_KEY`

---

## Step-by-Step Setup

### Option A: Manual Setup (No Docker)

#### Step 1 — Set up PostgreSQL
If you have PostgreSQL installed:
```bash
psql -U postgres
CREATE DATABASE nichetrend;
\q
```

#### Step 2 — Set up the Backend
```bash
# Navigate into backend folder
cd nichetrend/backend

# Create a virtual environment
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Step 3 — Configure Backend Environment
```bash
# Copy the example file
cp .env.example .env
```

Now open `.env` and fill in:
```ini
DATABASE_URL=postgresql+asyncpg://postgres:YOUR_POSTGRES_PASSWORD@localhost:5432/nichetrend
JWT_SECRET_KEY=your-generated-32-byte-key
GEMINI_API_KEY=your-gemini-api-key
X_CLIENT_ID=your-x-client-id
X_CLIENT_SECRET=your-x-client-secret
X_REDIRECT_URI=http://localhost:8000/api/x/callback
FRONTEND_URL=http://localhost:3000
```

#### Step 4 — Start the Backend
```bash
uvicorn app.main:app --reload --port 8000
```
You should see:
```text
INFO:     Uvicorn running on http://127.0.0.1:8000
[Scheduler] Background engine started.
```
Visit `http://localhost:8000/docs` to see the full API.

#### Step 5 — Set up the Frontend
Open a NEW terminal window:
```bash
cd nichetrend/frontend

# Install dependencies
npm install

# Copy env file
cp .env.local.example .env.local
```

The `.env.local` file should have:
```ini
NEXT_PUBLIC_API_URL=http://localhost:8000
```

#### Step 6 — Start the Frontend
```bash
npm run dev
```
Visit: `http://localhost:3000`

---

### Option B: Docker Setup (Easier)

```bash
# From the project root (nichetrend/)
cp backend/.env.example backend/.env

# Fill in backend/.env with your API keys (see instructions above)

docker-compose up --build
```
This starts PostgreSQL and the FastAPI backend together.  
Then run the frontend separately (`npm install && npm run dev` inside the `frontend` folder).

---

## Using the App

### First-Time Flow
1. **Register** at `http://localhost:3000/register`
2. Go to **Agent Setup** → fill in your niche, tone, posting mode
   - Start with "Draft Only" mode so you can review everything
3. Go to **Settings** → connect your X account (optional for testing)
4. Go to **Trends** → click "Refresh Topics" to discover trending themes
5. Go back to **Pending Approvals** → click "Generate Draft"
   - Wait ~10 seconds, then refresh the page
   - Your first AI-generated post will appear
6. Review it → click "Approve & Post" or "Reject"

### Posting Modes Explained

| Mode | What Happens |
|------|-------------|
| **Draft Only** | Everything goes to queue. You approve manually. |
| **Auto-Post, Manual Replies** | Posts publish automatically. Replies need approval. |
| **Full Auto** | Agent posts and replies without asking you. |

> **Tip:** Start with Draft Only. Trust the agent after a few days.

---

## Project Structure

```text
nichetrend/
├── backend/
│   ├── app/
│   │   ├── api/           ← API routes (auth, agent, topics, drafts, logs)
│   │   ├── core/          ← Config, database, security/JWT
│   │   ├── models/        ← SQLAlchemy database models
│   │   ├── schemas/       ← Pydantic request/response types
│   │   ├── services/      ← LLM, X API, Safety logic
│   │   ├── prompts/       ← Gemini prompt templates
│   │   ├── scheduler/     ← Background jobs engine
│   │   └── main.py        ← FastAPI entry point
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── dashboard/ ← All dashboard pages
│   │   │   ├── login/
│   │   │   └── register/
│   │   └── lib/           ← API client, auth context
│   ├── package.json
│   └── .env.local.example
└── docker-compose.yml
```

---

## API Reference

The backend exposes these endpoints (full docs at `/docs`):

| Method | URL | What It Does |
|--------|-----|--------------|
| POST | `/api/auth/register` | Create account |
| POST | `/api/auth/login` | Get JWT token |
| GET | `/api/auth/me` | Current user |
| PUT | `/api/agent/profile` | Save agent config |
| GET | `/api/agent/profile` | Get agent config |
| POST | `/api/agent/toggle` | Activate/deactivate |
| GET | `/api/x/authorize` | Get X OAuth URL |
| GET | `/api/x/callback` | X OAuth callback |
| GET | `/api/x/status` | Connection status |
| POST | `/api/topics/refresh` | Trigger discovery |
| GET | `/api/topics/` | List all topics |
| POST | `/api/drafts/generate` | Generate a draft |
| GET | `/api/drafts/` | List drafts |
| POST | `/api/drafts/{id}/approve` | Approve & publish |
| POST | `/api/drafts/{id}/reject` | Reject draft |
| GET | `/api/logs/` | Activity history |

---

## Deployment (Production)

### Backend → Render.com
1. Push code to GitHub
2. Go to [Render](https://render.com) → New Web Service
3. Connect your GitHub repo, set root to `backend/`
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn app.main:app --host 0.0.0.0 --port 8000`
6. Add all environment variables from `.env.example`
7. Add a PostgreSQL database from the Render dashboard
8. Update `DATABASE_URL` to the Render Postgres connection string

### Frontend → Vercel
1. Go to [Vercel](https://vercel.com) → Import GitHub repo
2. Set root directory to `frontend/`
3. Add env variable: `NEXT_PUBLIC_API_URL=https://your-render-backend-url.onrender.com`
4. Deploy

### Important for Production
- Set `X_REDIRECT_URI` to your live backend URL: `https://your-backend.onrender.com/api/x/callback`
- Update the X Developer Portal callback URL to match
- Generate a strong `JWT_SECRET_KEY` (32-byte hex)
- Use `ENVIRONMENT=production` in your env file

---

## Common Issues

- **"Cannot connect to database"**
  - Make sure PostgreSQL is running and the `DATABASE_URL` is correct.
  - On Windows: Start the PostgreSQL service in the Services panel.
- **"GEMINI_API_KEY not working"**
  - Make sure you copied the full key with no spaces.
  - Free tier has a 60 req/min limit — the agent respects this.
- **"X OAuth not working"**
  - Double-check the Callback URI matches exactly in the X Developer Portal.
  - Make sure your X app has "Read and Write" permissions enabled.
- **"Draft generation is slow"**
  - Normal. The Gemini API takes 2–5 seconds. The background task runs asynchronously.
  - Refresh the Pending page after 10–15 seconds.
- **Frontend shows blank / auth errors**
  - Make sure `NEXT_PUBLIC_API_URL` points to `http://localhost:8000`
  - Make sure the backend is running before starting the frontend.

---

## Costs

| Service | Cost |
|---------|------|
| **Gemini API** | Free up to 60 req/min (generous for 1 user) |
| **X Basic API** | $100/month (needed for search in production) |
| **X Free API** | $0 — can post tweets, limited search |
| **Render** (backend) | Free tier available (spins down after inactivity) |
| **Render** (Postgres) | Free 90 days, then ~$7/month |
| **Vercel** (frontend) | Free forever for personal use |

> **MVP total cost: $0–$7/month** if you use the Gemini free tier and the X free API tier.