"""Chapter 2: Random Arrivals Have a Shape

Run: python3 ch02.py
"""
import random
from collections import Counter
from statistics import fmean, pvariance

rng = random.Random(1)
minutes = 100_000
p = 0.9 / 60
counts = [sum(rng.random() < p for _ in range(60))
          for _ in range(minutes)]
print(f"{fmean(counts):.3f}  mean per minute")
print(f"{pvariance(counts):.3f}  variance")
seen = Counter(counts)
for k in range(5):
    print(f"{seen[k] / minutes:.3f}  share with {k}")


import math

a = 0.9
for k in range(5):
    q = math.exp(-a) * a**k / math.factorial(k)
    print(f"{q:.3f}  probability of {k}")


gaps = [rng.expovariate(0.9) for _ in range(100_000)]
print(f"{fmean(gaps):.3f}  mean gap (theory 1.111)")
for t in (1, 2, 4):
    share = fmean(g > t for g in gaps)
    print(f"{share:.3f}  over {t} min"
          f" (theory {math.exp(-0.9 * t):.3f})")


late = [g - 2 for g in gaps if g > 2]
print(f"{fmean(late):.3f}  mean left after 2 minutes")


import bisect


def bus_wait(gaps, rng, trials=100_000):
    """Show up at random times. Return the mean wait
    and the mean length of the gap you landed in"""
    times, t = [], 0.0
    for g in gaps:
        t += g
        times.append(t)
    wait, gap = [], []
    for _ in range(trials):
        now = rng.uniform(0, t)
        # the next bus
        i = bisect.bisect(times, now)
        wait.append(times[i] - now)
        gap.append(gaps[i])
    return fmean(wait), fmean(gap)


n = 200_000
even = [10.0] * n
free = [rng.expovariate(0.1) for _ in range(n)]
for name, gs in (("even  ", even), ("random", free)):
    w, g = bus_wait(gs, rng)
    print(f"{name}  wait {w:4.1f} min"
          f"  gap {g:4.1f} min")


def cv2(xs):
    """Squared cv: variance / mean squared"""
    return pvariance(xs) / fmean(xs) ** 2


t, all_t = 0.0, []
for _ in range(300_000):
    t += rng.expovariate(1.0)
    all_t.append(t)
lot = [x for x in all_t if rng.random() < 1 / 3]
turn = all_t[::3]
for name, xs in (("lottery, 1 in 3", lot),
                 ("every third one", turn)):
    d = [b - a for a, b in zip(xs, xs[1:])]
    print(f"{fmean(d):.2f} min  {cv2(d):.2f}  {name}")


import gzip
from statistics import variance

# counts per minute
request, visit = Counter(), Counter()
path = "data/NASA-Jul95-counts.txt.gz"
with gzip.open(path, "rt") as f:
    for line in f:
        t, r, v = map(int, line.split())
        request[t // 60] += r
        visit[t // 60] += v


def spread(c, day, hour):
    """Mean per minute in that hour, and var / mean"""
    first = ((day - 1) * 24 + hour) * 60
    xs = [c[first + i] for i in range(60)]
    return fmean(xs), variance(xs) / fmean(xs)


print("hour   request        visit")
for hour in (3, 9, 12, 15, 21):
    r = spread(request, 10, hour)
    v = spread(visit, 10, hour)
    print(f"{hour:4} {r[0]:7.1f} {r[1]:5.1f}"
          f" {v[0]:7.1f} {v[1]:5.1f}")


hours = [(d, h) for d in range(3, 28)
         for h in range(24)]
print(" 10%  50%  90%")
for c, name in ((request, "requests"),
                (visit, "visits")):
    r = sorted(spread(c, d, h)[1] for d, h in hours)
    mid = (f"{r[i]:.2f}" for i in (60, 300, 540))
    print(*mid, name)
