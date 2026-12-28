"""Chapter 4: Building a Discrete-Event Simulation

Run: python3 ch04.py
"""
import heapq

plan = []
heapq.heappush(plan, (3.0, "customer 1 leaves"))
heapq.heappush(plan, (1.5, "customer 2 arrives"))
heapq.heappush(plan, (4.2, "customer 3 arrives"))
while plan:
    print(heapq.heappop(plan))


# add to qsim.py
def serve(gaps, service, c=1):
    """c servers, one line. Return the waits"""
    came, t = [], 0.0
    for g in gaps:
        t += g
        came.append(t)
    # on a tie, DONE goes first
    DONE, COME = 0, 1
    # the event list
    plan = [(t, COME, 0) for t in came[:1]]
    # the line, and the number in service
    line, busy = deque(), 0
    out = [0.0] * len(came)
    while plan:
        now, what, i = heapq.heappop(plan)
        if what == COME:
            line.append(i)
            # schedule the next arrival
            k = i + 1
            if k < len(came):
                nxt = (came[k], COME, k)
                heapq.heappush(plan, nxt)
        else:
            busy -= 1
        # start as many as we can
        while line and busy < c:
            j = line.popleft()
            busy += 1
            out[j] = now - came[j]
            end = now + service[j]
            heapq.heappush(plan, (end, DONE, j))
    return out


from qsim import serve

print(serve([0, 1, 1, 1, 6], [5, 3, 2, 1, 2], c=2))


import random

from qsim import waits


def crowd(rho, n, seed):
    """Gaps and service times (mean 1), n of each"""
    rng = random.Random(seed)
    g = [rng.expovariate(rho) for _ in range(n)]
    s = [rng.expovariate(1.0) for _ in range(n)]
    return g, s


g, s = crowd(0.9, 100_000, 1)
a, b = waits(g, s), serve(g, s, 1)
print(f"{max(abs(x - y) for x, y in zip(a, b)):.1e}")


# add to qsim.py
def waits_c(gaps, service, c):
    """c servers, first come first served, but fast"""
    free, t, out = [0.0] * c, 0.0, []
    for g, s in zip(gaps, service):
        t += g
        # the server that frees up first
        start = max(t, free[0])
        heapq.heapreplace(free, start + s)
        out.append(start - t)
    return out


from qsim import waits_c

for c in (2, 5, 20):
    g, s = crowd(0.9 * c, 100_000, c)
    a, b = serve(g, s, c), waits_c(g, s, c)
    worst = max(abs(x - y) for x, y in zip(a, b))
    print(f"{c:2} {worst:.1e}")


from statistics import fmean, stdev


def saving(seed, same):
    g, s = crowd(1.8, 20_000, seed)
    now = fmean(waits_c(g, s, 2))
    if not same:
        g, s = crowd(1.8, 20_000, seed + 1000)
    fast = fmean(waits_c(g, [x * 0.95 for x in s], 2))
    return now - fast


for same, name in ((False, "different"),
                   (True, "same")):
    d = [saving(seed, same) for seed in range(200)]
    print(f"saves {fmean(d):.2f}"
          f"  spread {stdev(d):.2f}  {name}")
