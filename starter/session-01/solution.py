"""Session 1 drill: teach the model only what you knew that day.

visits.csv  six months of visits: visit, patient, clinic, booked (the day of the call), starts, came (yes or no)
events.csv  what was written down: visit, patient, what, happened, recorded
            what is "missed" (the patient did not come), "letter" (we wrote to the patient about it) or "moved"
            (the patient asked for another time). happened is when it was true. recorded is when somebody typed it in.

Every workday at 07:00, reception gets a list of five patients to call. The model makes this list.
It learns from January to May. June is the test: 20 workdays, so 100 calls.

The data is constructed.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
TODAY = "2026-07-20 12:00"   # the day somebody made the export
JUNE = "2026-06-01"
COLUMNS = ["ahead", "missed", "moved", "letter"]


def read(name: str) -> list[dict]:
    """Given: one dictionary for each line. All times are text like '2026-03-02 09:15', so < and > work."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


def morning(visit: dict) -> str:
    """Given: the moment when the list for this visit is made, 07:00 on the same day."""
    return visit["starts"][:10] + " 07:00"


def known(events: list[dict], when: str, clock: str = "recorded") -> list[dict]:
    """The events from before `when`. `clock` says which time counts: "recorded" or "happened"."""
    return [event for event in events if event[clock] < when]


def features(visit: dict, events: list[dict]) -> dict:
    """One row for the model, made only from this visit and from the events of this patient that you are given:

    ahead   days between the call and the visit, as text: "0-2", "3-9" or "10+"
    missed  how many "missed" events the patient has: 0, 1, or 2 for two and more
    moved   1 if this visit was moved, or else 0
    letter  1 if there was a letter about this visit, or else 0
    """
    days = (date.fromisoformat(visit["starts"][:10]) - date.fromisoformat(visit["booked"])).days
    about = [event["what"] for event in events if event["visit"] == visit["visit"]]
    return {
        "ahead": "0-2" if days < 3 else "3-9" if days < 10 else "10+",
        "missed": min(2, sum(event["what"] == "missed" for event in events)),
        "moved": int("moved" in about),
        "letter": int("letter" in about),
    }


def split(rows: list[dict], day: str) -> tuple[list[dict], list[dict]]:
    """(rows to learn from, rows to test on). A row whose visit starts before `day` is for learning."""
    return [row for row in rows if row["starts"] < day], [row for row in rows if row["starts"] >= day]


def too_good(rows: list[dict], columns: list[str], limit: float = 0.9, least: int = 30) -> list[str]:
    """The columns that nearly give the answer away.

    A column is too good if one of its values has at least `least` rows, and in `limit` or more of them the patient
    did not come (row["came"] is "no").
    """
    found = []
    for column in columns:
        groups = defaultdict(list)
        for row in rows:
            groups[row[column]].append(row["came"] == "no")
        if any(len(group) >= least and sum(group) / len(group) >= limit for group in groups.values()):
            found.append(column)
    return found


def differences(learned: list[dict], seen: list[dict], columns: list[str]) -> dict:
    """In how many visits does each column have another value than in the morning? {column: number}, without the zeros.

    Both lists have the same visits, but not always in the same order. row["visit"] is the visit.
    """
    live = {row["visit"]: row for row in seen}
    count = {column: sum(row[column] != live[row["visit"]][column] for row in learned) for column in columns}
    return {column: number for column, number in count.items() if number}


# ---- given: a small model, and the report ----
def make_rows(visits: list[dict], events: list[dict], when, clock: str) -> list[dict]:
    """One row for each visit. `when` is a function that says at what moment we look at the events."""
    mine = defaultdict(list)
    for event in events:
        mine[event["patient"]].append(event)
    return [{"visit": v["visit"], "starts": v["starts"], "came": v["came"], **features(v, known(mine[v["patient"]], when(v), clock))} for v in visits]


def learn(rows: list[dict], columns: list[str]):
    """A very small model: find the earlier visits with the same values. What share of those patients did not come?

    It adds ten average visits to each group, so that a group with one visit does not decide too much.
    """
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[column] for column in columns)].append(row["came"] == "no")
    average = sum(row["came"] == "no" for row in rows) / len(rows)

    def score(row: dict) -> float:
        same = groups.get(tuple(row[column] for column in columns), [])
        return (sum(same) + 10 * average) / (len(same) + 10)
    return score


def right(score, rows: list[dict]) -> float:
    """Of 100 visits, for how many is the model right?"""
    return 100 * sum((score(row) > 0.5) == (row["came"] == "no") for row in rows) / len(rows)


def calls(score, rows: list[dict], each_day: int = 5) -> tuple[int, int]:
    """The list for each morning: (patients who would really not come, patients called)."""
    days = defaultdict(list)
    for row in rows:
        days[row["starts"][:10]].append(row)
    picked = [row for day in days.values() for row in sorted(day, key=lambda r: (-score(r), r["visit"]))[:each_day]]
    return sum(row["came"] == "no" for row in picked), len(picked)


if __name__ == "__main__":
    visits, events = read("visits.csv"), read("events.csv")
    seen = split(make_rows(visits, events, morning, "recorded"), JUNE)[1]
    export = make_rows(visits, events, lambda visit: TODAY, "recorded")
    print("too good to be true:", ", ".join(too_good(export, COLUMNS)) or "nothing")
    print(f"\n{'':<27}{'June, in the test':>21}{'real mornings':>16}{'not the same as':>19}")
    print(f"{'learned from':<27}{'right':>7}{'found/calls':>14}{'found/calls':>16}{'in the morning':>18}")
    without = [column for column in COLUMNS if column != "letter"]
    for name, when, clock, columns in [
        ("the export of 20 July", lambda visit: TODAY, "recorded", COLUMNS),
        ("the export, without letter", lambda visit: TODAY, "recorded", without),
        ("what had happened by 07:00", morning, "happened", without),
        ("what we knew at 07:00", morning, "recorded", without),
    ]:
        old, june = split(make_rows(visits, events, when, clock), JUNE)
        model = learn(old, columns)
        test, live = calls(model, june), calls(model, seen)
        wrong = ", ".join(f"{column} {number}" for column, number in differences(june, seen, columns).items())
        print(f"{name:<27}{right(model, june):>6.0f}%{test[0]:>10}/{test[1]}{live[0]:>12}/{live[1]}    {wrong}".rstrip())
    lost = 100 * sum(row["came"] == "no" for row in seen) / len(seen)
    print(f"\nWithout a model: say that everybody comes, and you are {100 - lost:.0f}% right. Call anybody, and you find {lost:.0f} of 100.")
