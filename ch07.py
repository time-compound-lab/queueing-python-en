"""Chapter 7: M/M/c: One Line Cuts the Wait to a Thirteenth

Run: python3 ch07.py
"""
# add to qsim.py
def erlang_b(c, a):
    """Share of time all c are busy, with no line"""
    b = 1.0
    for k in range(1, c + 1):
        b = a * b / (k + a * b)
    return b


def erlang_c(c, a):
    """Probability of waiting: c servers, one line"""
    b = erlang_b(c, a)
    return b / (1 - a / c * (1 - b))


def mmc(lam, mu, c):
    """M/M/c: utilization, P(wait), mean wait"""
    a = lam / mu
    if a >= c:
        raise ValueError("a >= c: endless line")
    p = erlang_c(c, a)
    return {"rho": a / c, "C": p,
            "Wq": p / (c * mu - lam)}


import math
import random
from statistics import fmean

from qsim import ci, mmc, waits, waits_c

SKIP = 5000
seeds = range(7000, 7020)


def crowd(lam, n, seed):
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    return g, s


print(" c    Wq  simulation   P(wait>0)")
for c in (1, 2, 5, 10, 30):
    f = mmc(0.9 * c, 1.0, c)
    mean, late = [], []
    for seed in seeds:
        g, s = crowd(0.9 * c, 100_000, seed)
        w = waits_c(g, s, c)[SKIP:]
        mean.append(fmean(w))
        late.append(fmean(x > 0 for x in w))
    m, h = ci(mean)
    p = fmean(late)
    print(f"{c:2} {f['Wq']:5.2f} {m:5.2f} ± {h:.2f}"
          f"  {f['C']:.3f} {p:.3f}")


from collections import deque


def shortest(gaps, service, c):
    """Join the line with the fewest people. Waits"""
    # departure times
    lines = [deque() for _ in range(c)]
    t, out = 0.0, []
    for g, s in zip(gaps, service):
        t += g
        for q in lines:
            # already gone
            while q and q[0] <= t:
                q.popleft()
        q = min(lines, key=len)
        start = max(t, q[-1]) if q else t
        q.append(start + s)
        out.append(start - t)
    return out


by_lot, by_short, by_one = [], [], []
for seed in seeds:
    # one checkout
    g, s = crowd(0.9, 100_000, seed)
    by_lot.append(fmean(waits(g, s)[SKIP:]))
    # ten checkouts
    g, s = crowd(9.0, 100_000, seed)
    by_short.append(fmean(shortest(g, s, 10)[SKIP:]))
    by_one.append(fmean(waits_c(g, s, 10)[SKIP:]))
for xs, name in ((by_lot, "at random"),
                 (by_short, "shortest line"),
                 (by_one, "one line")):
    m, h = ci(xs)
    print(f"{m:5.2f} ± {h:.2f}  {name}")


from qsim import mm1

print(" rho  Wq(1) Wq(2)   W(1)  W(2)")
for rho in (0.3, 0.6, 0.9):
    fast = mm1(2 * rho, 2.0)
    two = mmc(2 * rho, 1.0, 2)["Wq"]
    print(f"{rho:4.0%} {fast['Wq']:6.2f} {two:5.2f}"
          f" {fast['W']:6.2f} {two + 1:5.2f}")


from qsim import erlang_c


def staff(a, goal=0.8, t=20 / 180):
    """Servers needed so that a share goal of callers
    wait at most t, with a erlangs of work
    (the unit of time is one mean call)"""
    c = math.floor(a) + 1
    while True:
        late = erlang_c(c, a) * math.exp(-(c - a) * t)
        if 1 - late >= goal:
            return c
        c += 1


print("calls/h     a    c   rho")
for calls in (20, 100, 400, 2000, 10_000):
    a = calls * 3 / 60
    c = staff(a)
    print(f"{calls:7} {a:5.0f} {c:4} {a / c:5.0%}")


print("     a    c spare  /sqrt(a)")
for a in (20, 100, 400, 2000, 10_000):
    c = staff(a, t=0)
    print(f"{a:6} {c:5} {c - a:5}"
          f" {(c - a) / math.sqrt(a):6.2f}")


def two_kinds(rng):
    mean = 0.5 if rng.random() < 0.9 else 5.5
    return rng.expovariate(1 / mean)


base = mmc(9.0, 1.0, 10)["Wq"]
print(f"{base:.2f}  formula")
print("simulation   adjusted")
for name, svc, cs2 in (
        ("exactly 1 min", lambda rng: 1.0, 0.0),
        ("10% take longer", two_kinds, 5.5)):
    xs = []
    for seed in seeds:
        rng = random.Random(seed)
        g = [rng.expovariate(9.0)
             for _ in range(100_000)]
        s = [svc(rng) for _ in g]
        xs.append(fmean(waits_c(g, s, 10)[SKIP:]))
    m, h = ci(xs)
    print(f"{m:.2f} ± {h:.2f}  "
          f"{base * (1 + cs2) / 2:.2f}  {name}")
