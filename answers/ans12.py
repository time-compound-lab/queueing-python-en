"""Answers to the exercises of Chapter 12 (Appendix A)

Run: python3 answers/ans12.py
Runs the code of Chapter 12 (ch12.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch12.py").read_text(encoding="utf-8"))

def with_break(seed, rho=0.98):
    rng = random.Random(seed)
    came, t = [], rng.expovariate(rho)
    while t < 480:
        if not 240 <= t < 270:
            came.append(t)
        t += rng.expovariate(rho)
    gaps = [b - a for a, b in zip([0.0] + came, came)]
    return waits(gaps, [rng.expovariate(1.0)
                        for _ in gaps])


a = per_customer([one_day(0.98, 8, k) for k in seeds])
b = per_customer([with_break(k) for k in seeds])
print(f"{a:.1f} min  {b:.1f} min")
