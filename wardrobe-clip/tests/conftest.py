"""
Pytest configuration: prepend stubs directory so optional deps can be shadowed.
"""
from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
_STUBS = Path(__file__).resolve().parent / "stubs"
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if _STUBS.is_dir():
    sys.path.insert(0, str(_STUBS))
