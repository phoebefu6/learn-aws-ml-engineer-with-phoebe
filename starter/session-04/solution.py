"""Session 4 drill: where should the model answer?

requests.csv  one day of questions: who asks, minute, requests (how many in this minute)
users.csv     who asks, may_wait (the longest acceptable wait in seconds), why

There are three ways to run the model:
    batch        a machine starts, answers a whole file, and stops
    serverless   AWS starts something small when a question comes. After a quiet time, the first answer is slow
    always on    one or more machines wait for questions, day and night

The data is constructed. The prices are from AWS's price list for US East, December 2026. Four numbers are assumptions,
because AWS does not publish them. You must measure them for your own model: ANSWER, START, COLD and EACH.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from math import ceil
from pathlib import Path

HERE = Path(__file__).parent
DAYS = 365 / 12              # days in an average month
MACHINE = 0.115              # dollars for one hour of ml.m5.large, for batch and for always on
SERVERLESS = 0.00004         # dollars for one second of a serverless answer with 2 GB
ANSWER = 0.06                # assumption: seconds for one answer
START = 240                  # assumption: seconds until a batch machine is ready
COLD = 8                     # assumption: seconds more for the first serverless answer after a quiet time
QUIET = 10                   # assumption: minutes without a question until serverless goes to sleep
EACH = 60                    # assumption: questions in one second that one machine can answer


def read(name: str) -> list[dict]:
    """Given: one dictionary for each line."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


def clock(minute: str) -> int:
    """Given: '07:30' becomes 450, the minutes since midnight."""
    hours, minutes = minute.split(":")
    return int(hours) * 60 + int(minutes)


def batch(questions: int) -> tuple[float, float]:
    """(seconds until all answers are there, dollars a month) for one run each day.

    The machine needs START seconds, and then ANSWER seconds for each question. You pay for all of it.
    """
    seconds = START + questions * ANSWER
    return seconds, seconds / 3600 * MACHINE * DAYS


def slow_ones(minutes: list[int], quiet: int = QUIET) -> int:
    """How many slow first answers does a day have? `minutes` are the minutes with questions, in order.

    An answer is slow if at least `quiet` minutes before it had no question. From 480 (08:00) to 491, ten minutes had
    none. Every day looks the same. So before the first question of the day comes the last one of yesterday, which is
    minutes[-1] - 1440.
    """
    if not minutes:
        return 0
    return sum(later - earlier - 1 >= quiet for earlier, later in zip([minutes[-1] - 1440, *minutes], minutes))


def serverless(questions: int, slow: int) -> tuple[float, float]:
    """(the longest wait in seconds, dollars a month). You pay for the seconds of the answers.

    The longest wait is ANSWER, plus COLD if there is at least one slow answer. The slow start is free here: AWS says
    that you pay for the time to process requests, but look at your own bill.
    """
    return ANSWER + (COLD if slow else 0), questions * ANSWER * SERVERLESS * DAYS


def machines(busiest: list[int], each: float = EACH, full: float = 0.7, least: int = 2) -> list[int]:
    """How many machines each hour needs. `busiest` has the questions per second in the busiest minute of each hour.

    Plan a machine only `full` (70%) full, so that there is room when more questions come. Never go under `least`
    machines, so that one can fail.
    """
    return [max(least, ceil(second / (each * full))) for second in busiest]


def choose(options: list[dict], may_wait: float, small: float = 1.0) -> str:
    """The way to run the model. Each option has "name", "wait" and "month". The first in the list is the least work.

    Only options with a wait of at most `may_wait` are possible. Of those, take the first one that costs at most
    `small` dollars more than the cheapest. If none is possible, return "nothing fits".
    """
    possible = [option for option in options if option["wait"] <= may_wait]
    if not possible:
        return "nothing fits"
    cheapest = min(option["month"] for option in possible)
    return next(option["name"] for option in possible if option["month"] <= cheapest + small)


# ---- given: the report ----
if __name__ == "__main__":
    day = defaultdict(dict)
    for line in read("requests.csv"):
        day[line["who"]][clock(line["minute"])] = int(line["requests"])
    print(f"{'':<17}{'questions':>10}{'may wait':>10}   {'batch':>16}{'serverless':>17}{'always on':>17}")
    print(f"{'':<17}{'a day':>10}{'':>10}   " + f"{'wait':>8}{'month':>8}" + f"{'wait':>9}{'month':>8}" * 2)
    for user in read("users.csv"):
        minutes, may_wait = day[user["who"]], float(user["may_wait"])
        total, slow = sum(minutes.values()), slow_ones(sorted(minutes))
        busiest = [max((n for m, n in minutes.items() if m // 60 == hour), default=0) / 60 for hour in range(24)]
        plan = machines(busiest)
        options = [dict(zip(("name", "wait", "month"), row)) for row in [
            ("batch", *batch(total)), ("serverless", *serverless(total, slow)), ("always on", ANSWER, sum(plan) * MACHINE * DAYS)]]
        print(f"{user['who']:<17}{total:>10,}{may_wait:>8g} s   " + "".join(f"{o['wait']:>{7 if i == 0 else 8},.{0 if o['wait'] > 60 else 1}f}s{'$' + format(o['month'], ',.2f'):>8}" for i, o in enumerate(options)))
        print(f"{'':<17}slow first answers: {slow}. Machines in the 24 hours: {min(plan)} to {max(plan)}")
        print(f"{'':<17}-> {choose(options, may_wait)}")
    print(f"\nWith {max(plan)} machines all day and night, the partner website costs ${max(plan) * 24 * MACHINE * DAYS:,.2f} a month.")
