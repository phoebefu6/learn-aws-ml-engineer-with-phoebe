"""Makes the data for the lab. Everything is invented. python3 make_data.py

data/train.csv, data/check.csv   for SageMaker: no first line with names, and the answer (1 = stayed away) comes first
data/monday.csv                  a morning list: visit, then the same three columns, no answer
data/tuesday.csv                 the next morning. New software also counts visits that the patient moved as missed
"""
import csv
import random
from pathlib import Path

COLUMNS = ["days_ahead", "missed_before", "moved"]


def patient(r: random.Random, broken: bool = False) -> tuple[list[int], bool]:
    ahead, missed, moved = r.randint(0, 35), min(6, int(r.expovariate(1.1))), int(r.random() < .15)
    chance = min(.9, .03 + .006 * ahead + .10 * missed + .08 * moved)
    seen = min(6, missed + r.randint(1, 4)) if broken and r.random() < .5 else missed
    return [ahead, seen, moved], r.random() < chance


def main() -> None:
    r, here = random.Random(11), Path(__file__).parent / "data"
    here.mkdir(exist_ok=True)

    def write(name: str, rows: list) -> None:
        with (here / name).open("w", newline="") as file:
            csv.writer(file, lineterminator="\n").writerows(rows)

    for name, size in [("train.csv", 6000), ("check.csv", 1500)]:
        write(name, [[int(away), *row] for row, away in (patient(r) for _ in range(size))])
    for name, broken in [("monday.csv", False), ("tuesday.csv", True)]:
        write(name, [[f"{name[:3].upper()}-{i:03d}", *patient(r, broken)[0]] for i in range(1, 201)])
    print("wrote train.csv, check.csv, monday.csv and tuesday.csv in", here)


if __name__ == "__main__":
    main()
