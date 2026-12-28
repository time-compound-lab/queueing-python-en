"""Chapter 5: The 95% Confidence Interval That Hits 7% of the Time

Run: python3 ch05.py
"""
import math
import random
from statistics import fmean, stdev


def textbook(xs):
    half = 1.96 * stdev(xs) / math.sqrt(len(xs))
    return fmean(xs), half


hit = 0
for seed in range(1000):
    rng = random.Random(seed)
    xs = [rng.expovariate(1 / 9) for _ in range(1000)]
    m, h = textbook(xs)
    hit += abs(m - 9) <= h
print(f"{hit / 1000:.0%}")


from qsim import waits


def shop(rho, n, seed):
    """Send n customers through an M/M/1. The waits"""
    rng = random.Random(seed)
    g = [rng.expovariate(rho) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    return waits(g, s)


for seed in range(4):
    m, h = textbook(shop(0.9, 10_000, seed))
    print(f"{m:5.2f} ± {h:.2f}")


def hit_rate(rho, n, trials=1000):
    truth = rho / (1 - rho)
    hit = 0
    for seed in range(trials):
        m, h = textbook(shop(rho, n, seed))
        hit += abs(m - truth) <= h
    return hit / trials


print(" rho      n  hit")
for rho, n in ((0.5, 1000), (0.5, 10_000),
               (0.8, 10_000), (0.9, 1000),
               (0.9, 10_000)):
    print(f"{rho:4.0%} {n:6} {hit_rate(rho, n):4.0%}")


def corr(xs, k):
    m = fmean(xs)
    top = fmean((a - m) * (b - m)
                for a, b in zip(xs, xs[k:]))
    return top / fmean((a - m) ** 2 for a in xs)


long = shop(0.9, 1_000_000, 1)
for k in (1, 10, 100, 300, 1000):
    print(f"{k:5} back  {corr(long, k):5.2f}")


means = [fmean(shop(0.9, 10_000, k))
         for k in range(1000)]
real = stdev(means)
naive = textbook(long[:10_000])[1] / 1.96
print(f"{real:.2f}  real spread of the mean")
print(f"{naive:.2f}  spread the textbook claims")
size = 10_000 * (naive / real) ** 2
print(f"{size:4.0f}  customers' worth of data")


# add to qsim.py
def ci(xs):
    """Mean, and the half-width of its 95% interval"""
    n = len(xs) - 1
    z = NormalDist().inv_cdf(0.975)
    t = z + (z**3 + z) / (4*n) \
        + (5*z**5 + 16*z**3 + 3*z) / (96*n*n)
    return fmean(xs), t * stdev(xs) / math.sqrt(n + 1)


from qsim import ci


def rate_of_runs(rho, n, runs, trials=1000):
    truth, hit = rho / (1 - rho), 0
    for k in range(trials):
        seeds = range(k * runs, (k + 1) * runs)
        one = [fmean(shop(rho, n, s)) for s in seeds]
        m, h = ci(one)
        hit += abs(m - truth) <= h
    return hit / trials


for rho in (0.8, 0.9):
    r = rate_of_runs(rho, 2000, 10)
    print(f"rho {rho:.0%}  hit {r:.0%}")


runs = [shop(0.9, 1000, seed) for seed in range(4000)]
print("    k   mean wait")
for k in (1, 10, 30, 100, 300, 600, 1000):
    m, h = ci([r[k - 1] for r in runs])
    print(f"{k:5} {m:7.2f} ± {h:.2f}")


def batches(xs, skip, count):
    """Drop skip values, then average count batches"""
    size = (len(xs) - skip) // count
    cut = range(skip, skip + size * count, size)
    return [fmean(xs[i:i + size]) for i in cut]


m, h = ci(batches(long, 10_000, 20))
print(f"{m:.2f} ± {h:.2f}  20 batches")
m, h = ci(batches(long, 10_000, 9900))
print(f"{m:.2f} ± {h:.2f}  9900 batches")


tries = [(abs(fmean(shop(0.9, 2000, k)) - 9), k)
         for k in range(20)]
best = min(tries)[1]
m = fmean(shop(0.9, 2000, best))
print(f"{m:.2f}         the closest seed")
m, h = ci([fmean(shop(0.9, 2000, k))
           for k in range(20)])
print(f"{m:.2f} ± {h:.2f}  all 20 seeds")


print("runs  mean")
for runs in (5, 20, 80, 320):
    m, h = ci([fmean(shop(0.9, 22_000, k)[2000:])
               for k in range(runs)])
    print(f"{runs:4} {m:5.2f} ± {h:.2f}")
