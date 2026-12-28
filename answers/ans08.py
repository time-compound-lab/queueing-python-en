"""Answers to the exercises of Chapter 8 (Appendix A)

Run: python3 answers/ans08.py
Runs the code of Chapter 8 (ch08.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch08.py").read_text(encoding="utf-8"))

c = 1
while erlang_b(c, 30) > 0.05:
    c += 1
print(f"{c} spaces;"
      f" with 30, {erlang_b(30, 30):.1%}"
      f" turned away")


for c in range(10, 16):
    left = erlang_a(11.0, 1.0, c, 1.0)["left"]
    print(f"{c} agents  {left:.1%}")


for room in (math.inf, 13):
    full, left = [], []
    for seed in seeds:
        rng = random.Random(seed)
        g, s, p = ([rng.expovariate(x)
                    for _ in range(100_000)]
                   for x in (11.0, 1.0, 1.0))
        fate = desk(g, s, 10, room, p)[1][5000:]
        full.append(fmean(f == "full" for f in fate))
        left.append(fmean(f == "left" for f in fate))
    a, b = fmean(full), fmean(left)
    print(f"{a:.1%} + {b:.1%} = {a + b:.1%}")
