"""Data for session 4: one day of questions from three users of the model. Constructed."""
import csv, math, random
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent/"starter/session-04"
r = random.Random(5); lines = [["morning list", 6 * 60 + 45, 43]]
for m in range(8 * 60, 20 * 60):
    k = sum(r.random() < .11 for _ in range(3))
    if (8 * 60 + 50 <= m < 9 * 60 + 25) or (13 * 60 <= m < 13 * 60 + 25): k = 0      # nobody books while reception has its meeting, and at lunch
    if k: lines.append(["booking page", m, k])
for m in range(24 * 60):
    h = m / 60; day = math.exp(-((h - 10.5) / 2.6) ** 2) + .8 * math.exp(-((h - 17) / 2.4) ** 2)
    lines.append(["partner website", m, round(60 * (6 + 138 * day) * r.uniform(.9, 1.1))])
lines.sort(key=lambda x: (x[1], x[0]))
with (OUT/"requests.csv").open("w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([["who", "minute", "requests"], *([w, f"{m//60:02d}:{m%60:02d}", n] for w, m, n in lines)])
with (OUT/"users.csv").open("w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([["who", "may_wait", "why"], ["morning list", 1800, "reception reads it at 07:30"], ["booking page", 12, "a patient looks at a green circle"], ["partner website", .5, "200 other clinics show the answer in their own page"]])
print("s04", len(lines))
