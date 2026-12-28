"""Judge whether you may use the formula for your own log (Section 15.9)

Run: python3 mydesk.py data/desk.csv 480 2
     (the CSV log, minutes open, target mean wait in minutes)

The first line of the CSV is day,arrive,service: the number of the day,
minutes from opening to arrival, and minutes of service. See Appendix E.
"""
import csv
import random
import sys
from statistics import fmean, variance

from qsim import ci, mmc, waits_c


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


def load(path, open_min):
    """Read the CSV. Stop at a bad row and say which line it is"""
    days = {}
    # utf-8-sig also reads the invisible mark some spreadsheets put first
    with open(path, encoding="utf-8-sig", newline="") as f:
        try:
            lines = f.read().splitlines()
        except UnicodeDecodeError:
            sys.exit("This CSV isn't saved as UTF-8. Save it again, choosing CSV UTF-8")
        rows = csv.DictReader(lines, skipinitialspace=True)
        if rows.fieldnames:
            rows.fieldnames = [n.strip().lower() for n in rows.fieldnames]
        lack = {"day", "arrive", "service"} - set(rows.fieldnames or [])
        if lack:
            sys.exit("The first line has no column named: " + ", ".join(sorted(lack)))
        for r in rows:
            try:
                t, s = float(r["arrive"]), float(r["service"])
            except (TypeError, ValueError):
                sys.exit(f"Line {rows.line_num}: something here is not a number")
            if not 0 <= t <= open_min:
                sys.exit(f"Line {rows.line_num}: arrival at {t:g} minutes is outside the {open_min:g} minutes open")
            if not 0 <= s < float("inf"):
                sys.exit(f"Line {rows.line_num}: a service time of {s:g} minutes can't be used")
            days.setdefault(r["day"], []).append((t, s))
    # sort by arrival
    return [sorted(d, key=lambda r: r[0]) for d in days.values()]


def main(args):
    if len(args) != 3:
        sys.exit(__doc__)
    try:
        open_min, goal = float(args[1]), float(args[2])
    except ValueError:
        sys.exit("Give the minutes open and the target as numbers of minutes")
    if not (0 < open_min < float("inf") and 0 < goal < float("inf")):
        sys.exit("The minutes open and the target must be above 0")
    days = load(args[0], open_min)
    service = [s for d in days for _, s in d]
    if len(service) < 2 or sum(service) == 0:
        sys.exit("There are fewer than 2 customers, or every service time is 0")
    print(f"{len(days)} days  {len(service)} customers")
    why, c = judge(days, goal, open_min)
    print(f"Verdict: {why}")
    if c:
        print(f"Number of servers: {c}")
    else:
        print("This log can't settle the number of servers")


if __name__ == "__main__":
    main(sys.argv[1:])
