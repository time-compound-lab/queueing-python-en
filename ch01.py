"""Chapter 1: Ten Percent to Spare and a Nine-Minute Wait

Run: python3 ch01.py
"""
# add to qsim.py
def waits(gaps, service):
    """One server, first come first served: waits"""
    w, out = 0.0, []
    for g, s in zip(gaps, service):
        # g worth of work got done before this arrival
        w = max(0.0, w - g)
        out.append(w)
        # this customer adds their own work
        w += s
    return out


print(waits([0, 1, 1, 1, 4], [2, 1, 2, 1, 1]))


from statistics import fmean

n = 1000
print(max(waits([60 / 54] * n, [1.0] * n)))


import random

rng = random.Random(1)
g = [rng.expovariate(0.9) for _ in range(8)]
s = [rng.expovariate(1.0) for _ in range(8)]
print("gap  ", *(f"{x:.1f}" for x in g))
print("serve", *(f"{x:.1f}" for x in s))


def shop(rho, n, seed):
    """Mean wait of n customers at utilization rho"""
    rng = random.Random(seed)
    g = [rng.expovariate(rho) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    return fmean(waits(g, s))


print(f"{shop(0.9, 1_000_000, 1):.2f} minutes")


print(*(f"{shop(0.9, 1_000_000, k):.2f}"
        for k in range(2, 8)))


print(" rho   wait")
for rho in (0.5, 0.6, 0.7, 0.8, 0.9, 0.95):
    w = shop(rho, 1_000_000, 1)
    print(f"{rho:4.0%} {w:6.2f}")
