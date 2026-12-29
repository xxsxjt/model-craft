#!/usr/bin/env python3
"""Legacy CLI and imports; the implementation lives in the YSM sub-skill."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    from skills.ysm.scripts.scaffold_animations import *
finally:
    sys.path.pop(0)

if __name__ == "__main__":
    raise SystemExit(main())
