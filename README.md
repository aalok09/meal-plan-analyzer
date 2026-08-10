# Plate — AI Meal Plan Analyzer

A meal plan generator that uses Gemini to pick meals and a local nutrition
dataset to compute exact macros — built to be fast, accurate, and cheap to run.

**Live demo:** _add your Vercel + Render URLs here after deploying_
**Repo:** github.com/aalok09/meal-plan-analyzer

---

## Why this architecture (interview talking points)

This is the part worth memorizing in your own words — it's what you'll get
asked about.

**1. Why doesn't the LLM calculate nutrition?**
LLMs are unreliable at arithmetic and prone to hallucinating nutrition
numbers. Instead, Gemini's only job is to *pick* foods and portions from a
known list; a local Python function (`compute_macros`) does the actual math
deterministically. This cuts latency (less for the model to generate),
cuts cost (smaller output), and removes an entire class of bugs.

**2. Why is there a cache?**
Identical requests (same calories/diet/goal/allergies) return instantly from
an in-memory dict instead of re-calling Gemini. In an interview, be ready to
say how you'd evolve this: Redis with a TTL, cache keyed by a hash of the
request, cache invalidation strategy.

**3. Why a separate `/api/swap-meal-item` endpoint?**
Swapping one food shouldn't cost a full AI regeneration. This endpoint does
pure local computation — a good example of "which parts of a system need AI,
and which parts don't."

**4. What would you change for scale?**
- Move the food list from a Python dict to a real DB (MongoDB or Postgres)
- Move nutrition data from hardcoded to the USDA FoodData Central API
- Add rate limiting per user (Flask-Limiter) so one user can't drain your
  Gemini quota
- Stream the Gemini response (SSE) so the UI can show partial results

---

## Project structure

```
meal-plan-analyzer/
├── backend/
│   ├── app.py              # Flask API — routes, Gemini call, macro calc
│   ├── nutrition_data.py   # Local food database (swap for USDA API later)
│   ├── requirements.txt
│   ├── .env.example
│   └── render.yaml         # Render deployment config
├── frontend/
│   ├── index.html          # Single-file UI (Tailwind CDN + vanilla JS)
│   └── vercel.json
└── README.md
```

---

## Run locally

**Backend**
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env      # then paste your Gemini API key in .env
python app.py             # runs on http://localhost:5000
```

Get a free Gemini API key: https://aistudio.google.com/app/apikey

**Frontend**
Just open `frontend/index.html` in a browser — it's a static file that
calls `http://localhost:5000` by default. To point it at a deployed
backend, edit this line near the top of the `<script>` tag:
```js
const API_BASE = window.API_BASE || "http://localhost:5000";
```
or set `window.API_BASE = "https://your-backend.onrender.com"` before the
script runs.

---

## Deploy

**Backend → Render**
1. Push this repo to GitHub
2. Render → New → Web Service → connect repo → root directory `backend`
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add env var `GEMINI_API_KEY`

**Frontend → Vercel**
1. Vercel → New Project → import repo → root directory `frontend`
2. Framework preset: Other (it's a static file, no build step)
3. After deploy, edit `index.html`'s `API_BASE` to your live Render URL,
   commit, redeploy

---

## What to add to your resume bullet

Something like:
> Built and deployed a full-stack AI meal planning tool (Flask, Gemini API,
> Next.js-ready frontend) that separates AI generation from nutrition
> computation to cut response latency and eliminate hallucinated macro data;
> deployed on Render/Vercel.

---

## 7-day learn-while-build plan

| Day | Build | Concept to be ready to explain |
|-----|-------|-------------------------------|
| 1 | Get backend running locally, test `/api/generate-plan` with curl/Postman | REST API design, JSON contracts, env vars for secrets |
| 2 | Read `compute_macros` line by line, add 3 new foods to `nutrition_data.py` | Why separate "AI decides" from "code computes" |
| 3 | Add the in-memory cache logic yourself from scratch (delete it, rewrite it) | Caching strategies, cache keys, TTL tradeoffs |
| 4 | Deploy backend to Render, test the live URL | CORS, environment config across dev/prod |
| 5 | Deploy frontend to Vercel, connect to live backend | Static hosting vs server hosting, client-server separation |
| 6 | Add one new feature: a "regenerate single meal" button calling Gemini for just that meal | Prompt scoping, cost/latency tradeoffs |
| 7 | Write the README explanations above in your own words, out loud, twice | This is literally interview rehearsal |

After each day, add 2-3 lines to a `NOTES.md` file: what you built, and
why you made the choice you made. That file is your interview prep.
