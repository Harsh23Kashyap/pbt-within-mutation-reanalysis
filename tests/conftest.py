import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
for p in (PKG / "src", PKG / "scripts"):
    sys.path.insert(0, str(p))
