"""Chapter 13: Queueing Networks: A Tangle That Comes Apart

Run: python3 ch13.py
"""
import heapq
import math
import random
from statistics import fmean

from qsim import ci, waits

seeds = range(13_000, 13_020)


def leaving(lam, svc, seed, n=200_000):
    """Gaps between departures from one server"""
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    s = [svc(rng) for _ in range(n)]
    out, t = [], 0.0
    for a, w, x in zip(g, waits(g, s), s):
        t += a
        out.append(t + w + x)
    out = out[5000:]
    return [b - a for a, b in zip(out, out[1:])]


def look(xs):
    """Mean, cv2, and correlation between neighbors"""
    m = fmean(xs)
    v = fmean((x - m) ** 2 for x in xs)
    c = fmean((a - m) * (b - m)
              for a, b in zip(xs, xs[1:]))
    return m, v / m**2, c / v


exp1 = lambda rng: rng.expovariate(1.0)
for svc, name in ((exp1, "exponential service"),
                  (lambda rng: 1.0, "even service")):
    rows = [look(leaving(0.8, svc, k)) for k in seeds]
    (m, _), (c, h), (r, i) = map(ci, zip(*rows))
    print(name)
    print(f"  {m:.2f}  {c:.3f} ± {h:.3f}"
          f"  {r:.3f} ± {i:.3f}")


def flows(outside, route):
    """Arrivals per minute at each station"""
    lam = list(outside)
    for _ in range(10_000):
        come = [sum(x * p for x, p in zip(lam, col))
                for col in zip(*route)]
        lam = [g + x for g, x in zip(outside, come)]
    return lam


outside = [0.4, 0.0, 0.0]
# from the top: leaving Intake, Review, Cashier
route = [[0.0, 0.9, 0.0],
         [0.2, 0.0, 0.7],
         [0.0, 0.0, 0.0]]
mean = [1.0, 1.5, 1.0]

lam = flows(outside, route)
rho = [x * m for x, m in zip(lam, mean)]
L = [r / (1 - r) for r in rho]
print("  lam  rho     L")
for x, r, n in zip(lam, rho, L):
    print(f"{x:.3f} {r:4.0%} {n:5.2f}")
print(f"{sum(L) / sum(outside):.2f} min  whole visit")


# add to qsim.py
def pick(rng, row):
    """Draw a destination from row, or None"""
    u = rng.random()
    for j, p in enumerate(row):
        if u < p:
            return j
        u -= p
    return None


# add to qsim.py
def network(outside, serve_time, route, until, seed,
            servers=None, skip=0.0):
    """Network. Mean number at each, mean stay"""
    rng = random.Random(seed)
    k = len(outside)
    c = servers or [1] * k
    lines = [deque() for _ in range(k)]
    busy, area = [0] * k, [0.0] * k
    plan, last, stay = [], skip, []
    for i, g in enumerate(outside):
        if g:
            t = rng.expovariate(g)
            heapq.heappush(plan, (t, 0, i, t))
    while plan[0][0] < until:
        now, done, i, born = heapq.heappop(plan)
        if now > skip:
            for j in range(k):
                here = busy[j] + len(lines[j])
                area[j] += here * (now - last)
            last = now
        to = i
        if done:
            busy[i] -= 1
            to = pick(rng, route[i])
            if to is None and born > skip:
                stay.append(now - born)
        else:
            t = now + rng.expovariate(outside[i])
            heapq.heappush(plan, (t, 0, i, t))
        if to is not None:
            lines[to].append(born if done else now)
        for j in {i, to} - {None}:
            while lines[j] and busy[j] < c[j]:
                b = lines[j].popleft()
                busy[j] += 1
                end = now + serve_time[j](rng)
                heapq.heappush(plan, (end, 1, j, b))
    span = last - skip
    return [a / span for a in area], fmean(stay)


from qsim import network


def exp_times(mean):
    return [lambda rng, m=m: rng.expovariate(1 / m)
            for m in mean]


def compare(outside, times, route, theory):
    runs = [network(outside, times, route, 200_000, k,
                    skip=2000) for k in seeds]
    print("formula  simulation")
    for i, f in enumerate(theory):
        m, h = ci([r[0][i] for r in runs])
        print(f"{f:7.3f} {m:7.3f} ± {h:.3f}"
              f"  L{i + 1}")
    m, h = ci([r[1] for r in runs])
    f = sum(theory) / sum(outside)
    print(f"{f:7.3f} {m:7.3f} ± {h:.3f}  W")


compare(outside, exp_times(mean), route, L)


def office(mean, back=0.2):
    r = [route[0], [back, 0.0, 0.9 - back], route[2]]
    lam = flows(outside, r)
    rho = [x * m for x, m in zip(lam, mean)]
    total = sum(p / (1 - p) for p in rho)
    return total / sum(outside), rho


cases = ((mean, 0.2, "as it is"),
         ([1.0, 1.2, 1.0], 0.2, "Review 20% less"),
         ([1.0, 0.75, 1.0], 0.2, "Review halved"),
         ([1.0, 0.4, 1.0], 0.2, "Review 0.4 min"),
         ([0.8, 1.5, 1.0], 0.2, "Intake 20% less"),
         (mean, 0.1, "redos cut to 10%"))
for m, back, name in cases:
    W, rho = office(m, back)
    print(f"{W:5.2f}",
          " ".join(f"{r:4.0%}" for r in rho), name)


fixed = [lambda rng, m=m: m for m in mean]
compare(outside, fixed, route, L)


def two_in_line(same, lam, seed, n=200_000):
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    a = [rng.expovariate(1.0) for _ in range(n)]
    b = a if same else [rng.expovariate(1.0)
                        for _ in range(n)]
    w1 = waits(g, a)
    out, t = [], 0.0
    for x, w, s in zip(g, w1, a):
        t += x
        out.append(t + w + s)
    g2 = [q - p for p, q in zip([0.0] + out, out)]
    return fmean(waits(g2, b)[5000:])


for lam in (0.5, 0.8, 0.95):
    print(f"{lam:.0%}  formula {lam / (1 - lam):.2f}")
    for same in (False, True):
        name = "same" if same else "independent"
        m, h = ci([two_in_line(same, lam, k)
                   for k in seeds])
        print(f"      {m:6.2f} ± {h:.2f}  {name}")
