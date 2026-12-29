#!/usr/bin/env python3
"""Shared receipt CLI and imports; the standalone YSM distribution owns the implementation."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    from skills.ysm.scripts.delivery import *
finally:
    sys.path.pop(0)

if __name__ == "__main__":
    raise SystemExit(main())
