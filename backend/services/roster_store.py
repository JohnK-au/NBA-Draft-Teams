"""
Current-season rosters, stored in backend/data/rosters.json:
{
  "Alice": [1610612747, 1610612738],
  "Bob":   [1610612744, 1610612760]
}
"""

from backend.config import DATA_DIR
from backend.services import json_file

ROSTERS_PATH = DATA_DIR / "rosters.json"


def load() -> dict[str, list[int]]:
    return json_file.read(ROSTERS_PATH, default={})


def save(rosters: dict[str, list[int]]) -> None:
    json_file.write(ROSTERS_PATH, rosters)
