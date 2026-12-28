"""Chapter 6: M/M/1: What Goes Up Must Come Down

Run: python3 ch06.py
"""
# add to qsim.py
def mm1(lam, mu):
    """M/M/1: utilization, L, time in system, wait"""
    rho = lam / mu
    if rho >= 1:
        raise ValueError("rho >= 1: endless line")
    W = 1 / (mu - lam)
    return {"rho": rho, "L": lam * W,
            "W": W, "Wq": rho * W}


import bisect
import math
import random
from statistics import fmean

from qsim import ci, mm1, waits

SKIP = 5000


def one_run(lam, mu, seed, n=200_000):
    rng = random.Random(seed)
    gaps = [rng.expovariate(lam) for _ in range(n)]
    service = [rng.expovariate(mu) for _ in range(n)]
    w = waits(gaps, service)
    came, leave, t = [], [], 0.0
    for g, x, s in zip(gaps, w, service):
        t += g
        came.append(t)
        leave.append(t + x + s)
    # they leave in order, so bisect counts the gone
    seen = [i - bisect.bisect(leave, came[i])
            for i in range(SKIP, n)]
    w, service = w[SKIP:], service[SKIP:]
    limit = math.log(100) / (mu - lam)
    return (fmean(w),
            fmean(x == 0 for x in w),
            fmean(k >= 10 for k in seen),
            fmean(x + s > limit
                  for x, s in zip(w, service)))


f = mm1(0.9, 1.0)
theory = (f["Wq"], 1 - f["rho"], f["rho"] ** 10, 0.01)
names = ("mean wait", "no wait",
         "10 or more", "over 46 min")
seeds = range(6000, 6020)
runs = [one_run(0.9, 1.0, seed) for seed in seeds]
print("formula  simulation")
for name, t, xs in zip(names, theory, zip(*runs)):
    m, h = ci(xs)
    print(f"{t:7.4f} {m:7.4f} ± {h:.4f}  {name}")


print(" rho formula  simulation")
for rho in (0.3, 0.5, 0.7, 0.8, 0.95):
    xs = [one_run(rho, 1.0, k)[0] for k in seeds]
    m, h = ci(xs)
    print(f"{rho:4.0%} {mm1(rho, 1)['Wq']:7.3f}"
          f" {m:7.3f} ± {h:.3f}")


def two_kinds(rng):
    """90% are short, 10% are long. The mean is 1"""
    mean = 0.5 if rng.random() < 0.9 else 5.5
    return rng.expovariate(1 / mean)


def broken(gap, serve_time, seed, n=200_000):
    rng = random.Random(seed)
    g = [gap(rng) / 0.9 for _ in range(n)]
    s = [serve_time(rng) for _ in range(n)]
    return fmean(waits(g, s)[SKIP:])


exp = lambda rng: rng.expovariate(1.0)
one = lambda rng: 1.0
# half the time, arrive with the last one (mean 1)
pair = lambda rng: (0.0 if rng.random() < 0.5
                    else rng.expovariate(0.5))
cases = ((exp, exp, "just as M/M/1 says"),
         (one, exp, "evenly spaced arrivals"),
         (pair, exp, "arrivals in clumps"),
         (exp, one, "service exactly 1 min"),
         (exp, two_kinds, "10% take much longer"))
print("formula 9.0")
for gap, svc, name in cases:
    xs = [broken(gap, svc, k) for k in seeds]
    m, h = ci(xs)
    print(f"{m:5.1f} ± {h:.1f}  {name}")
