"""Answers to the exercises of Chapter 9 (Appendix A)

Run: python3 answers/ans09.py
Runs the code of Chapter 9 (ch09.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch09.py").read_text(encoding="utf-8"))

for n in (10_000, 100_000, 1_000_000):
    xs = [run(0.5, pareto(1.5), k, n)
          for k in range(9000, 9010)]
    print(f"{n:8} {median(xs):6.1f} {max(xs):7.1f}")
