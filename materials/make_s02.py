"""Data for session 2: the honest rows of session 1, and the scores of twelve attempts. Constructed."""
import csv, math, random, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"starter/session-01"))
import solution as s1
OUT = ROOT/"starter/session-02"
rows = s1.make_rows(s1.read("visits.csv"), s1.read("events.csv"), s1.morning, "recorded")
with (OUT/"rows.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["visit", "day", "ahead", "missed", "moved", "came"])
    for r in rows: w.writerow([r["visit"], r["starts"][:10], r["ahead"], r["missed"], r["moved"], r["came"]])
r = random.Random(4)
# name: (where it ends, how fast it gets there). Attempt 9 starts slowly and ends best.
plan = [(.431, 5), (.418, 6), (.455, 4), (.409, 6), (.470, 5), (.422, 4), (.448, 7), (.405, 5), (.380, 12), (.436, 5), (.412, 7), (.463, 6)]
with (OUT/"attempts.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["attempt", "minute", "error"])
    for i, (end, slow) in enumerate(plan, 1):
        for m in range(1, 41): w.writerow([i, m, f"{end + (.69 - end) * math.exp(-m / slow) + r.gauss(0, .002):.4f}"])
print("s02", len(rows))
