"""Answers to the exercises of Chapter 14 (Appendix A)

Run: python3 answers/ans14.py
Runs the code of Chapter 14 (ch14.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch14.py").read_text(encoding="utf-8"))

for repair in (1.0, 0.5):
    x, r = mva([repair], 8.0, 10)[-1]
    print(f"{x * 8:.2f} running, fixed in {r:.2f} h")


for think in (5.0, 10.0):
    x, r = mva(demand, think, 100)[-1]
    print(f"{think:4} s  {x:5.2f}/s"
          f"  {r:.2f} s")
