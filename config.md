## Project Structure

```
nba_team_draft/
├── backend/           # FastAPI app + NBA data fetching
│   ├── data/
│   │   ├── rosters.json          # Who drafted which teams (current season)
│   │   ├── season_records.json   # Completed-season W-L per participant (all-time page)
│   │   └── standings_cache.json  # Latest live standings (gitignored)
│   └── ...
├── frontend/          # React + Vite (TypeScript) app
└── scripts/           # Utility scripts (season snapshot generator)
```

## Local Development

### Prerequisites
- Python 3.10+ (e.g. `brew install uv`)
- Node.js 18+

### Backend

From the repo root:

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r backend/requirements.txt

# Start the API server (reload on file changes)
ADMIN_API_KEY=dev .venv/bin/uvicorn backend.main:app --reload --port 8000
```

API will be available at `http://localhost:8000`.
Interactive docs: `http://localhost:8000/docs`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

App will be available at `http://localhost:5173`. The Vite dev server proxies all `/api/*` requests to the backend at port 8000.

---

## Configuring Rosters

After running your draft, update `backend/data/rosters.json` directly (recommended) or POST to the admin endpoint:

```bash
curl -X POST http://localhost:8000/api/admin/rosters \
  -H "X-API-Key: dev" \
  -H "Content-Type: application/json" \
  -d '{
    "rosters": {
      "Alice": [1610612747, 1610612738],
      "Bob":   [1610612744, 1610612760],
      "Carol": [1610612748, 1610612749]
    }
  }'
```

To find NBA team IDs, run:

```bash
cd backend
python -c "from nba_api.stats.static import teams; import json; print(json.dumps(teams.get_teams(), indent=2))"
```

> **Note:** The recommended workflow is to edit `backend/data/rosters.json` directly and commit it.

## Starting a New Season

1. **Before** changing rosters, add last season's combined W-L per participant to `backend/data/season_records.json`.
2. Replace `backend/data/rosters.json` with the new picks.
3. Bump `CURRENT_SEASON` in `backend/config.py` and `frontend/src/pages/Dashboard.tsx`.

---

## Adding Historical Season Data

At the end of each season, generate a snapshot and commit it:

```bash
python scripts/fetch_season_final.py --season 2024-25
# Writes to backend/data/historical/2024-25.json
```

Then commit the file:

```bash
git add backend/data/historical/2024-25.json
git commit -m "Add 2024-25 final standings snapshot"
git push
```

The season will automatically appear in the season selector dropdown.

---

## Tech Stack

| Layer | Tool | License |
|---|---|---|
| Backend framework | [FastAPI](https://fastapi.tiangolo.com/) | MIT |
| NBA data | [nba_api](https://github.com/swar/nba_api) | MIT |
| Frontend | [React](https://react.dev/) + [Vite](https://vitejs.dev/) | MIT |
