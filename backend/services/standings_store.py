"""
Caches the latest live standings in backend/data/standings_cache.json (gitignored),
so a server restart doesn't have to hit the NBA API again.

The file records which season it holds; a cache from a previous season is ignored,
so bumping CURRENT_SEASON automatically triggers a fresh fetch.
"""

from datetime import datetime, timezone
from backend.config import CURRENT_SEASON, DATA_DIR
from backend.models import TeamStats
from backend.services import json_file

CACHE_PATH = DATA_DIR / "standings_cache.json"


def get_cached_standings() -> tuple[list[TeamStats], datetime | None]:
    """Return (teams, fetched_at), or ([], None) if there is no cache for the current season."""
    data = json_file.read(CACHE_PATH, default=None)
    if not data or data.get("season") != CURRENT_SEASON:
        return [], None
    teams = [TeamStats(**t) for t in data["teams"]]
    return teams, datetime.fromisoformat(data["fetched_at"])


def save_standings(teams: list[TeamStats]) -> datetime:
    now = datetime.now(timezone.utc)
    json_file.write(CACHE_PATH, {
        "season": CURRENT_SEASON,
        "fetched_at": now.isoformat(),
        "teams": [t.model_dump() for t in teams],
    })
    return now
