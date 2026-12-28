"""Answers to the exercises of Chapter 13 (Appendix A)

Run: python3 answers/ans13.py
Runs the code of Chapter 13 (ch13.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch13.py").read_text(encoding="utf-8"))

for back in (0.2, 0.4, 0.5):
    W, rho = office(mean, back)
    print(f"{back:.0%} {W:6.2f} min ",
          " ".join(f"{r:4.0%}" for r in rho))


from qsim import mmc

x = flows(outside, route)[1]
two = mmc(x, 1 / 1.5, 2)["Wq"] + 1.5
fast = 1 / (1 / 0.75 - x)
for t, name in ((two, "two servers"),
                (fast, "half the time")):
    total = (L[0] + x * t + L[2]) / 0.4
    print(f"{t:.2f} {total:.2f}  {name}")


runs = [network(outside, exp_times(mean), route,
                200_000, k, [1, 2, 1], 2000)
        for k in seeds]
m, h = ci([r[1] for r in runs])
print(f"{m:.2f} ± {h:.2f}")
