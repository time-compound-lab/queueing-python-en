"""Answers to the exercises of Chapter 6 (Appendix A)

Run: python3 answers/ans06.py
Runs the code of Chapter 6 (ch06.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch06.py").read_text(encoding="utf-8"))

def over5(seed, lam=2 / 3, n=100_000):
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    return fmean(w > 5 for w in waits(g, s)[SKIP:])


m, h = ci([over5(k) for k in seeds])
print(f"{2 / 3 * math.exp(-5 / 3):.4f}")
print(f"{m:.4f} ± {h:.4f}")
