# MyActivities

Full-stack endurance training tracker with Strava sync and an AI adaptive coach.

## Stack

- **Backend**: FastAPI (`/api/v1`), SQLAlchemy 2.0 (async), PostgreSQL 14, JWT + Argon2id
- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS v4, TanStack Query, `openapi-fetch`
- **AI Engine**: OpenAI-compatible or Anthropic LLM client with built-in physiological fallback

## Quick Start (Docker)

```bash
docker compose up --build -d
```

- API & Swagger docs: `http://localhost:8000/api/v1/docs`
- Stop containers: `docker compose down`
- PostgreSQL shell: `docker compose exec db psql -U postgres -d myactivities-test`

## Deploy on Vercel

`vercel.json` deploys `frontend/` (Vite) and `Dockerfile` (FastAPI) together under one domain (`/api/v1/*` -> backend, `/*` -> frontend). Attach a managed PostgreSQL database (e.g. Neon or Supabase) and set `DATABASE_URL` and `JWT_SECRET_KEY` in Vercel project environment variables. For shared rate limiting across containers, attach an Upstash Redis database (`UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN`) and configure a Vercel Firewall Rate Limit rule on `POST /api/v1/myactivities/ai/generate-plan`.

## Local Development

### Backend

```bash
pip install -r requirements.txt
python -m src.app.db.manage
cd src && uvicorn app.main:app --reload
```

Run tests:

```bash
pytest
```

### Frontend

```bash
cd frontend
npm install
npm run dev      # http://localhost:5173 (auto-syncs OpenAPI types)
npm run build    # Type-check and production build
```

## Project Structure

```
├── frontend/src/        # React SPA (api, components, context, hooks, utils)
├── src/app/
│   ├── api/routers/     # auth, user, activities, strava, ai
│   ├── ai/              # LLM transport (client), deterministic fallback planner, adaptive planner, CTL/ATL/TSB load
│   ├── core/            # Security (JWT, Argon2id)
│   ├── db/              # Async SQLAlchemy session & init
│   ├── integrations/    # Strava API client
│   ├── models/          # Athlete, Activity, ActivityMetric, WeekPlan, TrainingPreference
│   ├── schemas/         # Typed Pydantic v2 OpenAPI schemas (auth, user, activities, ai)
│   └── services/        # Business logic & Strava sync
└── tests/               # Pytest suite
```

## API Endpoints (`/api/v1/myactivities`)

- **Auth (`/auth`)**: `POST /register`, `POST /login`
- **User (`/user`)**: `GET|PUT|DELETE /`, `DELETE /strava`, `GET|PUT /preferences`, `GET /activities`
- **Activities (`/activities`)**: `POST /`, `GET /detail/{id}`, `PUT|DELETE /{id}`
- **Strava (`/strava`)**: `GET /auth-url`, `POST /oauth/callback`, `POST /sync`, `GET|POST /webhook`
- **AI Coach (`/ai`)**: `GET /training-load`, `POST /generate-plan`, `POST /confirm-plan`, `GET /weekly-recap`

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql+asyncpg://postgres:myactivities@db:5432/myactivities-test` | Async PostgreSQL URL |
| `JWT_SECRET_KEY` | `dev-insecure-secret-key-...` | JWT signing key (set in prod) |
| `DB_POOL_MODE` | - | Set `null` for serverless `NullPool` |
| `STRAVA_CLIENT_ID` | - | Strava OAuth client ID |
| `STRAVA_CLIENT_SECRET` | - | Strava OAuth client secret |
| `STRAVA_VERIFY_TOKEN` | `STRAVA_WEBHOOK_VERIFY_TOKEN` | Strava webhook verify token |
| `AI_API_URL` | - | OpenAI-compatible or Anthropic endpoint |
| `AI_API_KEY` | - | AI provider API key |
| `AI_MODEL` | - | AI model name |
| `AI_BACKUP_MODEL` | - | Optional fast fallback model before built-in planner |
| `ALLOWED_ORIGINS` | `http://localhost:5173,...` | Comma-separated CORS origins |
| `UPSTASH_REDIS_REST_URL` | - | Optional Upstash Redis REST URL for shared rate limiting |
| `UPSTASH_REDIS_REST_TOKEN` | - | Optional Upstash Redis REST token |

## Architecture

### System Overview

```text
+-----------------------------------+
|  React 19 SPA (Vite + TanStack)   |
+-----------------+-----------------+
                  | HTTPS (/api/v1/myactivities/*)
                  v
+-----------------------------------+
|  FastAPI App                      |
|  - CORS, Security Headers,        |
|    Sliding-Window Rate Limiter    |
+-----------------+-----------------+
                  |
      +-----------+-----------+-----------+-----------+
      |                       |           |           |
      v                       v           v           v
+-----------+           +----------+ +--------+ +---------------+
| Auth/User |           |Activity/ | | Strava | | AI Planner &  |
| JWT+Argon |           |Athlete   | | Sync   | | Load (CTL/ATL)|
| +Fernet   |           |Services  | |Service | | + Fallback    |
+-----+-----+           +----+-----+ +---+----+ +-------+-------+
      |                      |           |              |
      +----------------------+-----+-----+              |
                             |     |                    |
                             v     v                    v
                    +---------------+          +-----------------+
                    | PostgreSQL 14 |          | External APIs   |
                    | - athletes    |          | - Strava API v3 |
                    | - activities  |          | - OpenAI /      |
                    | - metrics     |          |   Anthropic LLM |
                    | - week_plans  |          +-----------------+
                    | - preferences |
                    +---------------+
```

### Data Model

```text
ATHLETE 1-----0..1 TRAINING_PREFERENCE
   |
   +--- 1-----0..* WEEK_PLAN 1-----0..* ACTIVITY 1-----0..1 ACTIVITY_METRIC
   |                                       ^
   +--- 1-----0..* ------------------------+
```

### AI Coach & Strava Sync Flow

```text
Strava Sync:
  Browser ---> POST /strava/sync ---> StravaClient (Fernet-decrypted token)
          <--- 200 (synced count) <--- Upsert completed activities in Postgres

AI Coach Plan:
  Browser ---> POST /ai/generate-plan ---> Load (90d CTL/ATL + recent 20 sports)
                                            |
                                            v
                                      LLM (or built-in fallback)
          <--- Draft Plan / Q&A     <-------+
  Browser ---> POST /ai/confirm-plan ---> Save WeekPlan + planned Activities
```

## License

MIT
