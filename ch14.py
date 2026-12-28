"""Chapter 14: Closed Networks: The System You Can't Overload

Run: python3 ch14.py
"""
# add to qsim.py
def mva(demand, think, users):
    """Closed network: (throughput, response) list"""
    q, out = [0.0] * len(demand), []
    for n in range(1, users + 1):
        r = [d * (1 + x) for d, x in zip(demand, q)]
        flow = n / (think + sum(r))
        q = [flow * x for x in r]
        out.append((flow, sum(r)))
    return out


from qsim import mva

demand, think = [0.04, 0.10, 0.06], 5.0
table = mva(demand, think, 200)
print("   N      X      R")
for n in (1, 10, 30, 52, 70, 100, 200):
    x, r = table[n - 1]
    print(f"{n:4} {x:6.2f} {r:6.2f}")


import heapq
import random
from collections import deque
from statistics import fmean

from qsim import ci

seeds = range(14_000, 14_020)


def closed(demand, think, users, seed,
           until=4000.0, skip=400.0, draw=None):
    """Throughput per second and mean response time"""
    rng = random.Random(seed)
    draw = draw or (lambda m: rng.expovariate(1 / m))
    k = len(demand)
    lines = [deque() for _ in range(k)]
    # events are (time, place finished, requested at)
    # place -1 means "done thinking"
    plan = [(rng.expovariate(1 / think), -1, 0.0)
            for _ in range(users)]
    heapq.heapify(plan)
    done = []
    while plan[0][0] < until:
        now, i, born = heapq.heappop(plan)
        if i < 0:
            born = now
        else:
            lines[i].popleft()
            if lines[i]:
                end = now + draw(demand[i])
                nxt = (end, i, lines[i][0])
                heapq.heappush(plan, nxt)
        if i + 1 == k:
            if now > skip:
                done.append(now - born)
            end = now + rng.expovariate(1 / think)
            heapq.heappush(plan, (end, -1, 0.0))
        else:
            lines[i + 1].append(born)
            if len(lines[i + 1]) == 1:
                end = now + draw(demand[i + 1])
                nxt = (end, i + 1, born)
                heapq.heappush(plan, nxt)
    return len(done) / (until - skip), fmean(done)


for n in (30, 52, 100):
    runs = [closed(demand, think, n, k)
            for k in seeds]
    (x, i), (r, j) = map(ci, zip(*runs))
    fx, fr = table[n - 1]
    print(f"{n:3} {fx:5.2f} {fr:5.2f}  formula")
    print(f"    {x:5.2f} {r:5.2f}"
          f"  ±{i:.2f} ±{j:.2f}")


for n in (30, 52, 100):
    runs = [closed(demand, think, n, k,
                   draw=lambda m: m) for k in seeds]
    (x, i), (r, j) = map(ci, zip(*runs))
    print(f"{n:3} {x:5.2f} {r:5.2f}"
          f"  ±{i:.2f} ±{j:.2f}")


def open_time(lam):
    if lam * max(demand) >= 1:
        return "overflows"
    r = sum(d / (1 - lam * d) for d in demand)
    return f"{r:.2f} s"


print("arrivals/s and response, open network")
for lam in (5, 8, 9, 9.5, 9.9, 10.5):
    print(f"{lam:5} {open_time(lam)}")


plans = (([0.04, 0.10, 0.06], "as it is"),
         ([0.02, 0.10, 0.06], "app 2x faster"),
         ([0.04, 0.05, 0.06], "database 2x faster"),
         ([0.04, 0.05, 0.03], "disk 2x faster too"))
print("   30 users   100 users   200 users")
for d, name in plans:
    t = mva(d, think, 200)
    cells = [f"{x:.1f}/{r:.1f}"
             for x, r in (t[29], t[99], t[199])]
    print(name)
    print(*(f"{cell:>11}" for cell in cells))
