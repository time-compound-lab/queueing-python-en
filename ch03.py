"""Chapter 3: Little's Law: The Wait Nobody Measured

Run: python3 ch03.py
"""
from statistics import fmean


def count_mean(enter, leave):
    """Time average of the number inside (L)"""
    marks = sorted([(t, 1) for t in enter]
                   + [(t, -1) for t in leave])
    area, inside, last = 0.0, 0, 0.0
    for t, step in marks:
        area += inside * (t - last)
        inside, last = inside + step, t
    return area / last


enter, leave = [0, 1, 2, 5], [4, 3, 7, 6]
L = count_mean(enter, leave)
lam = len(enter) / max(leave)
W = fmean(b - a for a, b in zip(enter, leave))
print(f"L = {L:.4f}  lambda * W = {lam * W:.4f}")


import random

from qsim import waits

rng = random.Random(1)
n = 100_000
gaps = [rng.expovariate(0.9) for _ in range(n)]
service = [rng.expovariate(1.0) for _ in range(n)]
wait = waits(gaps, service)

came, t = [], 0.0
for g in gaps:
    t += g
    came.append(t)
start = [a + w for a, w in zip(came, wait)]
leave = [b + s for b, s in zip(start, service)]
T = max(leave)
Lq = count_mean(came, start) * max(start) / T
print(f"{Lq:.4f}  number in line, over time")
print(f"{n / T * fmean(wait):.4f}  lambda * Wq")


def busy_hour(seed):
    """60 minutes of arrivals. Stays and departures"""
    rng = random.Random(seed)
    t, gaps = 0.0, []
    while True:
        # the server can handle 1.0
        g = rng.expovariate(1.5)
        t += g
        if t > 60:
            break
        gaps.append(g)
    service = [rng.expovariate(1.0) for _ in gaps]
    stay = [w + s for w, s in
            zip(waits(gaps, service), service)]
    leave, t = [], 0.0
    for g, x in zip(gaps, stay):
        t += g
        leave.append(t + x)
    return stay, leave


all_stay, done = [], []
# 200 days
for seed in range(200):
    stay, leave = busy_hour(seed)
    all_stay += stay
    done += [x for x, b in zip(stay, leave)
             if b <= 60]
print(f"{len(all_stay) / 200:4.1f} arrive per day")
print(f"{len(done) / 200:4.1f} are out by minute 60")
print(f"{fmean(done):4.1f} min  average of those out")
print(f"{fmean(all_stay):4.1f} min  average of all")


def seen_and_true(gaps, service):
    """Share who find it busy, share of time busy"""
    w = waits(gaps, service)
    seen = fmean(x > 0 for x in w)
    return seen, sum(service) / (sum(gaps) + w[-1])


rng = random.Random(5)
n = 1_000_000
s = [rng.expovariate(1.0) for _ in range(n)]
free = [rng.expovariate(0.9) for _ in range(n)]
print("%.3f %.3f  like clockwork" % seen_and_true(
    [1 / 0.9] * n, [1.0] * n))
pair = seen_and_true(free, s)
print("%.3f %.3f  Poisson arrivals" % pair)
