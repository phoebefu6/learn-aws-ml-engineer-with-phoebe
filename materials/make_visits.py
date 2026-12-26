"""Data for session 1: six months of visits at Brackenhall Clinics, and what was written down about them. Constructed."""
import csv, random, sys
from datetime import date, datetime, timedelta
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent / "starter/session-01"
FIRST, LAST = date(2026, 1, 5), date(2026, 6, 26)
CLINICS = ["Mill Lane"] * 5 + ["Harbour Street"] * 3 + ["Station View", "Orchard Road"]
T = "%Y-%m-%d %H:%M"

def month_end(day):
    """Harbour Street sends its paper lists once a month. Somebody types them in on the first workday of the next month."""
    d = (day.replace(day=1) + timedelta(days=32)).replace(day=1)
    while d.weekday() > 4: d += timedelta(days=1)
    return d

def make(seed=7):
    r = random.Random(seed)
    days = [FIRST + timedelta(days=i) for i in range((LAST - FIRST).days + 1)]
    days = [d for d in days if d.weekday() < 5]
    people = [(f"P-{i:04d}", r.choice(CLINICS), r.betavariate(.5, 3.2)) for i in range(1, 901)]
    plan = []
    for person in people:
        for d in r.sample(days, r.choice([3, 4, 5, 6, 7, 8, 9])): plan.append((d, r.choice(range(8, 17)), r.choice([0, 15, 30, 45]), person))
    plan.sort(key=lambda p: (p[0], p[1], p[2], p[3][0]))
    visits, events = [], []
    for n, (d, h, m, (patient, clinic, habit)) in enumerate(plan, 1):
        vid, starts = f"V-{n:04d}", datetime(d.year, d.month, d.day, h, m)
        ahead = r.choice([0, 1, 2, 3, 5, 7, 7, 10, 14, 14, 21, 28, 35])
        moved = ahead >= 3 and r.random() < .16
        p = min(.95, habit * (.65 + ahead / 26) + (.14 if moved else 0))
        came = r.random() >= p
        visits.append([vid, patient, clinic, (d - timedelta(days=ahead)).isoformat(), starts.strftime(T), "yes" if came else "no"])
        if moved:
            t = datetime(d.year, d.month, d.day, r.randrange(9, 17), r.randrange(60)) - timedelta(days=r.randint(1, ahead - 1))
            events.append([vid, patient, "moved", t.strftime(T), t.strftime(T)])
        if not came:
            typed = datetime.combine(d, datetime.min.time()).replace(hour=17, minute=r.randrange(60))
            if clinic == "Harbour Street": typed = datetime.combine(month_end(d), datetime.min.time()).replace(hour=10, minute=r.randrange(60))
            events.append([vid, patient, "missed", starts.strftime(T), typed.strftime(T)])
            if r.random() < .93:
                sent = typed + timedelta(days=r.randint(1, 3))
                events.append([vid, patient, "letter", sent.strftime(T), sent.strftime(T)])
    events.sort(key=lambda e: (e[4], e[0], e[2]))
    return visits, events

if __name__ == "__main__":
    visits, events = make(int(sys.argv[1]) if sys.argv[1:] else 7)
    for name, head, rows in [("visits.csv", ["visit", "patient", "clinic", "booked", "starts", "came"], visits), ("events.csv", ["visit", "patient", "what", "happened", "recorded"], events)]:
        with (OUT / name).open("w", newline="") as f: csv.writer(f, lineterminator="\n").writerows([head, *rows])
    print(len(visits), "visits", sum(v[5] == "no" for v in visits), "missed", len(events), "events")
