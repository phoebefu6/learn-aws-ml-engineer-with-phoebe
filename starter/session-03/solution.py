"""Session 3 drill: may this model go live?

scores.csv  60 workdays of visits: visit, clinic, day, came (yes or no), v6, v7, v8
            v6 is the score of the model that is live now. v7 and v8 are two new versions. A higher score means that
            the model thinks: this patient will not come. No version has seen these visits before.

Every morning, reception calls the five patients with the highest scores, from all clinics together.
A new version goes live only if your check says so.

The data is constructed.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from math import comb
from pathlib import Path

HERE = Path(__file__).parent


def read(name: str) -> list[dict]:
    """Given: one dictionary for each line. The scores are numbers."""
    with (HERE / name).open() as file:
        return [{key: float(value) if key[0] == "v" and key[1:].isdigit() else value for key, value in row.items()} for row in csv.DictReader(file)]


def on_list(rows: list[dict], version: str, calls: int = 5) -> set[str]:
    """The visits that this version puts on the morning lists: for each day, the `calls` visits with the highest score."""
    days = defaultdict(list)
    for row in rows:
        days[row["day"]].append(row)
    return {row["visit"] for day in days.values() for row in sorted(day, key=lambda row: -row[version])[:calls]}


def only_one(rows: list[dict], old: set[str], new: set[str]) -> tuple[int, int]:
    """Look only at patients who did not come (row["came"] is "no"). Where do the two versions differ?

    (how many only the old list had, how many only the new list had)
    """
    missed = {row["visit"] for row in rows if row["came"] == "no"}
    return len(missed & old - new), len(missed & new - old)


def luck(lost: int, won: int) -> float:
    """If both versions were equally good, each difference would be like a coin: lost or won.

    How often would a fair coin give `lost` or more on the bad side, in lost + won throws? comb(n, k) counts the ways to
    get k in n throws, and there are 2 ** n results in all. Example: luck(3, 0) is 1/8.
    """
    throws = lost + won
    return sum(comb(throws, k) for k in range(lost, throws + 1)) / 2 ** throws


def verdict(lost: int, won: int, least: int = 20, limit: float = 0.05) -> str:
    """One word for one group of patients:

    "worse"    it lost more than it won, and luck(lost, won) is under `limit`
    "too few"  not worse, but there are fewer than `least` differences, so you cannot know
    "ok"       everything else
    """
    if lost > won and luck(lost, won) < limit:
        return "worse"
    return "too few" if lost + won < least else "ok"


def decide(verdicts: dict[str, str]) -> str:
    """What to write into the model registry. `verdicts` has one word for "all" and one for each clinic.

    "Rejected"               if any group is worse
    "PendingManualApproval"  if no group is worse, but one has too few differences. A person decides
    "Approved"               if every group is ok
    """
    words = set(verdicts.values())
    return "Rejected" if "worse" in words else "PendingManualApproval" if "too few" in words else "Approved"


# ---- given: the report ----
if __name__ == "__main__":
    rows = read("scores.csv")
    old = on_list(rows, "v6")
    for version in ("v7", "v8"):
        new, verdicts = on_list(rows, version), {}
        print(f"{version} against v6{'missed':>18}{'v6 found':>10}{version + ' found':>10}{'lost':>6}{'won':>5}{'by luck':>9}  verdict")
        for group in ["all", *sorted({row["clinic"] for row in rows})]:
            mine = [row for row in rows if group in ("all", row["clinic"])]
            missed = {row["visit"] for row in mine if row["came"] == "no"}
            lost, won = only_one(mine, old, new)
            verdicts[group] = verdict(lost, won)
            print(f"  {group:<17}{len(missed):>12}{len(missed & old):>10}{len(missed & new):>10}{lost:>6}{won:>5}{100 * luck(lost, won):>8.1f}%  {verdicts[group]}")
        print(f"  registry: {decide(verdicts)}\n")
