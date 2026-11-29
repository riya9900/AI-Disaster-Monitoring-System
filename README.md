# AI-Based Disaster and Emergency Social Media Monitoring System

An AI-powered emergency command-center web application that monitors public social media posts across English, Hindi, and Punjabi during disasters. The system filters noise, identifies duplicate reports, extracts actionable locations and emergency needs, and visualizes structured insights on interactive dashboards and maps for human reviewers.

> **Live Demo:** [Frontend](ADD-VERCEL-URL-HERE) · [API](ADD-RENDER-URL-HERE) · [API Docs](ADD-RENDER-URL-HERE/docs)  
> *(Replace placeholders after deployment — see [DEPLOYMENT.md](DEPLOYMENT.md))*

---

## ⚡ Key Features

- **Real-Time Monitoring**: Live feed updates over WebSockets (with polling fallback), multi-parameter search, and urgency sorting.
- **Interactive Emergency Map**: Verified coordinate visualization using Leaflet and OpenStreetMap (unresolved locations remain unpinned to prevent false reporting).
- **Multilingual NLP Pipeline**: Language identification, need extraction, and hazard classification for English, Hindi, and Punjabi disaster updates.
- **Human-in-the-Loop Verification**: Structured reviewer and admin workflow with full audit logging for verifying rescue requests and claims.
- **Emergency Need & Resource Matching**: Automated extraction of critical requirements (food, water, medicine, rescue boats, and shelter).
- **Flexible Ingestion**: Manual submission modal, CSV/JSON bulk import, interactive live text analyzer, and optional Bluesky API integration.

---

## 🛠 Tech Stack

| Domain | Technologies |
|---|---|
| **Frontend** | React 19, Vite, TypeScript, Tailwind CSS v4, Lucide Icons, Recharts, React-Leaflet |
| **Backend** | Python 3.12+, FastAPI (REST & WebSockets), SQLAlchemy 2, Alembic, JWT & Bcrypt |
| **Database** | SQLite (local development), PostgreSQL / Supabase (production) |
| **NLP & ML** | scikit-learn (TF-IDF + Logistic Regression), Custom Multilingual Lexicons, Indian Gazetteer |

---

## 🏗 Architecture & Workflow

```
[ Sources ] (Simulation / Manual Entry / CSV/JSON Import / Bluesky API)
      ↓
[ FastAPI Backend ] ──▶ Ingestion & Preprocessing
      ↓
[ NLP Pipeline ] ────▶ Language Detection → Rule Lexicons → ML Classifier → Deduplication
      ↓
[ Database ] ────────▶ SQLAlchemy ORM (SQLite / PostgreSQL)
      ↓
[ Real-Time Broadcast ] ──▶ WebSockets ──▶ React Dashboard & Leaflet Map
```

1. **Ingest**: Disaster reports enter the system via manual entry, file import, or live simulation.
2. **Analyze**: The NLP pipeline identifies language, classifies categories (rescue, offer, general update), extracts locations and needs, and calculates urgency scores.
3. **Dispatch & Review**: Verified insights are broadcast over WebSockets to dashboards for human verification and disaster response coordination.

---

## 🧠 How the AI / NLP Works

- **Language Identification**: Script-based detection (Latin for English, Devanagari for Hindi, Gurmukhi for Punjabi) supplemented by romanised Hindi checks.
- **Information Extraction**: Domain-specific lexicons extract disaster types, urgent needs (medical, shelter, food, boats), and casualty/trapped person counts.
- **Geographic Mapping**: Matches place mentions against an Indian gazetteer (~110 cities/states) with verified coordinates.
- **Hybrid Classification**: Combines TF-IDF character n-grams + Logistic Regression with rule-based heuristics to classify post intents.
- **Deduplication & Urgency**: Jaccard similarity on word shingles identifies duplicate reports; an additive rule-based model assesses situational urgency.

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.12+**
- **Node.js 20+** and npm

### Quick Setup (Windows)
1. Run `setup.bat` to configure backend and frontend environments.
2. Configure credentials in `backend\.env` (see below).
3. Start backend: Run `run-backend.bat` (API: `http://localhost:8000`, interactive docs: `http://localhost:8000/docs`).
4. Start frontend: Run `run-frontend.bat` (UI: `http://localhost:5173`).

### Manual Setup
```bash
# Backend Setup
cd backend
python -m venv .venv
# On Windows: .venv\Scripts\activate | On Unix: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend Setup
cd frontend
npm install
npm run dev
```

---

## 🔐 Environment Variables

> **Important:** Never commit `.env` files or expose API keys/passwords in public repositories or frontend client bundles.

- **Backend (`backend/.env`)**: Copy from `backend/.env.example` and set:
  - `SECRET_KEY`, `ADMIN_PASSWORD`, `REVIEWER_PASSWORD`
  - `DATABASE_URL` (defaults to local SQLite if omitted)
  - Optional: `CORS_ORIGINS`, `BLUESKY_HANDLE`, `BLUESKY_APP_PASSWORD`
- **Frontend (`frontend/.env.local`)**: Set `VITE_API_URL` (defaults to `http://localhost:8000`).

---

## 🧪 Testing

- **Backend Tests**: Run unit and integration tests covering the NLP pipeline, authentication, verification, and API endpoints:
  ```bash
  cd backend
  pytest
  ```
- **Frontend Verification**: Check TypeScript types and production build integrity:
  ```bash
  cd frontend
  npm run typecheck
  npm run build
  ```

---

## ⚠️ Limitations & Disclaimer

- **Decision-Support Tool**: This application is built to assist human reviewers and relief coordinators. It is **not** a certified replacement for official emergency dispatch systems (such as 911 / 112).
- **Simulated Demonstration**: Sample disaster scenarios included in the demo environment are simulated for evaluation and testing.
- **Human Verification Required**: High-stakes predictions, casualty counts, and rescue requests must be verified by designated reviewers prior to action.
- **Geographic Coverage**: Built-in location resolution focuses on ~110 major Indian urban centers and states; unmapped local regions remain unpinned.
