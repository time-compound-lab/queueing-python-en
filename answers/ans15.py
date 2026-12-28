"""Answers to the exercises of Chapter 15 (Appendix A)

Run: python3 answers/ans15.py
Runs the code of Chapter 15 (ch15.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch15.py").read_text(encoding="utf-8"))

for c in (4, 5, 6):
    rng = random.Random(15_010)
    late = [flow(*split(make_day(model, rng)), c) > 2
            for _ in range(1000)]
    print(f"{c} {fmean(late):.1%}")


rng = random.Random(15_011)
xs = []
for _ in range(20):
    ten = [make_record.one_day(rng)
           for _ in range(10)]
    xs.append(fmean(flow(*split(d), 4) for d in ten))
xs.sort()
for k in range(0, 20, 5):
    print(*(f"{x:.1f}" for x in xs[k:k + 5]))
