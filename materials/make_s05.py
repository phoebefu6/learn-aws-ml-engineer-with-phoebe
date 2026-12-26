"""Data for session 5: six months of morning lists, calls and results, and July without any calls. Constructed.
A call brings back 6 of 10 patients who would have stayed away. In June, half of all patients get "2+" in the column "missed", because new software also counts visits that the patient moved."""
import csv, random
from datetime import date, timedelta
from pathlib import Path
OUT = Path(__file__).resolve().parent.parent/"starter/session-05"
AHEAD, MISSED = ["0-2", "3-9", "10+"], ["0", "1", "2+"]
TRUE = {("0-2","0"):.04,("3-9","0"):.07,("10+","0"):.12,("0-2","1"):.13,("3-9","1"):.24,("10+","1"):.36,("0-2","2+"):.27,("3-9","2+"):.44,("10+","2+"):.58}
def typed(day, clinic):
    if clinic != "Harbour Street": return day
    return (day.replace(day=1) + timedelta(days=32)).replace(day=1)
def make(seed=8, each=100, on_list=15, left=3):
    r = random.Random(seed); d, end, rows, july, n = date(2026, 1, 5), date(2026, 7, 31), [], [], 0
    while d <= end:
        if d.weekday() < 5:
            today = []
            for _ in range(each):
                n += 1; a, m = r.choices(AHEAD, [30, 38, 32])[0], r.choices(MISSED, [56, 22, 22])[0]
                clinic = r.choices(["Mill Lane", "Harbour Street", "Station View", "Orchard Road"], [42, 28, 20, 10])[0]
                seen = "2+" if r.random() < .5 and d.month == 6 else m
                today.append(dict(visit=f"M-{n:05d}", day=d.isoformat(), clinic=clinic, ahead=a, missed=seen, promise=round(TRUE[a, seen], 2), stays=r.random() < TRUE[a, m], back=r.random() < .6, luck=r.random()))
            if d.month == 7: july += today
            else:
                picked = sorted(today, key=lambda t: (-t["promise"], t["luck"]))[:on_list]
                quiet = {t["visit"] for t in r.sample(picked, left)}
                for t in today:
                    l = t in picked; t["reception"] = "left alone" if t["visit"] in quiet else "called" if l else "not on the list"
                    t["came"] = "no" if t["stays"] and not (t["reception"] == "called" and t["back"]) else "yes"; t["recorded"] = typed(d, clinic := t["clinic"]).isoformat()
                rows += today
        d += timedelta(days=1)
    for t in july: t["came"] = "no" if t["stays"] else "yes"
    return rows, july
if __name__ == "__main__":
    rows, july = make()
    for name, head, data in [("mornings.csv", ["visit", "day", "clinic", "ahead", "missed", "promise", "reception", "came", "recorded"], rows), ("july.csv", ["visit", "day", "clinic", "ahead", "missed", "came"], july)]:
        with (OUT/name).open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows([t[h] for h in head] for t in data)
    print("s05", len(rows), len(july))
