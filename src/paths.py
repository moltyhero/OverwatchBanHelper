"""Project directory paths (stable regardless of current working directory)."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config.json"
HERO_PORTRAITS_DIR = PROJECT_ROOT / "hero_portraits"
SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
DATA_DIR = PROJECT_ROOT / "data"
