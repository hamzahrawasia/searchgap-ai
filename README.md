# SearchGap AI

SearchGap AI is a B2B micro-SaaS for **Local SEO** and **Digital / GEO** audits. It supports two audit pipelines:

- **Local Mode** — Maps grid rankings, Google Places competitor profiles, Gemini gap synthesis.
- **Digital Mode** — Organic SERP competitors, page crawl (BeautifulSoup), Gemini semantic gap synthesis.

## What it does (Local Mode)

1. **Grid scraper** — Serper Maps API at nine coordinates around your target (`~1 km` spacing).
2. **Grid analysis** — Rank visibility, competitor frequency, target coverage.
3. **Competitor profiles** — Google Places API (New) for top recurring competitors.
4. **Gap synthesis** — Gemini produces a JSON gap analysis and prioritized to-dos.
5. **Output serializer** — Validates and normalizes the final action plan.

The React UI shows a 3×3 heatmap, visibility summary, and action plan cards.

## What it does (Digital Mode)

1. **SERP scraper** — Serper Google Search API for top organic results.
2. **Deep crawler** — httpx + BeautifulSoup extracts headings and paragraphs from target + competitors.
3. **Gap synthesis** — Gemini compares semantic entities, topics, and structure vs competitors.
4. **Output serializer** — Validates and normalizes the final action plan.

The React UI shows SERP rankings, crawl summary, and action plan cards.

## Prerequisites

- **Python 3.12+**
- **Node.js 18+** (for the frontend)
- API keys (for live mode):
  - [Serper](https://serper.dev/) — Maps grid search
  - [Google Cloud](https://console.cloud.google.com/) — Places API (New) + Maps API key
  - [Google AI Studio](https://aistudio.google.com/) — Gemini API key

## Quick start

### 1. Clone and create a virtual environment

```powershell
cd c:\dev\searchgap-ai
python -m venv .venv
.venv\Scripts\pip install -e "backend[dev]"
```

### 2. Configure environment

Copy `.env.example` to `.env` at the repo root:

```powershell
copy .env.example .env
```

**Mock mode (no API keys, good for development and tests):**

```env
MAPS_SEARCH_PROVIDER=mock
PLACES_PROVIDER=mock
GAP_SYNTHESIS_PROVIDER=mock
ORGANIC_SEARCH_PROVIDER=mock
PAGE_CRAWLER_PROVIDER=mock
```

**Live mode (Local):**

```env
MAPS_SEARCH_PROVIDER=serper
SERPER_API_KEY=your_serper_key

PLACES_PROVIDER=google
GOOGLE_MAPS_API_KEY=your_google_key

GAP_SYNTHESIS_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_key
GEMINI_MODEL=gemini-2.5-flash
```

**Live mode (Digital)** — add to the above or use standalone:

```env
ORGANIC_SEARCH_PROVIDER=serper
PAGE_CRAWLER_PROVIDER=beautifulsoup
GAP_SYNTHESIS_PROVIDER=gemini
SERPER_API_KEY=your_serper_key
GEMINI_API_KEY=your_gemini_key
```

> **Important:** After changing `.env`, restart the API server. Providers are loaded once at startup.

### 3. Run the API

```powershell
.venv\Scripts\python backend\scripts\run_api.py
```

- Health: http://localhost:8000/health  
- OpenAPI docs: http://localhost:8000/docs  
- Local audit: `POST http://localhost:8000/audit/local`
- Digital audit: `POST http://localhost:8000/audit/digital`

### 4. Run the frontend

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — Vite proxies `/api` to the backend. Use the mode toggle for Local vs Digital audits.

## API examples

**Local:**

```json
POST /audit/local
{
  "keyword": "plumber",
  "center_lat": 40.7580,
  "center_lng": -73.9855,
  "target_place_id": "ChIJ..."
}
```

**Digital:**

```json
POST /audit/digital
{
  "keyword": "project management software",
  "target_url": "https://example.com"
}
```

## Cost per live audit (approximate)

| Mode | Calls |
|------|-------|
| Local — Serper Maps grid | 9 |
| Local — Google Places | ~4 |
| Digital — Serper Search | 1 |
| Digital — HTTP page crawls | ~10 |
| Both — Gemini gap synthesis | 1 |

Use mock providers while developing to avoid charges.

### Google Place ID (Local Mode)

Use the [Place ID Finder](https://developers.google.com/maps/documentation/javascript/examples/places-placeid-finder) or inspect a business URL on Google Maps. Place IDs start with `ChIJ` (not Serper `cid` values).

## Error handling

External API failures return JSON with a `detail` message (and optional `service` field) instead of raw stack traces:

| Situation | HTTP | What to do |
|-----------|------|------------|
| Invalid request / bad Place ID | 400 | Fix the payload |
| Serper / Gemini quota or rate limit | 429 | Wait, upgrade plan, or use mock |
| Invalid API key or permission denied | 502 | Fix `.env`, enable APIs, restart server |
| Gemini / serializer output invalid | 502 | Retry; check model and prompts |

The UI surfaces `detail` from failed responses.

## Scripts

| Script | Purpose |
|--------|---------|
| `backend/scripts/run_api.py` | Start FastAPI with reload |
| `backend/scripts/spike_grid.py` | CLI grid scraper spike |
| `backend/scripts/spike_maps.py` | Maps provider spike |

## Tests

```powershell
cd backend
..\.venv\Scripts\python -m pytest -q
```

Tests force mock providers so your local `.env` does not affect CI-style runs.

## Project layout

```
searchgap-ai/
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routes
│   │   ├── graph/        # LangGraph local + digital audit pipelines
│   │   ├── providers/    # Serper, Places, Gemini, organic, crawler (+ mocks)
│   │   ├── scrapers/     # Grid, SERP, crawl, enrichment
│   │   └── synthesis/    # Gap prompts, serializer
│   └── tests/
├── frontend/             # React + Vite + Tailwind UI
├── .env.example
└── README.md
```

## Roadmap

- LLM share-of-voice (Perplexity) for Digital Mode
- Firecrawl crawler provider
- Audit history (Supabase / Postgres)
- Auth, SSE progress, background workers
