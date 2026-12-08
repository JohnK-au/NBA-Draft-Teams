"""
Completed-season aggregate records, stored in backend/data/season_records.json:
{
  "2025-26": { "John": {"wins": 191, "losses": 219}, ... },
  ...
}
One entry per participant per completed season: the combined W-L of their drafted teams.
Add a season here at the end of each year, before replacing rosters.json.
"""

from backend.config import DATA_DIR
from backend.services import json_file

RECORDS_PATH = DATA_DIR / "season_records.json"


def load() -> dict[str, dict[str, tuple[int, int]]]:
    """Return {participant_name: {season: (wins, losses)}}."""
    raw = json_file.read(RECORDS_PATH, default={})
    records: dict[str, dict[str, tuple[int, int]]] = {}
    for season, people in raw.items():
        for name, r in people.items():
            records.setdefault(name, {})[season] = (r["wins"], r["losses"])
    return records
