"""Chapter 11: Shuffle the Packets, and the Wait Disappears

Run: python3 ch11.py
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


import gzip
import random
from statistics import fmean

from qsim import ci, waits

times, sizes = [], []
path = "data/BC-pAug89.txt.gz"
with gzip.open(path, "rt") as f:
    for line in f:
        t, b = line.split()
        # seconds to milliseconds
        times.append(float(t) * 1000)
        sizes.append(int(b))

gaps = [b - a for a, b in zip([0] + times, times)]
print(f"{len(times):,} packets"
      f"  {times[-1] / 60000:.1f} min")
print(f"{fmean(gaps):7.3f} ms     mean gap")
print(f"{fmean(sizes):7.1f} bytes  mean size")


def service(rho):
    """Service times on a line that gives this rho"""
    speed = fmean(sizes) / (rho * fmean(gaps))
    return [b / speed for b in sizes]


s50 = service(0.5)
# bytes per millisecond
speed = sizes[0] / s50[0]
print(f"{fmean(s50):.3f} ms    mean service time")
print(f"{speed * 8 / 1000:.2f} Mbps   line speed")


def formula(rho):
    lam = 1 / fmean(gaps)
    square = fmean(x * x for x in service(rho))
    return lam * square / (2 * (1 - rho))


def replay(rho):
    """Mean wait with the trace replayed as it is"""
    return fmean(waits(gaps, service(rho)))


print(f"{formula(0.5):7.2f} ms  formula")
print(f"{replay(0.5):7.2f} ms  as recorded")


def poisson_run(seed):
    rng = random.Random(seed)
    lam = 1 / fmean(gaps)
    g = [rng.expovariate(lam) for _ in gaps]
    s = s50[:]
    rng.shuffle(s)
    return fmean(waits(g, s))


m, h = ci([poisson_run(seed) for seed in range(10)])
print(f"{m:.3f} ± {h:.3f} ms  Poisson arrivals")
print(f"{formula(0.5):.3f} ms          formula")


print(" rho  formula  replay  ratio")
for rho in (0.2, 0.3, 0.4, 0.5, 0.6, 0.7):
    f, r = formula(rho), replay(rho)
    print(f"{rho:4.0%} {f:8.2f} {r:7.1f} {r/f:6.0f}")


def shuffled(xs, rng):
    ys = xs[:]
    rng.shuffle(ys)
    return ys


def mix(mix_gap, mix_size):
    out = []
    for seed in range(10):
        rng = random.Random(seed)
        g = shuffled(gaps, rng) if mix_gap else gaps
        s = shuffled(s50, rng) if mix_size else s50
        out.append(fmean(waits(g, s)))
    return ci(out)


print(f"{replay(0.5):6.2f}         as recorded")
for a, b, name in ((0, 1, "sizes shuffled"),
                   (1, 0, "gaps shuffled"),
                   (1, 1, "both shuffled")):
    m, h = mix(a, b)
    print(f"{m:6.2f} ± {h:.2f}  {name}")


slide = [fmean(waits(gaps, s50[k:] + s50[:k]))
         for k in range(100_000, 1_000_000, 100_000)]
print(f"{min(slide):.1f} to {max(slide):.1f} ms")


def mix_inside(seconds, seed):
    rng = random.Random(seed)
    boxes = {}
    for t, g, s in zip(times, gaps, s50):
        k = int(t / 1000 / seconds)
        boxes.setdefault(k, []).append((g, s))
    pairs = []
    for box in boxes.values():
        rng.shuffle(box)
        pairs += box
    return fmean(waits(*zip(*pairs)))


print("box(s)  wait(ms)")
for sec in (0.1, 1, 10, 30, 60, 300):
    m, h = ci([mix_inside(sec, k) for k in range(5)])
    print(f"{sec:6} {m:7.1f} ± {h:.1f}")


w = waits(gaps, s50)
late = {}
for t, x in zip(times, w):
    k = int(t / 10000)
    late[k] = late.get(k, 0) + x
top = sorted(late.values(), reverse=True)
for k in (3, 10, 30):
    share = sum(top[:k]) / sum(top)
    print(f"{share:.0%}  in the top {k} boxes")
print(f"{len(late)} boxes in all")
print(f"longest wait {max(w) / 1000:.1f} seconds")


# add to qsim.py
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


from qsim import lumpiness

rng = random.Random(0)
g_mix, s_mix = shuffled(gaps, rng), shuffled(s50, rng)
lam = 1 / fmean(gaps)
g_poi = [rng.expovariate(lam) for _ in gaps]
print("box(s)  real   mix  poisson")
for sec in (0.01, 0.1, 1, 10, 60):
    row = [lumpiness(g, s, sec * 1000)
           for g, s in ((gaps, s50), (g_mix, s_mix),
                        (g_poi, s_mix))]
    print(f"{sec:6}", *(f"{x:5.1f}" for x in row))


def highest(wait, target=10.0):
    """Highest utilization with mean wait <= target"""
    lo, hi = 0.01, 0.99
    for _ in range(12):
        mid = (lo + hi) / 2
        if wait(mid) <= target:
            lo = mid
        else:
            hi = mid
    return lo


for name, f in (("formula", formula),
                ("trace  ", replay)):
    rho = highest(f)
    speed = fmean(sizes) / (rho * fmean(gaps))
    print(f"{name}  up to {rho:.0%}"
          f"  needs {speed * 8 / 1000:.2f} Mbps")


cut = [[] for _ in range(10)]
for t, g, s in zip(times, gaps, s50):
    if t < 3_000_000:
        cut[int(t / 300_000)].append((g, s))
res = [fmean(waits(*zip(*c))) for c in cut]
print("mean wait in each 5 minutes (ms)")
print([round(x) for x in res[:5]])
print([round(x) for x in res[5:]])
