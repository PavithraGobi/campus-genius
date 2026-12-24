# Campus Genius: deploy steps

## 0. First, today: rotate Supabase keys
`backend/.env.example` has real keys in a public repo (commit 49e0179).
1. Supabase > Settings > API Keys: create new publishable and secret keys.
2. Use the **secret** key (`sb_secret_...`) as `SUPABASE_SERVICE_ROLE_KEY`.
3. **Disable the legacy anon and service_role keys.**
4. Settings > JWT Keys: move to signing keys and revoke the legacy JWT secret.
5. If `frontend/.env` or `backend/.env.save` ever held other real keys, rotate those too.
6. Check the `documents` and `chunks` tables for anything you did not add.

## 1. Apply the code
Unzip into your repo root (overwrite), then:

    git rm backend/app/services/ollama_client.py
    git rm --cached frontend/.env backend/.env.save
    git add -A
    git status          # no .env or .env.save may appear as added
    git commit -m "Deploy-ready: Gemini, secret cleanup"
    git push

Delete your local `backend/.env.save`. History still holds the old values, so rotation is what protects you.

## 2. Supabase
1. New project only: run `001_core_tables.sql`, then `002_match_chunks_function.sql`.
2. Run `backend/db/migrations/003_exact_vector_search.sql` in the SQL Editor.

## 3. Gemini key and old chunks
1. Create a key in Google AI Studio.
2. If you already have stored documents, put the new values in your local `backend/.env`, then:

       cd backend
       pip install -r requirements.txt
       python -m scripts.reembed

   Until this finishes, old documents give wrong matches.

## 4. Render (backend)
New > Web Service > your repo, free instance.
- Root directory: `backend`
- Build: `pip install -r requirements.txt`
- Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`
- Variables: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `GEMINI_API_KEY`,
  `GEMINI_MODEL` (use `gemini-3.5-flash-lite`), `CORS_ORIGINS`, `APP_ENV=production`

First `CORS_ORIGINS`: `http://localhost:5173`. Open `<render-url>/health`.

## 5. Vercel (frontend)
- Root directory: `frontend`, preset Vite
- Build: `npm run build`, output: `dist`
- Variable: `VITE_API_BASE_URL` = Render URL

## 6. CORS
Set Render `CORS_ORIGINS` to `https://<your-app>.vercel.app,http://localhost:5173` and redeploy.
Use the production URL; Vercel preview URLs will be blocked.

## Live test checklist
- [ ] `/health` returns ok
- [ ] After 20 idle minutes, the site shows "Waking up server…" and recovers
- [ ] Upload a text PDF, status becomes ready
- [ ] English, Tamil and Tanglish questions answer with page citations
- [ ] An unrelated question (e.g. cricket) says there is not enough information
- [ ] Viva questions generate
- [ ] Non-PDF and over-10 MB files show a clear error
- [ ] Phone screen: upload, ask, viva, library

## Limitations
- No login. Anyone with the link can use your Gemini quota, and "All ready documents"
  searches every visitor's uploads. Upload only public study material.
- PDFs are not stored, only their text chunks. Scanned PDFs are not supported.
- Viva uses only the first 8 chunks of a document.
- On Gemini's free tier, Google may use submitted content to improve its products.
- `MIN_SIMILARITY_THRESHOLD=0.35` was tuned for bge-m3 and is untested with Gemini.
