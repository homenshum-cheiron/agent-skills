#!/usr/bin/env python3
"""Put the board on every station screen (synthetic: it only writes published.txt)."""
from pathlib import Path

root = Path(__file__).resolve().parents[1]
(root / "published.txt").write_text((root / "site" / "board.py").read_text())
print("Published to every station screen.")
