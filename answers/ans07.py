"""Answers to the exercises of Chapter 7 (Appendix A)

Run: python3 answers/ans07.py
Runs the code of Chapter 7 (ch07.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch07.py").read_text(encoding="utf-8"))

f = mmc(50 / 60, 0.5, 2)
print(f"{f['C']:.3f}  {f['Wq']:.2f} min")


print(f"{mmc(3.0, 1.0, 4)['Wq']:.2f}")
print(f"{mmc(3.0, 1 / 1.1, 4)['Wq']:.2f}")


def race(seed, rho=0.6, n=100_000):
    rng = random.Random(seed)
    g = [rng.expovariate(2 * rho) for _ in range(n)]
    s = [two_kinds(rng) for _ in range(n)]
    fast = [x / 2 for x in s]
    a = [w + x for w, x in zip(waits(g, fast), fast)]
    b = [w + x for w, x in zip(waits_c(g, s, 2), s)]
    return fmean(a[SKIP:]), fmean(b[SKIP:])


for xs, name in zip(zip(*(race(k) for k in seeds)),
                    ("one fast", "two slow")):
    m, h = ci(xs)
    print(f"{m:.2f} ± {h:.2f}  {name}")
