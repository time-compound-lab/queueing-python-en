"""Chapter 15: Choosing the Number of Servers from 2000 Records

Run: python3 ch15.py
"""
import csv
import math
import random
from statistics import fmean, variance

from qsim import ci, mmc, waits_c

# minutes open
OPEN = 480
days = {}
with open("data/desk.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        row = float(r["arrive"]), float(r["service"])
        days.setdefault(int(r["day"]), []).append(row)
# sort by arrival
days = [sorted(d, key=lambda r: r[0])
        for d in days.values()]

service = [s for d in days for _, s in d]
n, mean = len(service), fmean(service)
cs2 = variance(service) / mean**2
lam = n / (OPEN * len(days))
print(f"{n} customers  {lam:.3f} per min")
print(f"service {mean:.2f} min  cv2 {cs2:.2f}")
print("customers per day")
size = [len(d) for d in days]
print(*size[:5])
print(*size[5:])


for c in (3, 4, 5, 6):
    f = mmc(lam, 1 / mean, c)
    w = f["Wq"] * (1 + cs2) / 2
    print(f"{c} {f['rho']:4.0%} {w:6.2f} min")


def flow(gaps, service, c):
    return fmean(waits_c(gaps, service, c))


def split(day):
    came = [t for t, _ in day]
    gaps = [b - a for a, b in zip([0.0] + came, came)]
    return gaps, [s for _, s in day]


def mix(some_days, c, times=400):
    """Mean waits with the order shuffled, sorted"""
    rng = random.Random(15_000)
    pairs = [split(d) for d in some_days]
    mixed = []
    for _ in range(times):
        one = []
        for g, s in pairs:
            rng.shuffle(g)
            rng.shuffle(s)
            one.append(flow(g, s, c))
        mixed.append(fmean(one))
    return sorted(mixed)


def test(some_days, c):
    """Actual value, shuffled range, share >= real"""
    real = fmean(flow(*split(d), c)
                 for d in some_days)
    mixed = mix(some_days, c)
    cut = len(mixed) // 40
    lo, hi = mixed[cut], mixed[-cut]
    share = fmean(x >= real for x in mixed)
    return real, lo, hi, share


print("day  real   mixed        share")
for k, day in enumerate(days, 1):
    real, lo, hi, p = test([day], 4)
    print(f"{k:3} {real:5.2f}"
          f"  {lo:.2f} - {hi:.2f}  {p:6.1%}")


print("c formula  real   mixed")
for c in (3, 4, 5):
    f = mmc(lam, 1 / mean, c)["Wq"] * (1 + cs2) / 2
    real, lo, hi, p = test(days, c)
    print(f"{c} {f:6.2f} {real:6.2f}"
          f"  {lo:5.2f} - {hi:5.2f} {p:5.1%}")


hours = math.ceil(OPEN / 60)


def box(t):
    """Which hour. At closing counts as the last"""
    return min(int(t // 60), hours - 1)


per_hour = [0.0] * hours
for d in days:
    for t, _ in d:
        per_hour[box(t)] += 1 / len(days)
print("from 9", *(f"{x:.0f}" for x in per_hour))
top = max(per_hour) / 60 * mean
print(f"busiest hour: {top:.1f} erlangs of work")

size = [len(d) for d in days]
print(f"daily count, variance / mean:"
      f" {variance(size) / fmean(size):.1f}")


for c in (3, 4, 5, 6):
    m, h = ci([flow(*split(d), c) for d in days])
    print(f"{c} {m:6.2f} ± {h:.2f}")


def learn(some_days):
    """Pull what the model needs out of the log"""
    k = len(some_days)
    rate = [0.0] * hours
    for d in some_days:
        for t, _ in d:
            rate[box(t)] += 1 / 60 / k
    size = [len(d) for d in some_days]
    m = fmean(size)
    sway = math.sqrt(max(0.0, variance(size) - m)) / m
    return rate, sway, [s for d in some_days
                        for _, s in d]


def make_day(model, rng, more=1.0):
    rate, sway, service = model
    busy = max(0.05, rng.gauss(1.0, sway)) * more
    top, t, out = max(rate) * busy, 0.0, []
    while True:
        t += rng.expovariate(top)
        if t >= OPEN:
            return out
        now = rate[box(t)] * busy
        if rng.random() < now / top:
            out.append((t, rng.choice(service)))


def predict(model, c, seed, days=500, more=1.0):
    rng = random.Random(seed)
    made = [make_day(model, rng, more)
            for _ in range(days)]
    return ci([flow(*split(d), c) for d in made if d])


model = learn(days)
for c in (3, 4, 5, 6):
    m, h = predict(model, c, 15_000)
    print(f"{c} {m:6.2f} ± {h:.2f}")


def refit(c, times=200, more=1.0):
    rng = random.Random(15_001)
    out = []
    for k in range(times):
        again = [rng.choice(days) for _ in days]
        m, _ = predict(learn(again), c, k, 60, more)
        out.append(m)
    out.sort()
    return out[times // 40], out[-times // 40]


for c in (4, 5):
    lo, hi = refit(c)
    print(f"{c} {lo:5.2f} - {hi:.2f}")


import make_record

rng = random.Random(15_002)
truth = [make_record.one_day(rng)
         for _ in range(2000)]
print("c formula record model  truth")
for c in (3, 4, 5, 6):
    a = (mmc(lam, 1 / mean, c)["Wq"]
         * (1 + cs2) / 2)
    b, _ = ci([flow(*split(d), c) for d in days])
    m, _ = predict(model, c, 15_000)
    t, h = ci([flow(*split(d), c) for d in truth])
    print(f"{c} {a:6.2f} {b:6.2f} {m:6.2f}"
          f" {t:6.2f} ± {h:.2f}")


print("c  model     range         truth")
for c in (5, 6):
    m, _ = predict(model, c, 15_000, more=1.2)
    lo, hi = refit(c, more=1.2)
    rng = random.Random(15_003)
    future = [make_record.one_day(rng, 1.2)
              for _ in range(2000)]
    t, _ = ci([flow(*split(d), c) for d in future])
    print(f"{c} {m:6.2f}  {lo:5.2f} - {hi:5.2f}"
          f"  {t:6.2f}")


def judge(days, goal, open_min):
    """Verdict and number of servers (or None)"""
    service = [s for d in days for _, s in d]
    mean = fmean(service)
    fix = (1 + variance(service) / mean**2) / 2
    lam = len(service) / (open_min * len(days))

    def formula(c):
        return mmc(lam, 1 / mean, c)["Wq"] * fix

    first = c = int(lam * mean) + 1
    while formula(c) > goal:
        c += 1
    w = formula(c)
    real, lo, hi, _ = test(days, c)
    print(f"servers {c}  formula {w:.2f} min")
    print(f"log {real:.2f}  "
          f"shuffled {lo:.2f} - {hi:.2f}")
    if len(days) < 5:
        return "not enough data", None
    if real < lo or real > hi:
        why = "the order matters"
    elif w < lo or w > hi:
        why = "more than the order"
    elif hi > goal:
        return "not enough data", None
    else:
        return "no difference found", c
    # forget the formula; replay the log to decide
    for c in range(first, len(service) + 1):
        m, h = ci([flow(*split(d), c) for d in days])
        if m + h <= goal:
            return why, c
    return why, None


print(*judge(days, 2, OPEN))
print(*judge(days[:1], 2, OPEN))
