"""Answers to the exercises of Chapter 1 (Appendix A)

Run: python3 answers/ans01.py
Runs the code of Chapter 1 (ch01.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch01.py").read_text(encoding="utf-8"))

print(waits([0, 1, 1, 1, 1], [2, 1, 2, 1, 1]))


rng = random.Random(1)
n = 1_000_000
g = [rng.expovariate(0.9) for _ in range(n)]
print(f"{fmean(waits(g, [1.0] * n)):.2f} min")
