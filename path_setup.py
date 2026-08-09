"""Add project src/ to sys.path for imports (used by main, scripts, and tests)."""
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parent / "src"
_src = str(_SRC)
if _src not in sys.path:
    sys.path.insert(0, _src)
