"""Pytest / test harness: ensure src/ is importable."""
import sys
from pathlib import Path

_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

import path_setup  # noqa: F401
