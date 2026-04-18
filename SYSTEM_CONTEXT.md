# NicheTrend Agent — System Context & Architecture Guide

This document provides a comprehensive overview of the **NicheTrend Agent** system architecture, technology stack, database schemas, and workflows. It is intended to serve as the ultimate reference context for AI assistants and developers working on this codebase.

---

## 1. High-Level Overview

NicheTrend Agent is an autonomous X (formerly Twitter) social media agent designed to:
- Discover trending topics in a specific niche.
- Autonomously generate highly context-aware posts and replies using Google Gemini AI.
- Manage an approval queue (Draft Only, Auto-Post, Full Auto modes).
- Ensure safety via duplicate detection, rate limiting, and banned phrase filtering.
- Run entirely as a self-hosted Full-Stack application.

### Key Components:
- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: Next.js 14 (React 18, TailwindCSS)
- **Database**: PostgreSQL 15+
- **AI Integration**: Google Generative AI (Gemini)
- **Scheduler**: APScheduler for background background job execution.

---

## 2. Directory Structure

```text
nichetrend/
├── backend/                  # FastAPI Application
│   ├── app/
│   │   ├── api/              # API Route Handlers (auth, agent, drafts, topics, x_auth, logs)
│   │   ├── core/             # Core settings, Database setup, Security/JWT logic
│   │   ├── models/           # SQLAlchemy ORM Models (schema.py)
│   │   ├── schemas/          # Pydantic schemas for request/response validation
│   │   ├── services/         # Business Logic (LLM integration, X API, Safety checks)
│   │   ├── prompts/          # Templates for Gemini prompts
│   │   ├── scheduler/        # APScheduler background tasks engine
│   │   └── main.py           # FastAPI entry point
│   ├── requirements.txt      # Python dependencies
│   ├── Dockerfile            # Backend Docker image config
│   └── .env.example          # Environment variables template
├── frontend/                 # Next.js Application
│   ├── src/
│   │   ├── app/              # Next.js App Router (dashboard, login, register, etc.)
│   │   └── lib/              # Frontend utilities (Axios API client, Auth Context)
│   ├── package.json          # Node dependencies
│   └── .env.local.example    # Frontend env template
└── docker-compose.yml        # Docker composition for easy local setup (Postgres + Backend)
```

---

## 3. Technology Stack Details

### Backend
- **Framework**: `fastapi==0.111.0`
- **Server**: `uvicorn[standard]==0.29.0`
- **Database ORM**: `sqlalchemy==2.0.30`
- **Database Drivers**: `asyncpg==0.29.0`, `psycopg2-binary==2.9.9`
- **Migrations**: `alembic==1.13.1`
- **Authentication**: `python-jose[cryptography]`, `passlib[bcrypt]`
- **Background Tasks**: `apscheduler==3.10.4`
- **AI Model**: `google-generativeai==0.7.2`
- **Validation**: `pydantic[email]`

### Frontend
- **Framework**: `next==14.2.3` (App Router)
- **UI Library**: `react==18`
- **Styling**: `tailwindcss==3.4.1`
- **Forms**: `react-hook-form`
- **HTTP Client**: `axios`
- **State/Cookie Management**: `js-cookie`
- **Icons**: `lucide-react`

---

## 4. Database Schema (SQLAlchemy Models)

The core domain entities are defined in `backend/app/models/schema.py`:

- **`User`**: Core user account, authenticated via JWT.
- **`SocialAccount`**: Holds connected X (Twitter) credentials (OAuth 2.0). Stores encrypted auth/refresh tokens.
- **`AgentProfile`**: User-specific configuration for the AI Agent.
  - *Fields*: `niche`, `sub_niche`, `tone`, `posting_mode` (draft_only, auto_post_manual_reply, full_auto), `banned_phrases`, `cadence_minutes`, etc.
- **`TopicCandidate`**: Topics discovered via X Search or other sources.
  - *Status*: `pending`, `used`, `skipped`.
- **`ContentDraft`**: AI-generated posts or replies.
  - *Type*: `post`, `reply`
  - *Status*: `draft`, `approved`, `published`, `rejected`
- **`ReplyTarget`**: X posts discovered as candidates for replies.
  - *Status*: `pending`, `replied`, `skipped`.
- **`ActionLog`**: Audit trail of agent activities.
  - *Action Types*: `post_generated`, `safety_block`, `published`, `reply_sent`.

---

## 5. API Endpoints

FastAPI endpoints are grouped by functionality:

| Router Prefix | Example Endpoints | Purpose |
|---------------|-------------------|---------|
| `/api/auth`   | `/register`, `/login`, `/me` | JWT Authentication & Account Creation. |
| `/api/agent`  | `/profile` (GET/PUT), `/toggle` (POST) | Configure the AI agent personality and active state. |
| `/api/x`      | `/authorize`, `/callback`, `/status` | X (Twitter) OAuth 2.0 integration. |
| `/api/topics` | `/refresh` (POST), `/` (GET) | Discover new trending topics using external APIs. |
| `/api/drafts` | `/generate`, `/`, `/{id}/approve`, `/{id}/reject` | Manage the AI content creation and approval queue. |
| `/api/logs`   | `/` (GET) | Fetch the historical activity stream. |

---

## 6. Workflows & Core Logic

### Content Generation Workflow
1. **Topic Discovery**: The background scheduler or manual trigger fetches trending topics for the user's niche. These are stored as `TopicCandidate` rows.
2. **Draft Generation**: Gemini AI uses the `AgentProfile` context (niche, tone, rules) and `TopicCandidate` context to generate a draft.
3. **Safety Check**: Content is evaluated against `banned_phrases` and duplicate thresholds.
4. **Queuing**: The generated text is saved as a `ContentDraft`.
5. **Approval/Publishing**:
   - In *Draft Only*, the user must manually click "Approve" on the frontend.
   - In *Auto-Post*, the system automatically fires the API request to X to publish the draft.

### Scheduler
The `APScheduler` runs background jobs asynchronously. It manages cadence loops (e.g., checking if it's time to generate a post or check for replies based on `cadence_minutes`).

### X (Twitter) API Integration
Uses OAuth 2.0. Requires Client ID and Client Secret. The backend receives a callback code, exchanges it for an Access Token, and securely stores it in the `SocialAccount` model.

---

## 7. Development & Deployment

### Local Environment Setup
- **Docker**: `docker-compose up --build` spins up PostgreSQL and the FastAPI backend on port `8000`.
- **Frontend**: `npm install` and `npm run dev` to start the Next.js server on port `3000`.
- **Env Variables Needed**: `DATABASE_URL`, `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `X_CLIENT_ID`, `X_CLIENT_SECRET`, `FRONTEND_URL`, `NEXT_PUBLIC_API_URL`.

### Production Deployment
- Backend designed for platforms like Render (using Docker or native Python runtime).
- Frontend designed for Vercel.
- The PostgreSQL database should be a hosted instance (Render Postgres, AWS RDS, etc.).

---

**Note to AI Agents**: When asked to modify logic, always ensure you respect the separation of concerns. Do not bypass the `services` layer for business logic. Ensure Next.js components fetch data from the FastAPI endpoints using the shared Axios client configuration.
