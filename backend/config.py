"""App-wide settings. Bump CURRENT_SEASON at the start of each season."""

from pathlib import Path

CURRENT_SEASON = "2026-27"

DATA_DIR = Path(__file__).parent / "data"
