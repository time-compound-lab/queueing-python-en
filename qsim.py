"""Queueing toolbox: what the book builds, in one file

Standard library only. Each chapter explains its own.
"""
import heapq
import math
import random
from collections import deque
from statistics import NormalDist, fmean, pstdev, stdev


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


def ci(xs):
    """Mean, and the half-width of its 95% interval"""
    n = len(xs) - 1
    z = NormalDist().inv_cdf(0.975)
    t = z + (z**3 + z) / (4*n) \
        + (5*z**5 + 16*z**3 + 3*z) / (96*n*n)
    return fmean(xs), t * stdev(xs) / math.sqrt(n + 1)


def mm1(lam, mu):
    """M/M/1: utilization, L, time in system, wait"""
    rho = lam / mu
    if rho >= 1:
        raise ValueError("rho >= 1: endless line")
    W = 1 / (mu - lam)
    return {"rho": rho, "L": lam * W,
            "W": W, "Wq": rho * W}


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


def arrivals(gaps):
    """Turn a list of gaps into arrival times"""
    came, t = [], 0.0
    for g in gaps:
        t += g
        came.append(t)
    return came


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


def mg1(lam, mean, cs2):
    """Mean wait in an M/G/1"""
    rho = lam * mean
    if rho >= 1:
        raise ValueError("rho >= 1: endless line")
    return rho / (1 - rho) * (1 + cs2) / 2 * mean


def kingman(rho, ca2, cs2, mean=1.0):
    """Approximate mean wait in a G/G/1"""
    if rho >= 1:
        raise ValueError("rho >= 1: endless line")
    return rho / (1 - rho) * (ca2 + cs2) / 2 * mean


def lumpiness(gaps, service, width):
    """Spread of work per box, Poisson arrivals = 1"""
    t, boxes = 0.0, {}
    for g, s in zip(gaps, service):
        t += g
        k = int(t / width)
        boxes[k] = boxes.get(k, 0.0) + s
    # drop the last, partial box
    n = int(t / width)
    work = [boxes.get(k, 0.0) for k in range(n)]
    square = sum(s * s for s in service)
    poisson = math.sqrt(square * width / t)
    return pstdev(work) / poisson


def pick(rng, row):
    """Draw a destination from row, or None"""
    u = rng.random()
    for j, p in enumerate(row):
        if u < p:
            return j
        u -= p
    return None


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


def mva(demand, think, users):
    """Closed network: (throughput, response) list"""
    q, out = [0.0] * len(demand), []
    for n in range(1, users + 1):
        r = [d * (1 + x) for d, x in zip(demand, q)]
        flow = n / (think + sum(r))
        q = [flow * x for x in r]
        out.append((flow, sum(r)))
    return out
