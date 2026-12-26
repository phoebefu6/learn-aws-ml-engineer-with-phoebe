"""Data for session 3: three months of visits with the scores of three model versions. Constructed.
Version 6 is live. Version 7 uses "missed in the last 30 days", which is empty at Harbour Street until the month is typed in.
Version 8 knows this and uses only what was recorded, so it is a little better everywhere."""
import csv, random
from datetime import date, timedelta
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent/"starter/session-03/scores.csv"
def make(seed):
    r = random.Random(seed); days = [d for d in (date(2026, 4, 1) + timedelta(days=i) for i in range(91)) if d.weekday() < 5][:60]
    lines, n = [], 0
    for d in days:
        for _ in range(43):
            n += 1; clinic = r.choices(["Mill Lane", "Harbour Street", "Station View", "Orchard Road"], [42, 28, 24, 6])[0]
            p = r.betavariate(.45, 2.4); came = r.random() >= p
            look = lambda noise, shift=0: max(.01, min(.99, p * (1 + shift) + r.gauss(0, noise)))
            harbour = clinic == "Harbour Street"
            v6, v7, v8 = look(.13 if harbour else .28), look(.16, -.5) if harbour else look(.05), look(.06)
            lines.append([f"T-{n:04d}", clinic, d.isoformat(), "yes" if came else "no", *(f"{x:.3f}" for x in (v6, v7, v8))])
    return lines
if __name__ == "__main__":
    lines = make(3)
    with OUT.open("w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([["visit", "clinic", "day", "came", "v6", "v7", "v8"], *lines])
    print("s03", len(lines), sum(l[3] == "no" for l in lines))
