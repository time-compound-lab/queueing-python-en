"""Chapter 12: Eight Hours Isn't Long Enough for the Formula

Run: python3 ch12.py
"""
import math
import random
from statistics import fmean

from qsim import ci, waits

seeds = range(12_000, 13_000)


def one_day(rho, hours, seed):
    """Waits of all who come before closing time"""
    rng = random.Random(seed)
    gaps, t = [], rng.expovariate(rho)
    last = 0.0
    while t < hours * 60:
        gaps.append(t - last)
        last, t = t, t + rng.expovariate(rho)
    service = [rng.expovariate(1.0) for _ in gaps]
    return waits(gaps, service)


def per_customer(days):
    """Average over every customer on every day"""
    return sum(map(sum, days)) / sum(map(len, days))


print(" rho  formula    2h    8h   24h")
for rho in (0.5, 0.8, 0.9, 0.95, 0.98):
    row = [per_customer([one_day(rho, h, k)
                         for k in seeds])
           for h in (2, 8, 24)]
    print(f"{rho:4.0%} {rho / (1 - rho):7.1f}  "
          + " ".join(f"{x:5.1f}" for x in row))


def spread(rho):
    xs = sorted(fmean(one_day(rho, 8, k))
                for k in seeds)
    return xs[100], xs[500], xs[900]


for rho in (0.8, 0.9, 0.98):
    a, b, c = spread(rho)
    print(f"{rho:.0%} {a:5.1f} {b:5.1f} {c:5.1f}")


print("hours  approx  simulation")
for hours in (2, 8, 24):
    xs = [fmean(one_day(1, hours, k)) for k in seeds]
    m, h = ci(xs)
    a = 4 / 3 * math.sqrt(hours * 60 / math.pi)
    print(f"{hours:5} {a:7.1f}  {m:6.1f} ± {h:.1f}")


import gzip

shape = [0] * 24
path = "data/NASA-Jul95-counts.txt.gz"
with gzip.open(path, "rt") as f:
    for line in f:
        t, _, visit = map(int, line.split())
        # day 0 is July 1, a Saturday
        day = t // 86400
        # weekdays only
        if day < 27 and day % 7 > 1:
            shape[t // 3600 % 24] += visit
mean = fmean(shape)
shape = [x / mean for x in shape]
print("a.m.", *(f"{x:.2f}" for x in shape[:12:2]))
print("p.m.", *(f"{x:.2f}" for x in shape[12::2]))


def by_hour(load, days, seed):
    """Open 24 hours. load is mean utilization.
    Total wait and number of customers by hour"""
    rng = random.Random(seed)
    top = load * max(shape)
    came, t = [], 0.0
    while t < days * 1440:
        t += rng.expovariate(top)
        now = load * shape[int(t // 60 % 24)]
        # a lottery decides who stays
        if rng.random() < now / top:
            came.append(t)
    gaps = [b - a for a, b in zip([0.0] + came, came)]
    s = [rng.expovariate(1.0) for _ in came]
    total, count = [0.0] * 24, [0] * 24
    for t, w in zip(came, waits(gaps, s)):
        total[int(t // 60 % 24)] += w
        count[int(t // 60 % 24)] += 1
    return total, count


def average_day(load):
    runs = [by_hour(load, 50, k) for k in seeds[:20]]
    totals, counts = zip(*runs)
    return ([sum(x) for x in zip(*totals)],
            [sum(x) for x in zip(*counts)])


print("day  peak   flat hourly     sim")
for load in (0.3, 0.5, 0.6, 0.7):
    total, count = average_day(load)
    flat = load / (1 - load)
    rs = [load * x for x in shape]
    if max(rs) < 1:
        each = sum(r * r / (1 - r) for r in rs)
        each = f"{each / sum(rs):6.2f}"
    else:
        each = "     -"
    sim = sum(total) / sum(count)
    print(f"{load:.0%} {max(rs):5.0%} {flat:6.2f}"
          f" {each} {sim:7.2f}")


load = 0.7
total, count = average_day(load)
# left is the backlog of work, in minutes
left = 0.0
show = {6, 8, 10, 12, 14, 16, 17, 18, 19, 20, 22}
print("hour   rho  fluid   simulation")
for h in range(48):
    r = load * shape[h % 24]
    before = left
    left = max(0.0, left + (r - 1) * 60)
    if 24 <= h and h % 24 in show:
        k = h % 24
        water = (before + left) / 2
        print(f"{k:4} {r:5.0%} {water:6.1f}"
              f" {total[k] / count[k]:8.1f}")
