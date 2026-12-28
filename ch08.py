"""Chapter 8: Customers Who Leave: The Line That Should Be Infinite

Run: python3 ch08.py
"""
import math
import random
from collections import Counter
from statistics import fmean


# add to qsim.py
def arrivals(gaps):
    """Turn a list of gaps into arrival times"""
    came, t = [], 0.0
    for g in gaps:
        t += g
        came.append(t)
    return came


# add to qsim.py
def desk(gaps, service, c=1, room=math.inf,
         patience=None, order=None):
    """c servers: waits, and what became of each"""
    came = arrivals(gaps)
    n = len(came)
    order = order or range(n)
    out, fate = [0.0] * n, [None] * n
    DONE, QUIT, COME = 0, 1, 2
    plan = [(t, COME, 0) for t in came[:1]]
    line, waiting, busy = [], 0, 0
    while plan:
        now, what, i = heapq.heappop(plan)
        if what == COME:
            if i + 1 < n:
                nxt = (came[i + 1], COME, i + 1)
                heapq.heappush(plan, nxt)
            if busy + waiting >= room:
                fate[i] = "full"
                continue
            heapq.heappush(line, (order[i], i))
            waiting += 1
            if patience:
                end = now + patience[i]
                heapq.heappush(plan, (end, QUIT, i))
        elif what == QUIT:
            if fate[i] is None:
                fate[i], out[i] = "left", patience[i]
                waiting -= 1
        else:
            busy -= 1
        while waiting and busy < c:
            j = heapq.heappop(line)[1]
            if fate[j]:
                continue
            fate[j], out[j] = "served", now - came[j]
            waiting, busy = waiting - 1, busy + 1
            end = now + service[j]
            heapq.heappush(plan, (end, DONE, j))
    return out, fate


from qsim import ci, desk, erlang_b, waits_c

seeds = range(8000, 8020)
rng = random.Random(8000)
g = [rng.expovariate(2.7) for _ in range(100_000)]
s = [rng.expovariate(1.0) for _ in range(100_000)]
out, fate = desk(g, s, 3)
print(max(abs(x - y) for x, y in
          zip(out, waits_c(g, s, 3))), Counter(fate))


def two_kinds(rng):
    mean = 0.5 if rng.random() < 0.9 else 5.5
    return rng.expovariate(1 / mean)


def blocked(serve_time, seed, n=100_000):
    rng = random.Random(seed)
    g = [rng.expovariate(8.0) for _ in range(n)]
    s = [serve_time(rng) for _ in range(n)]
    fate = desk(g, s, 10, room=10)[1][5000:]
    return fmean(f == "full" for f in fate)


print(f"{erlang_b(10, 8.0):.4f}           Erlang B")
exp1 = lambda rng: rng.expovariate(1.0)
one = lambda rng: 1.0
for f, name in ((exp1, "exponential"),
                (one, "exactly 1"),
                (two_kinds, "10% take longer")):
    m, h = ci([blocked(f, seed) for seed in seeds])
    print(f"{m:.4f} ± {h:.4f}  {name}")


def blocked_pairs(seed, n=100_000):
    rng = random.Random(seed)
    g = [0.0 if rng.random() < 0.5
         else rng.expovariate(4.0) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    fate = desk(g, s, 10, room=10)[1][5000:]
    return fmean(f == "full" for f in fate)


m, h = ci([blocked_pairs(seed) for seed in seeds])
print(f"{m:.4f} ± {h:.4f}  arrivals in clumps")


# add to qsim.py
def erlang_a(lam, mu, c, theta):
    """M/M/c+M: shares who give up and who wait"""
    if theta <= 0:
        raise ValueError("theta must be above 0")
    p, total, late, queue, n = 1.0, 1.0, 0.0, 0.0, 0
    while n < c or p > total * 1e-12:
        n += 1
        down = min(n, c) * mu + max(0, n - c) * theta
        p *= lam / down
        total += p
        # keep the numbers from overflowing
        if total > 1e200:
            p, total = p / 1e200, total / 1e200
            late, queue = late / 1e200, queue / 1e200
        if n >= c:
            late += p
            queue += (n - c) * p
    return {"left": theta * queue / total / lam,
            "wait": late / total,
            "Wq": queue / total / lam}


from qsim import erlang_a


def calls(lam, c, theta, seed, n=100_000):
    rng = random.Random(seed)
    g = [rng.expovariate(lam) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    p = [rng.expovariate(theta) for _ in range(n)]
    out, fate = desk(g, s, c, patience=p)
    return out[5000:], fate[5000:]


f = erlang_a(11.0, 1.0, 10, 1.0)
left, late, wait = [], [], []
for seed in seeds:
    out, fate = calls(11.0, 10, 1.0, seed)
    left.append(fmean(x == "left" for x in fate))
    late.append(fmean(x > 0 for x in out))
    wait.append(fmean(out))
print("formula  simulation")
for key, xs in (("left", left), ("wait", late),
                ("Wq", wait)):
    m, h = ci(xs)
    print(f"{f[key]:.4f} {m:.4f} ± {h:.4f}  {key}")


print("patience left served  gone  in20s")
for minutes in (30, 3, 0.5):
    ls, sv, gn, ok = [], [], [], []
    for seed in seeds:
        out, fate = calls(10.0, 10, 3 / minutes, seed)
        yes = [x * 180 for x, f in zip(out, fate)
               if f == "served"]
        no = [x * 180 for x, f in zip(out, fate)
              if f == "left"]
        ls.append(len(no) / len(out))
        sv.append(fmean(yes))
        gn.append(fmean(no))
        ok.append(fmean(x <= 20 for x in yes))
    print(f"{minutes:4} min {fmean(ls):5.0%}"
          f" {fmean(sv):5.0f}s"
          f" {fmean(gn):4.0f}s"
          f" {fmean(ok):6.0%}")


# mean patience is 180 seconds
out, fate = calls(10.0, 10, 1.0, 8000)
gone = [x for x, f in zip(out, fate) if f == "left"]
total = sum(out) / len(gone)
print(f"{fmean(gone) * 180:4.0f} s  mean of quitters")
print(f"{total * 180:4.0f} s  all waits / quitters")


def left_with(patience, seed, n=100_000):
    rng = random.Random(seed)
    g = [rng.expovariate(11.0) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    p = [patience(rng) for _ in range(n)]
    fate = desk(g, s, 10, patience=p)[1][5000:]
    return fmean(f == "left" for f in fate)


f = erlang_a(11.0, 1.0, 10, 1.0)["left"]
print(f"{f:.3f}          Erlang A")
flat = lambda rng: rng.uniform(0, 2)
half = lambda rng: rng.choice((0.05, 1.95))
for fn, name in ((exp1, "exponential"),
                 (one, "exactly 1 for all"),
                 (flat, "uniform, 0 to 2"),
                 (half, "half quit at once")):
    m, h = ci([left_with(fn, seed) for seed in seeds])
    print(f"{m:.3f} ± {h:.3f}  {name}")
