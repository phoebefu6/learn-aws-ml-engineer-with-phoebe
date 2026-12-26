"""Session 2 drill: train on a machine that AWS can take back.

rows.csv      the honest rows of session 1: visit, day, ahead, missed, moved, came
attempts.csv  twelve attempts with other settings: attempt, minute, error (lower is better)

The training takes 60 minutes. Here, one minute is one small round of learning, so it runs in a second.
After 43 minutes, AWS takes the machine back. Later it gives you a new one, and your program starts again from the top.
Only the folder with the saved files is still there.

The data is constructed.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import random
import tempfile
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).parent
SEED = 7
MINUTES = 60


class TakenBack(Exception):
    """AWS needs the machine for somebody else."""


class Machine:
    """Given: a spare machine. It works for `minutes`, and then AWS takes it back. None means never."""

    def __init__(self, minutes: int | None = None):
        self.left, self.worked = minutes, 0

    def work(self) -> None:
        if self.left is not None and self.worked == self.left:
            raise TakenBack
        self.worked += 1


def read(name: str) -> list[dict]:
    """Given: one dictionary for each line."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


def one_minute(weights: dict, rows: list[dict], luck: random.Random) -> None:
    """Given: one round of learning. It picks 200 rows by chance and changes the weights a little."""
    for row in luck.choices(rows, k=200):
        parts = ["always"] + [f"{column}={row[column]}" for column in ("ahead", "missed", "moved")]
        guess = 1 / (1 + math.exp(-sum(weights.get(part, 0.0) for part in parts)))
        for part in parts:
            weights[part] = weights.get(part, 0.0) + 0.03 * ((row["came"] == "no") - guess)


def luck_out(luck: random.Random) -> list:
    """Given: where the random numbers are now, as something that JSON can save."""
    version, numbers, rest = luck.getstate()
    return [version, list(numbers), rest]


def luck_in(luck: random.Random, saved: list) -> None:
    """Given: put the random numbers back to a saved place."""
    luck.setstate((saved[0], tuple(saved[1]), saved[2]))


def save(folder: Path, state: dict) -> None:
    """Save `state` as JSON in folder/minute-NNN.json, for example minute-040.json. state["minute"] is the number.

    The machine can disappear while you write. So write to a file with another ending first (.part), and give it
    the right name only when it is complete. os.replace(old, new) does this in one step.
    """
    part = folder / f"minute-{state['minute']:03d}.part"
    part.write_text(json.dumps(state))
    os.replace(part, part.with_suffix(".json"))


def load(folder: Path) -> dict | None:
    """The newest state that you can read, or None. Skip a minute-*.json file that is broken, and use the one before.

    json.loads raises ValueError if the text is broken.
    """
    for path in sorted(folder.glob("minute-*.json"), reverse=True):
        try:
            return json.loads(path.read_text())
        except ValueError:
            continue
    return None


def train(rows: list[dict], folder: Path, machine: Machine, minutes: int = MINUTES, every: int = 5) -> dict:
    """Train until `minutes`, and return the weights. If the folder has a saved state, continue from there.

    For each minute that is still missing: call machine.work(), then one_minute(weights, rows, luck). Save after every
    `every` minutes. machine.work() can raise TakenBack. Do not catch it: a real machine is simply gone.

    A state has three things: "minute", "weights" and "luck" (use luck_out and luck_in). A new training starts with
    minute 0, no weights and random.Random(SEED).
    """
    luck = random.Random(SEED)
    state = load(folder) or {"minute": 0, "weights": {}, "luck": luck_out(luck)}
    weights = state["weights"]
    luck_in(luck, state["luck"])
    for minute in range(state["minute"] + 1, minutes + 1):
        machine.work()
        one_minute(weights, rows, luck)
        if minute % every == 0:
            save(folder, {"minute": minute, "weights": weights, "luck": luck_out(luck)})
    return weights


def saved(job: dict) -> float:
    """What a spare machine saved, in percent. `job` is what AWS tells you about a finished job.

    AWS's own formula: (1 - BillableTimeInSeconds / TrainingTimeInSeconds) x 100
    """
    return (1 - job["BillableTimeInSeconds"] / job["TrainingTimeInSeconds"]) * 100


def stops_at(errors: list[float], earlier: list[list[float]], first: int = 5) -> int | None:
    """The minute in which to give up this attempt, or None. Lower errors are better.

    This is SageMaker's rule. From minute `first` on (this limit is ours), after each minute: take the average of each earlier attempt from its first minute until
    this one. Take the median of these averages. If the error of this attempt is now worse than the median, stop.
    An earlier attempt that was stopped has fewer minutes: use the ones it has. The first attempt has nothing to
    compare with, so it never stops.
    """
    for minute, error in enumerate(errors, 1):
        if minute >= first and earlier and error > median(mean(other[:minute]) for other in earlier):
            return minute
    return None


# ---- given: the report ----
def name(weights: dict) -> str:
    """A short fingerprint. Two models with the same fingerprint are the same model."""
    return hashlib.sha256(json.dumps(weights, sort_keys=True).encode()).hexdigest()[:8]


def found(weights: dict, rows: list[dict]) -> int:
    """June: five calls on each of 20 mornings. How many of these 100 patients would really not come?"""
    days = defaultdict(list)
    for row in rows:
        days[row["day"]].append(row)
    score = lambda row: sum(weights.get(f"{column}={row[column]}", 0.0) for column in ("ahead", "missed", "moved"))
    return sum(row["came"] == "no" for day in days.values() for row in sorted(day, key=lambda r: (-score(r), r["visit"]))[:5])


def interrupted(rows: list[dict], forget: str = "") -> tuple[dict, int]:
    """The machine is gone after 43 minutes. Then a second machine finishes the work. (weights, minutes worked)"""
    with tempfile.TemporaryDirectory() as box:
        folder, first, second = Path(box), Machine(43), Machine()
        try:
            train(rows, folder, first)
        except TakenBack:
            pass
        if forget:
            for path in folder.glob("*.json"):
                state = json.loads(path.read_text())
                state.update({"luck": {"luck": luck_out(random.Random(SEED))}, "all": {"minute": 0, "weights": {}, "luck": luck_out(random.Random(SEED))}}[forget])
                path.write_text(json.dumps(state))
        return train(rows, folder, second), first.worked + second.worked


if __name__ == "__main__":
    rows = read("rows.csv")
    old, june = [row for row in rows if row["day"] < "2026-06-01"], [row for row in rows if row["day"] >= "2026-06-01"]
    with tempfile.TemporaryDirectory() as box:
        machine = Machine()
        whole = train(old, Path(box), machine)
    print(f"{'the machine is taken back in minute 43':<42}{'minutes':>8}{'model':>11}{'found/calls':>13}")
    print(f"{'it never happens':<42}{machine.worked:>8}{name(whole):>11}{found(whole, june):>9}/100")
    for text, forget in [("start again from the beginning", "all"), ("continue, but the random numbers restart", "luck"), ("continue from everything you saved", "")]:
        weights, worked = interrupted(old, forget)
        print(f"{text:<42}{worked:>8}{name(weights):>11}{found(weights, june):>9}/100")

    curves = defaultdict(list)
    for line in read("attempts.csv"):
        curves[int(line["attempt"])].append(float(line["error"]))
    kept, stopped = [], {}
    for attempt, errors in curves.items():
        stop = stops_at(errors, kept)
        kept.append(errors[:stop])
        if stop:
            stopped[attempt] = stop
    best = min(curves, key=lambda a: curves[a][-1])
    left = min((a for a in curves if a not in stopped), key=lambda a: curves[a][-1])
    print(f"\ntwelve attempts of 40 minutes: {sum(map(len, curves.values()))} minutes. With the rule: {sum(map(len, kept))}")
    print("stopped early:", ", ".join(f"{a} (minute {m})" for a, m in stopped.items()))
    print(f"best with the rule: attempt {left}, error {curves[left][-1]:.3f}. Best of all: attempt {best}, error {curves[best][-1]:.3f}")

    job = {"TrainingTimeInSeconds": 3600, "BillableTimeInSeconds": 1260}
    print(f"\ninvented bill: worked {job['TrainingTimeInSeconds']} s, paid for {job['BillableTimeInSeconds']} s. Saved: {saved(job):.0f}%")
