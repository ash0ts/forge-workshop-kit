"""Generate the 15-slide Pending, Inc. 55-minute mini workshop deck."""
import runpy
from pathlib import Path

DECK_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = DECK_ROOT.parents[1]

runpy.run_path(str(REPO_ROOT / "scripts/mini_deck_storyboard.py"))["build_mini_storyboard"](DECK_ROOT)
