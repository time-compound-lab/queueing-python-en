"""Chapter 9: M/G/1: It's the Variation, Not the Average

Run: python3 ch09.py
"""
# add to qsim.py
def mg1(lam, mean, cs2):
    """Mean wait in an M/G/1"""
    rho = lam * mean
    if rho >= 1:
        raise ValueError("rho >= 1: endless line")
    return rho / (1 - rho) * (1 + cs2) / 2 * mean


import math
import random
from statistics import fmean, median

from qsim import ci, mg1, waits

SKIP = 5000
seeds = range(9000, 9020)


def two_kinds(rng):
    mean = 0.5 if rng.random() < 0.9 else 5.5
    return rng.expovariate(1 / mean)


def lognormal(rng):
    """Lognormal with mean 1 and cv2 of 2"""
    v = math.log(1 + 2.0)
    return rng.lognormvariate(-v / 2, math.sqrt(v))


def run(lam, svc, seed, n=200_000):
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    s = [svc(rng) for _ in range(n)]
    return fmean(waits(g, s)[SKIP:])


one = lambda rng: 1.0
flat = lambda rng: rng.uniform(0, 2)
exp1 = lambda rng: rng.expovariate(1.0)
kinds = ((one, 0, "exactly 1"),
         (flat, 1 / 3, "uniform 0-2"),
         (exp1, 1, "exponential"),
         (lognormal, 2, "lognormal"),
         (two_kinds, 5.5, "10% long"))
print(" calc  simulation   cs2")
for svc, cs2, name in kinds:
    m, h = ci([run(0.8, svc, k) for k in seeds])
    f = mg1(0.8, 1, cs2)
    print(f"{f:5.2f} {m:5.2f} ± {h:.2f}"
          f"  {cs2:.2f}  {name}")


def mixed(parts, lam):
    """Wait for a mix of exponentials (share, mean)"""
    mean = sum(p * m for p, m in parts)
    square = sum(p * 2 * m * m for p, m in parts)
    return lam * square / (2 * (1 - lam * mean))


for name, parts in (
        ("now", ((0.9, 0.5), (0.1, 5.5))),
        ("A: all faster", ((0.9, 0.45), (0.1, 4.95))),
        ("B: long ones", ((0.9, 0.5), (0.1, 4.5)))):
    print(f"{mixed(parts, 0.9):5.1f} min  {name}")


def pareto(alpha):
    """Pareto distribution with mean 1"""
    low = (alpha - 1) / alpha
    return lambda rng: low * rng.paretovariate(alpha)


alpha = 2.2
low = (alpha - 1) / alpha
square = low ** 2 * alpha / (alpha - 2)
f = mg1(0.8, 1, square - 1)
xs = [run(0.8, pareto(alpha), k)
      for k in range(9000, 9100)]
m, h = ci(xs)
print(f"{f:5.2f}         formula")
print(f"{m:5.2f} ± {h:.2f}  mean of 100 runs")
print(f"{median(xs):5.2f}         middle run of 100")
print(f"{min(xs):5.2f}         shortest run")
print(f"{max(xs):5.2f}         longest run")
print(f"{sum(x < f for x in xs)} runs below formula")


# add to qsim.py
def kingman(rho, ca2, cs2, mean=1.0):
    """Approximate mean wait in a G/G/1"""
    if rho >= 1:
        raise ValueError("rho >= 1: endless line")
    return rho / (1 - rho) * (ca2 + cs2) / 2 * mean


from qsim import kingman

# half the time, arrive with the last one (cv2 is 3)
burst = lambda rng: (0.0 if rng.random() < 0.5
                     else rng.expovariate(0.5))


def gg1(rho, gap, svc, seed, n=200_000):
    rng = random.Random(seed)
    g = [gap(rng) / rho for _ in range(n)]
    s = [svc(rng) for _ in range(n)]
    return fmean(waits(g, s)[SKIP:])


print(" rho  approx  simulation")
for gap, ca2, svc, cs2, name in (
        (one, 0, exp1, 1, "evenly spaced arrivals"),
        (burst, 3, exp1, 1, "arrivals in clumps"),
        (burst, 3, one, 0, "clumps, even service")):
    print(name)
    for rho in (0.5, 0.8, 0.95):
        xs = [gg1(rho, gap, svc, k) for k in seeds]
        m, h = ci(xs)
        f = kingman(rho, ca2, cs2)
        print(f"{rho:4.0%} {f:6.2f}"
              f"  {m:6.2f} ± {h:.2f}")


rng = random.Random(9000)
total = []
# 20,000 boxes
for _ in range(20_000):
    t, work = rng.expovariate(1.0), 0.0
    # 50 customers per box on average
    while t < 50:
        work += two_kinds(rng)
        t += rng.expovariate(1.0)
    total.append(work)
m = fmean(total)
v = fmean((x - m) ** 2 for x in total)
print(f"{v:.0f}  variance of work in a box")
print(f"{50 * 6.5:.0f}  theory (50 customers x 6.5)")
