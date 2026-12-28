"""Answers to the exercises of Chapter 11 (Appendix A)

Run: python3 answers/ans11.py
Runs the code of Chapter 11 (ch11.py) silently and goes on from there.
"""
import contextlib
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
with contextlib.redirect_stdout(io.StringIO()):
    exec((ROOT / "ch11.py").read_text(encoding="utf-8"))

s30 = service(0.3)
xs = []
for seed in range(10):
    rng = random.Random(seed)
    g = shuffled(gaps, rng)
    xs.append(fmean(waits(g, shuffled(s30, rng))))
m, h = ci(xs)
print(f"{formula(0.3):.3f}          formula")
print(f"{replay(0.3):.3f}          as recorded")
print(f"{m:.3f} ± {h:.3f}  both shuffled")


def mix_boxes(seconds, seed):
    boxes = {}
    for t, g, s in zip(times, gaps, s50):
        k = int(t / 1000 / seconds)
        boxes.setdefault(k, []).append((g, s))
    boxes = list(boxes.values())
    random.Random(seed).shuffle(boxes)
    pairs = [p for box in boxes for p in box]
    return fmean(waits(*zip(*pairs)))


for sec in (0.1, 1, 10):
    m, h = ci([mix_boxes(sec, k) for k in range(5)])
    print(f"{sec:4} {m:6.1f} ± {h:.1f}")


times, sizes = [], []
path = "data/BC-pOct89.txt.gz"
with gzip.open(path, "rt") as f:
    for line in f:
        t, b = line.split()
        times.append(float(t) * 1000)
        sizes.append(int(b))
gaps = [b - a for a, b in zip([0] + times, times)]
for rho in (0.5, 0.3):
    svc = service(rho)
    rng = random.Random(0)
    g = shuffled(gaps, rng)
    both = fmean(waits(g, shuffled(svc, rng)))
    print(f"{rho:.0%} {formula(rho):6.3f}"
          f" {replay(rho):7.3f} {both:6.3f}")
