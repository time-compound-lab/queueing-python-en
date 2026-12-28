"""Chapter 10: Change the Order: The Average Drops, and Nobody Hurried

Run: python3 ch10.py
"""
import random
from statistics import fmean

from qsim import ci, desk

SKIP = 5000
seeds = range(10_000, 10_020)


def two_kinds(rng):
    mean = 0.5 if rng.random() < 0.9 else 5.5
    return rng.expovariate(1 / mean)


def crowd(lam, svc, seed, n=100_000):
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    s = [svc(rng) for _ in range(n)]
    lot = [rng.random() for _ in range(n)]
    return g, s, lot


def summary(w):
    """Mean, and the wait 99% of people stay under"""
    return fmean(w), sorted(w)[int(len(w) * 0.99)]


exp1 = lambda rng: rng.expovariate(1.0)
rules = {"first come": lambda s, lot: range(len(s)),
         "last come": lambda s, lot: [
             -i for i in range(len(s))],
         "lottery": lambda s, lot: lot}
print("  mean          99%")
for name, rule in rules.items():
    rows = []
    for seed in seeds:
        g, s, lot = crowd(0.9, exp1, seed)
        w, _ = desk(g, s, 1, order=rule(s, lot))
        rows.append(summary(w[SKIP:]))
    (m, h), (q, _) = (ci(xs) for xs in zip(*rows))
    print(f"{m:6.2f} ± {h:.2f} {q:7.1f}  {name}")


def two_class(share, seed):
    """Give a share priority. Mean wait by class"""
    g, s, lot = crowd(0.9, exp1, seed)
    vip = [x < share for x in lot]
    # class 1 keeps its number; class 2 goes behind
    key = [i if v else i + 10**9
           for i, v in enumerate(vip)]
    w, _ = desk(g, s, 1, order=key)
    a = fmean(x for x, v in zip(w, vip) if v)
    b = fmean(x for x, v in zip(w, vip) if not v)
    return a, b, share * a + (1 - share) * b


print("share formula  simulation")
for share in (0.1, 0.5, 0.9):
    r1, W0 = 0.9 * share, 0.9 * 2 / 2
    f1 = W0 / (1 - r1)
    rows = [two_class(share, seed) for seed in seeds]
    (a, i), (b, j), (c, k) = map(ci, zip(*rows))
    f2 = f1 / 0.1
    print(f"{share:5.0%} {f1:7.2f}"
          f"  {a:5.2f} ± {i:.2f}  class 1")
    print(f"      {f2:7.2f}"
          f"  {b:5.2f} ± {j:.2f}  class 2")
    print(f"      {9:7.2f}"
          f"  {c:5.2f} ± {k:.2f}  everyone")


fifo = lambda s, rng: range(len(s))
sjf = lambda s, rng: s


def by_kind(rule, seed, n=200_000):
    rng = random.Random(seed)
    g = [rng.expovariate(0.9) for _ in range(n)]
    s = [two_kinds(rng) for _ in range(n)]
    w, _ = desk(g, s, 1, order=rule(s, rng))
    w, s = w[SKIP:], s[SKIP:]
    long = [x for x, y in zip(w, s) if y > 5]
    return (*summary(w), fmean(long), max(w))


def table(rules):
    print(" mean         99% long   max")
    for name, rule in rules:
        rows = [by_kind(rule, seed) for seed in seeds]
        (m, h), (q, _), (z, _), (x, _) = (
            ci(xs) for xs in zip(*rows))
        print(f"{m:5.1f} ± {h:.1f} {q:4.0f} {z:4.0f}"
              f" {x:5.0f}  {name}")


table((("FIFO", fifo), ("shortest", sjf)))


import math

guess = lambda s, rng: [
    x * math.exp(rng.gauss(0, 0.7)) for x in s]
split = lambda s, rng: [
    (x > 1) * 10**9 + i for i, x in enumerate(s)]
blind = lambda s, rng: [rng.random() for _ in s]

table((("exact", sjf), ("guess", guess),
       ("two sets", split), ("lottery", blind)))
