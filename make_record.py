"""The program that made data/desk.csv, the log in Chapter 15 (a made-up counter)

The log is generated from the "true" counter described here.
It is more fun not to look until you have finished Chapter 15.
"""
import math
import random
from pathlib import Path

# mean arrivals in each hour from 9 to 5 (200 in all)
RATE = [14, 20, 30, 37, 36, 27, 20, 16]
MEAN, CS2 = 6.0, 0.8          # mean service time (minutes) and its squared cv
OPEN = 480                    # minutes open


def one_day(rng, more=1.0):
    """One day: [(minutes since opening, service minutes), ...]"""
    busy = rng.gauss(1.0, 0.08) * more    # how busy the day is
    top = max(RATE) / 60 * busy
    v = math.log(1 + CS2)
    out, t = [], 0.0
    while True:
        t += rng.expovariate(top)
        if t >= OPEN:
            return out
        if rng.random() < RATE[int(t // 60)] / max(RATE):
            s = MEAN * rng.lognormvariate(-v / 2, math.sqrt(v))
            out.append((t, s))


def main():
    rng = random.Random(15_000)
    path = Path(__file__).resolve().parent / "data/desk.csv"
    with open(path, "w", encoding="utf-8") as f:
        f.write("day,arrive,service\n")
        for day in range(1, 11):
            for t, s in one_day(rng):
                f.write(f"{day},{t:.1f},{s:.1f}\n")


if __name__ == "__main__":
    main()
