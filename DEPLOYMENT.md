# Deployment guide (Vercel + Render + Supabase)

You create the accounts and enter the secrets yourself. Nothing here is deployed until you do these steps.

## 1. Database — Supabase
1. supabase.com → New project → set a database password (save it).
2. Project Settings → Database → copy the **Connection string (URI)**. Use the *Session pooler* string if the direct one fails on Render.
3. Replace `[YOUR-PASSWORD]` in it. This is your `DATABASE_URL`.

## 2. Backend — Render
1. Push the repo to GitHub (see README / report).
2. Render → New → **Blueprint** → pick the repo (it reads `render.yaml`). Or New → Web Service with root `backend`, build `pip install -r requirements.txt`, start `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
3. Set environment variables: `DATABASE_URL`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `REVIEWER_EMAIL`, `REVIEWER_PASSWORD`, `CORS_ORIGINS` (put your Vercel URL after step 4; for now `http://localhost:5173`). `SECRET_KEY` is auto-generated.
4. Deploy; open `https://<service>.onrender.com/health` — expect `{"status":"ok",...}`.

## 3. Frontend — Vercel
1. Vercel → Add New → Project → import the repo, **Root Directory = `frontend`** (Vite is auto-detected; `vercel.json` handles page refreshes).
2. Environment variable: `VITE_API_URL` = your Render URL (no trailing slash).
3. Deploy.

## 4. Connect them
Go back to Render → Environment → set `CORS_ORIGINS` to your Vercel URL (e.g. `https://my-app.vercel.app`) → save (it redeploys). Open the Vercel site: the "Live" dot should be green.
Preview URLs: set `CORS_ORIGIN_REGEX` to `https://.*\.vercel\.app`.

## 5. After deploying
Edit the README placeholders (`ADD-VERCEL-URL-HERE`, `ADD-RENDER-URL-HERE`). Free Render services sleep after idle time, so the first request can take ~50 s.
