# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

### Backend
```bash
# From repo root — activate venv first if using one
uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python -r backend/requirements.txt
ADMIN_API_KEY=dev .venv/bin/uvicorn backend.main:app --reload --port 8000
```
Python 3.10+ required. Run from the **repo root**, not from inside `backend/`, because imports use the `backend.*` package path (e.g. `from backend.models import ...`).

### Frontend
```bash
cd frontend
npm install
npm run dev      # Vite dev server on :5173, proxies /api/* → localhost:8000
npm run build    # tsc -b && vite build → frontend/dist/
npm run lint
```

### Season snapshot (end of season)
```bash
python scripts/fetch_season_final.py --season 2024-25
# writes backend/data/historical/2024-25.json — commit the result
```

## Architecture

Runs locally only (no hosting, no database). FastAPI serves the API at `/api/*`; in dev, Vite proxies to it. If `frontend/dist/` exists (after `npm run build`), FastAPI also serves the built React app at `/` via `StaticFiles(html=True)`.

**Data flow for a page load:**
1. React `Dashboard` → `useParticipants(season)` hook → `GET /api/participants?season=...`
2. FastAPI reads `backend/data/rosters.json` (participant → list of NBA `team_id`s)
3. For the current season: `standings_store.py` reads `backend/data/standings_cache.json`; if missing (or from an older season), `nba_client.py` calls `LeagueStandingsV3` (one bulk call for all 30 teams) and writes it. The "Fetch Live Standings" button (`POST /api/standings/refresh`) forces a refetch
4. For historical seasons: `historical.py` reads `backend/data/historical/YYYY-YY.json`
5. Response assembled in `routers/participants.py` → sorted by aggregate win %

**No database.** All state lives in JSON files under `backend/data/`:
- `rosters.json` (committed) — current-season picks: participant → list of NBA integer `team_id`s
- `season_records.json` (committed) — completed-season aggregate W-L per participant; powers the all-time page together with the live current season
- `standings_cache.json` (gitignored) — last fetched live standings, tagged with its season
- `historical/*.json` (committed, currently none) — optional per-team end-of-season snapshots

`CURRENT_SEASON` lives in `backend/config.py` (backend) and `frontend/src/pages/Dashboard.tsx` (frontend).

**New season rollover:** (1) add last season's per-participant totals to `season_records.json` while `rosters.json` still has last season's picks, (2) replace `rosters.json` with the new picks, (3) bump `CURRENT_SEASON` in both places. The stale standings cache is ignored automatically.

**Admin endpoint** (`POST /api/admin/rosters`) is protected by `X-API-Key` header checked against `ADMIN_API_KEY` env var and overwrites `rosters.json`. Editing `rosters.json` directly and committing is simpler.

**NBA `team_id` values** are stable integers from the unofficial NBA stats API. To look them up:
```bash
python -c "from nba_api.stats.static import teams; import json; print(json.dumps(teams.get_teams(), indent=2))"
```

## Key files
- `backend/routers/participants.py` — main business logic: merges rosters with live/historical standings
- `backend/config.py` — `CURRENT_SEASON` and the data directory
- `backend/services/nba_client.py` — `LeagueStandingsV3` field mapping; if NBA API changes column names, fix here
- `backend/main.py` — router registration + static file mount (conditional on `frontend/dist/` existing)
- `frontend/src/pages/Dashboard.tsx` — top-level page; owns season state
- `frontend/src/hooks/useParticipants.ts` — all data fetching
