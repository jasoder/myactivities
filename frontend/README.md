# MyActivities Frontend

React 19 + TypeScript + Vite SPA with Tailwind CSS v4 (Dracula palette), TanStack Query v5, and `openapi-fetch`.

## Features

- **Calendar Strip**: Compact 7-day microcycle view sized to fit mobile and desktop screens, with sticky week navigation, swipe gestures, Edit/Move mode (within-day reordering & cross-day rescheduling for planned workouts), and Done-activity locking.
- **Workout Views**: Create modal with standard, racket, and custom "Other" sports, plus expandable inline detail cards with warmup/sets/cooldown steps and status/date controls.
- **AI Coach Drawer**: Chat interface to generate plans, ask coaching Q&A, refine drafts, or add/swap/remove workouts with preview and confirmation.
- **Progress & Load Drawer**: Two-tab analytics view with an 8-week Progress bar chart, Sport Mix breakdown, Milestones, interactive CTL/ATL/TSB cards, 28-day Fitness vs Fatigue grid chart, and Weekly Recap.
- **Settings Drawer**: Profile metrics, active sports selector, training preferences, and Strava OAuth connection/sync.

## Architecture

```text
App.tsx (QueryClientProvider + AuthProvider)
  |
  +--[unauthenticated]--> AuthScreen (Sign In / Register + SportSelector)
  |
  +--[authenticated]----> Dashboard
                            |-- Header (App open Strava auto-sync + Refresh)
                            |-- CalendarStrip (7-Day View + Edit/Move Mode)
                            |     +-- WorkoutDetailInline (steps, status, move)
                            +-- BottomToolbar (AI | + | Progress/Load | Me)
                                  |-- AIChatDrawer
                                  |-- WorkoutModal
                                  |-- TrainingLoadDrawer
                                  |     |-- ProgressTab (8w Chart, Sport Mix, Milestones)
                                  |     +-- LoadTab (CTL/ATL/TSB, 28d Grid, Weekly Recap)
                                  +-- SettingsDrawer
                                        |-- GoalsTab (Sports, Weekly Hours, Rest Days)
                                        |-- MetricsTab (Profile, HR/Power/Pace Thresholds)
                                        +-- IntegrationsTab (Strava OAuth Connect & Sync)

All UI views ---> hooks/useQueries.ts (TanStack Query)
                      |
                      v
                  api/client.ts (openapi-fetch + schema.d.ts + 401 handler)
                      |
                      v
                  FastAPI (/api/v1/myactivities/*)
```

## Structure

```
frontend/
├── scripts/generate-api.js    # Fetches OpenAPI JSON into src/api/schema.d.ts
└── src/
    ├── api/                   # openapi-fetch client + generated types
    ├── components/            # analytics, auth, calendar, chat, layout, settings, workout
    ├── context/               # AuthContext (JWT session)
    ├── hooks/                 # TanStack Query hooks (useQueries.ts)
    └── utils/                 # Date helpers (date.ts) and sport icons/selector (sports.tsx)
```

## Scripts

```bash
npm install
npm run dev           # Start dev server at http://localhost:5173 (runs api:generate first)
npm run build         # Type-check and build dist/
npm run api:generate  # Refresh src/api/schema.d.ts from backend OpenAPI
npm run lint          # Run oxlint
```
