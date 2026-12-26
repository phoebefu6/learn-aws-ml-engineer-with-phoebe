"""Session 5 drill: the model looks wrong because it works.

mornings.csv  six months of visits: visit, day, clinic, ahead, missed, promise, reception, came, recorded
              promise    what the model said that morning: 0.58 means that 58 of 100 such patients stay away
              reception  "called", "left alone" or "not on the list"
              recorded   the day when the result was typed in. Harbour Street types in its results once a month
july.csv      the visits of July, if nobody had been called. You never have this in real life

Every morning, 15 patients are on the list. Reception calls 12 of them. Chance picks the other 3, and they are left alone.
They still get the usual text message.

The data is constructed.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from math import sqrt
from pathlib import Path

HERE = Path(__file__).parent
COLUMNS = ["ahead", "missed"]


def read(name: str) -> list[dict]:
    """Given: one dictionary for each line. The promise is a number."""
    with (HERE / name).open() as file:
        return [{key: float(value) if key == "promise" else value for key, value in row.items()} for row in csv.DictReader(file)]


def arrived(rows: list[dict], today: str) -> list[dict]:
    """The rows whose result was typed in before `today`. For all others, "yes" only means: nobody wrote anything yet."""
    return [row for row in rows if row["recorded"] < today]


def away(rows: list[dict]) -> float:
    """The share of patients who did not come (row["came"] is "no"), from 0 to 1. Without rows, it is 0."""
    return sum(row["came"] == "no" for row in rows) / len(rows) if rows else 0.0


def verdict(rows: list[dict], least: int = 50) -> str:
    """What happened in this month? Look at the patients on the list.

    Compare the patients who were left alone with what the model promised for them (the average of row["promise"]).
    "too few"      fewer than `least` patients were left alone
    "fault"        the share who stayed away is far from the promise: more than two standard errors.
                   One standard error is sqrt(p * (1 - p) / n), where p is the average promise and n is the number
    "calls work"   the promise was right, and called patients stayed away less often than patients left alone
    "no effect"    the promise was right, but the calls changed nothing
    """
    alone = [row for row in rows if row["reception"] == "left alone"]
    called = [row for row in rows if row["reception"] == "called"]
    if len(alone) < least:
        return "too few"
    p = sum(row["promise"] for row in alone) / len(alone)
    if abs(away(alone) - p) > 2 * sqrt(p * (1 - p) / len(alone)):
        return "fault"
    return "calls work" if away(called) < away(alone) else "no effect"


def changed(before: list[dict], now: list[dict], column: str) -> float:
    """How much did this column change? For each value, compare its share in both lists.

    Add up the differences without their sign, and divide by 2. 0 means the same, 1 means completely different.
    """
    share = lambda rows, value: sum(row[column] == value for row in rows) / len(rows)
    values = {row[column] for row in before + now}
    return sum(abs(share(before, value) - share(now, value)) for value in values) / 2


def next_rows(rows: list[dict]) -> list[tuple[dict, float]]:
    """The rows for the next training, each with a weight: (row, weight).

    Leave out the called patients, because the call changed the result. The patients who were left alone must now speak
    for everybody on the list. So each of them counts for (called + left alone) / left alone rows. A patient who was
    not on the list counts once.
    """
    called = sum(row["reception"] == "called" for row in rows)
    alone = sum(row["reception"] == "left alone" for row in rows)
    return [(row, (called + alone) / alone if row["reception"] == "left alone" else 1.0) for row in rows if row["reception"] != "called"]


# ---- given: a small model, and the report ----
def learn(weighted: list[tuple[dict, float]]):
    """The model of session 1: the share of earlier patients with the same values who stayed away. Now with weights."""
    groups, average = defaultdict(lambda: [0.0, 0.0]), [0.0, 0.0]
    for row, weight in weighted:
        for box in (groups[tuple(row[c] for c in COLUMNS)], average):
            box[0] += weight * (row["came"] == "no")
            box[1] += weight
    return lambda row: (groups[tuple(row[c] for c in COLUMNS)][0] + 10 * average[0] / average[1]) / (groups[tuple(row[c] for c in COLUMNS)][1] + 10)


def july_list(score, rows: list[dict], calls: int = 15) -> tuple[int, int]:
    """(patients on the lists of July who would stay away, patients on the lists)"""
    days = defaultdict(list)
    for row in rows:
        days[row["day"]].append(row)
    picked = [row for day in days.values() for row in sorted(day, key=lambda r: (-score(r), r["visit"]))[:calls]]
    return sum(row["came"] == "no" for row in picked), len(picked)


if __name__ == "__main__":
    rows, july = read("mornings.csv"), read("july.csv")
    months = defaultdict(list)
    for row in rows:
        months[row["day"][:7]].append(row)
    print(f"{'on the list':<13}{'promise':>8}{'called':>9}{'left alone':>12}   verdict       missed: changed")
    for month, mine in months.items():
        on_list = [row for row in mine if row["reception"] != "not on the list"]
        share = {word: away([row for row in on_list if row["reception"] == word]) for word in ("called", "left alone")}
        promise = sum(row["promise"] for row in on_list) / len(on_list)
        print(f"{month:<13}{100 * promise:>7.0f}%{100 * share['called']:>8.0f}%{100 * share['left alone']:>11.0f}%   {verdict(on_list):<14}{changed(months['2026-01'], mine, 'missed'):>8.2f}")

    today = "2026-07-01"
    late = len(rows) - len(arrived(rows, today))
    print(f"\non {today}, {late} results are not typed in yet")
    good = [row for row in arrived(rows, today) if row["day"] < "2026-06-01"]
    everything = learn([(row, 1.0) for row in rows])
    no_fault = learn([(row, 1.0) for row in good])
    chosen = learn(next_rows(good))
    print(f"\n{'the next model learns from':<44}{'July, stays away/on the list':>29}{'10+ days, missed 2+':>21}")
    worst = {"ahead": "10+", "missed": "2+"}
    for text, score in [("all rows", everything), ("all rows without the fault of June", no_fault), ("without June and without called patients", chosen)]:
        hit, size = july_list(score, july)
        print(f"{text:<44}{hit:>25}/{size}{100 * score(worst):>20.0f}%")
    hit, size = july_list(lambda row: 0, july)
    print(f"{'(no model: anybody)':<44}{hit:>25}/{size}")
