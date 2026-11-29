# AI-Based Disaster and Emergency Social Media Monitoring System

A command-center web app that reads public disaster-related posts (English, Hindi, Punjabi), filters noise, finds duplicates, and extracts **what happened, where, what is needed and how urgent it is** — then shows it on dashboards and a real map for human reviewers.

> **Live demo:** Frontend: `ADD-VERCEL-URL-HERE` · API: `ADD-RENDER-URL-HERE` · API docs: `ADD-RENDER-URL-HERE/docs`
> *(Not deployed yet. Replace the placeholders after you deploy — see [DEPLOYMENT.md](DEPLOYMENT.md).)*

## Important honesty notes
- **Demo data is simulated.** The built-in disaster events (floods, earthquakes, fires) are written for testing and are labelled `SIMULATED` everywhere in the UI. They are not real people or real emergencies.
- **AI output is a prediction.** Rescue requests and casualty claims are **never auto-verified**. A signed-in reviewer must verify or reject them, with a note, and every change is logged.
- **No scraping.** The app does not scrape any social platform. Data comes from simulation, manual entry, CSV/JSON import, or an *optional* official-API connector (Bluesky).

## Features
Ten pages: Overview · Live Monitoring · Emergency Map · Rescue Requests · Resource Offers · Emergency Needs · Verification Center · Analytics & Reports · Multilingual Monitoring · Settings.
- Live updates over WebSocket (with polling fallback), filters, search, sorting
- Manual post submission, CSV/JSON import, live analyser (try any text)
- Leaflet + OpenStreetMap map using real coordinates only (unknown places stay unmapped, never guessed)
- Verification workflow with audit history, roles (viewer / reviewer / admin)
- Analytics computed from stored data + a model evaluation on a labelled test set

## Tech stack
| Part | Tools |
|---|---|
| Frontend | React 19, Vite, TypeScript, Tailwind CSS v4, Lucide, Recharts, React-Leaflet |
| Backend | Python, FastAPI (REST + WebSocket), SQLAlchemy 2, Alembic, JWT + bcrypt |
| Database | SQLite locally; PostgreSQL (Supabase) in production |
| NLP / ML | scikit-learn (TF-IDF + Logistic Regression), custom multilingual lexicons, gazetteer |

## Architecture
```
Browser (React) ──REST + WebSocket──▶ FastAPI ──▶ NLP pipeline ──▶ SQLAlchemy ──▶ SQLite / Postgres
   Vercel                              Render        (in-process)                    Supabase
```
Sources (simulation, manual, import, optional Bluesky) → `ingest_text()` → `analyze()` → stored post + locations + needs + history → WebSocket broadcast → dashboards refetch.

## Install and run (Windows)
Needs Python 3.12+ and Node 20+.
1. Double-click `setup.bat`, then open `backend\.env` and set `SECRET_KEY`, `ADMIN_PASSWORD`, `REVIEWER_PASSWORD`.
2. Double-click `run-backend.bat` (API on http://localhost:8000, docs at `/docs`).
3. Double-click `run-frontend.bat` (app on http://localhost:5173).
4. Sign in with the admin/reviewer email and password you put in `.env`.

Manual commands: `cd backend && python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt && uvicorn app.main:app --reload` and `cd frontend && npm install && npm run dev`.

## Environment variables
Backend (`backend/.env`, see `backend/.env.example`): `ENVIRONMENT`, `DATABASE_URL`, `SECRET_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `REVIEWER_EMAIL`, `REVIEWER_PASSWORD`, `PUBLIC_READ`, `CORS_ORIGINS`, `CORS_ORIGIN_REGEX`, `SEED_DEMO_DATA`, `AUTO_CREATE_TABLES`, `BLUESKY_HANDLE`, `BLUESKY_APP_PASSWORD`.
Frontend (`frontend/.env.local`): `VITE_API_URL` only. **Never put secrets in the frontend** — everything there is public.

## Database
Local: SQLite file is created automatically. Production: set `DATABASE_URL` to the Supabase connection string and run `alembic upgrade head` (Render's start command does this). Tables: users, posts, post_locations, post_needs, processing_history, verification_events, evaluation_results, app_settings.

## API (summary — full interactive docs at `/docs`)
`GET /health` · `POST /api/auth/login` · `GET /api/auth/me` · `GET /api/posts` (filters: search, category, disaster_type, urgency, verification, language, need, simulated, sort, limit, offset) · `GET /api/posts/{id}` · `GET /api/posts/{id}/history` · `POST /api/posts` · `POST /api/posts/import` · `PATCH /api/posts/{id}/verification` · `POST /api/nlp/analyze` · `GET /api/stats/{overview,analytics,needs,resources}` · `GET /api/map/markers` · `GET/PUT /api/settings` · `GET /api/system` · `POST /api/simulation/{seed,start,stop,reset}` · `DELETE /api/simulation` · `GET /api/evaluation` · `POST /api/evaluation/run` · `POST /api/integrations/bluesky/pull` · `WS /ws`.
Reading is open when `PUBLIC_READ=true`; submitting/verifying needs reviewer or admin; settings/data management need admin.

## How the AI / NLP works (plain explanation)
1. **Language detection** from the writing script (Latin→English, Devanagari→Hindi, Gurmukhi→Punjabi) plus a small romanised-Hindi word check.
2. **Rules + word lists** per language find the disaster type, needs (food, water, medicine, shelter, rescue, boat…), casualty mentions and people counts.
3. **Location extraction** matches ~110 Indian cities/states from a built-in gazetteer with real coordinates. Unknown places are kept as text with no coordinates.
4. **Classifier**: TF-IDF character n-grams + Logistic Regression (trained at startup on templated examples) predicts *rescue request / resource offer / general update / irrelevant*; its score is blended 65/35 with rule cues.
5. **Urgency**: additive score from danger words, trapped/people counts, medical need, time pressure.
6. **Duplicates**: Jaccard similarity on word shingles, with guards so different places or numbers are never merged.
7. **Confidence** = weighted mix of category, hazard, location and language confidence; low-confidence posts are flagged for review.

## Testing
- Backend: `cd backend && python -m pytest` → **31 tests** (NLP in 3 languages, API auth/permissions, import, verification, WebSocket, evaluation).
- Frontend: `npm run typecheck && npm run build`.
- Browser smoke test (headless Chrome): all 10 pages loaded with no JavaScript errors; sign-in, search, live card arrival and the analyser worked; mobile width (390 px) had no sideways scrolling.

## Evaluation methodology
`backend/app/data/eval_set.json` holds 68 hand-labelled posts (30 EN, 20 HI, 18 PA) and 12 duplicate pairs. The Analytics page computes accuracy, precision/recall/F1, a confusion matrix and latency from a real run (`POST /api/evaluation/run`). Latest run in development: classification 86.7%, relevance F1 99.2%, location F1 94.3%, needs F1 97.4%, disaster type 96.7%, urgency 60.0% (93.3% within one level), language 100%. **These are development-set results**: the same set guided word-list tuning, so real-world scores will be lower.

## Limitations
- Small labelled set; metrics are optimistic. Urgency is subjective and weakest.
- Romanised Hindi ("Hinglish") only partly supported; other languages not supported.
- Classifier is trained on templated examples, not on real social-media data.
- Gazetteer covers ~110 Indian places; villages/neighbourhoods are unmapped.
- No real-time social feed unless you add Bluesky credentials; **the Bluesky connector and PostgreSQL/Supabase path are written but not tested against live services** in development.
- Sarcasm, images and video are not understood.
- Simulation runs inside the API process; free Render instances sleep when idle.
- Not a certified emergency system — it supports human reviewers and must not replace official channels.
