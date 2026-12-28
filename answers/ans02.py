"""Answers to the exercises of Chapter 2 (Appendix A)

Run: python3 answers/ans02.py
Runs the code of Chapter 2 (ch02.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch02.py").read_text(encoding="utf-8"))

p = [math.exp(-9) * 9**k / math.factorial(k)
     for k in range(15)]
print(f"{p[0]:.6f}  {1 - sum(p):.3f}")


w, g = bus_wait([5.0, 15.0] * 1000, random.Random(2))
print(f"{w:.2f} min")


m, r = spread(visit, 13, 9)
print(f"{m:.1f}  {r:.1f}")
first = (12 * 24 + 9) * 60
print(*(sum(visit[first + i + k] for k in range(10))
        for i in range(0, 60, 10)))
