"""Session 6 live build: sort 400 patient messages into five groups, and prove that it works.

messages.csv     id, text, group (book, move, cancel, medicine or question), urgent (yes or no)
large_model.csv  id, group, tokens_in, tokens_out: the answers of a large model for the same messages
                 These answers are invented for this drill. They stand for a real test that you would do yourself
brief.md, message-2.md and message-3.md: what the customer says, at minute 0, 20 and 40

The data is constructed. No real patient wrote these messages, and nothing here is medical advice.

Fill in the functions that raise NotImplementedError. Then run:
    python3 -m unittest -v
    python3 drill.py
    python3 drill.py "can I come on Friday instead?"
Brackenhall Clinics is a constructed example.
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter, defaultdict
from math import exp, log
from pathlib import Path

HERE = Path(__file__).parent
GROUPS = ["book", "move", "cancel", "medicine", "question"]
DAYS = {"monday", "tuesday", "wednesday", "thursday", "friday"}
MONTHS = {"january", "february", "march"}
# From the head nurse, in message-2.md. The nurse owns this list. You do not.
URGENT = ["chest pain", "cannot breathe", "bleeding a lot", "too many tablets", "numb", "want to live"]


def read(name: str) -> list[dict]:
    """Given: one dictionary for each line."""
    with (HERE / name).open() as file:
        return list(csv.DictReader(file))


def words(text: str) -> list[str]:
    """Given: small letters, without signs. Each number becomes "0", each weekday "day" and each month "month"."""
    found = re.findall(r"[a-z']+|\d+", text.lower())
    return ["0" if w.isdigit() else "day" if w in DAYS else "month" if w in MONTHS else w for w in found]


def split(rows: list[dict], every: int = 4) -> tuple[list[dict], list[dict]]:
    """(messages to learn from, messages for the test).

    Many patients click the same ready sentence, and only the date is different. For words(), these messages are the
    same. If copies are on both sides, the test only asks what the model has already seen. So keep only the first
    of each. Then number them 1, 2, 3 ... Number 4, 8, 12 ... are for the test.
    """
    different = {}
    for row in rows:
        different.setdefault(tuple(words(row["text"])), row)
    kept = list(different.values())
    return [row for i, row in enumerate(kept, 1) if i % every], [row for i, row in enumerate(kept, 1) if i % every == 0]


def learn(rows: list[dict]) -> dict[str, Counter]:
    """The model: for each group, how many messages have this word? A word counts once for each message."""
    model = {group: Counter() for group in GROUPS}
    for row in rows:
        model[row["group"]].update(set(words(row["text"])))
        model[row["group"]]["(messages)"] += 1
    return model


def sort_message(model: dict[str, Counter], text: str) -> tuple[str, float]:
    """(the best group, how sure from 0 to 1).

    Points of a group: log(its messages), and for each different word of the text
        log((messages of this group with the word + 0.5) / (messages of this group + 1))
    How sure: exp(points of the best group), divided by the sum of exp(points) of all groups.
    """
    points = {}
    for group, count in model.items():
        total = count["(messages)"]
        points[group] = log(total or 0.5) + sum(log((count[word] + 0.5) / (total + 1)) for word in set(words(text)))
    best = max(points, key=points.get)
    return best, 1 / sum(exp(value - points[best]) for value in points.values())


def route(model: dict[str, Counter], text: str, sure: float = 0.6) -> str:
    """Where this message goes: "urgent", "a person" or one of the five groups.

    "urgent" if the text contains one of the URGENT words, in small or large letters. This comes first, always.
    "a person" if the model is less sure than `sure`. If not, the group of the model.
    """
    if any(word in text.lower() for word in URGENT):
        return "urgent"
    group, how_sure = sort_message(model, text)
    return group if how_sure >= sure else "a person"


def results(rows: list[dict], answers: list[str]) -> dict[str, tuple[int, int]]:
    """For each group: (how many messages were sorted correctly, how many messages this group has).

    answers[0] belongs to rows[0], and so on. A group without messages is not in the result.
    """
    size, right = Counter(row["group"] for row in rows), Counter()
    for row, answer in zip(rows, answers):
        right[row["group"]] += answer == row["group"]
    return {group: (right[group], size[group]) for group in GROUPS if size[group]}


# ---- given: the report ----
def show(name: str, table: dict) -> str:
    good, all_of_them = (sum(pair[i] for pair in table.values()) for i in (0, 1))
    return f"{name:<33}{good:>4}/{all_of_them:<4}{100 * good / all_of_them:>4.0f}%   " + "  ".join(f"{group} {a}/{b}" for group, (a, b) in table.items())


if __name__ == "__main__":
    rows = read("messages.csv")
    old, test = split(rows)
    model = learn(old)
    if sys.argv[1:]:
        text = " ".join(sys.argv[1:])
        print(f"{route(model, text)}   (model: {sort_message(model, text)[0]}, sure: {100 * sort_message(model, text)[1]:.0f}%)")
        sys.exit()
    mixed = [row for i, row in enumerate(rows, 1) if i % 4]
    easy = learn(mixed)
    quarter = rows[3::4]
    print(f"{len(rows)} messages, {len(old) + len(test)} different ones: {len(old)} to learn from, {len(test)} for the test\n")
    print("copies on both sides")
    print(show("  small model", results(quarter, [sort_message(easy, row["text"])[0] for row in quarter])))
    print("each message only once")
    print(show("  small model", results(test, [sort_message(model, row["text"])[0] for row in test])))
    big = {row["id"]: row for row in read("large_model.csv")}
    print(show("  large model (invented)", results(test, [big[row["id"]]["group"] for row in test])))
    print(show("  always the most common group", results(test, [Counter(r["group"] for r in old).most_common(1)[0][0]] * len(test))))

    where = [route(model, row["text"]) for row in test]
    sorted_ones = [(row, place) for row, place in zip(test, where) if place in GROUPS]
    print(f"\nin the test: {len(sorted_ones)} sorted, {sum(r['group'] == p for r, p in sorted_ones)} of them right. {where.count('a person')} to a person, {where.count('urgent')} urgent")
    urgent = [row for row in rows if row["urgent"] == "yes"]
    missed = [row["text"] for row in urgent if route(model, row["text"]) != "urgent"]
    print(f"urgent messages in the whole file: {len(urgent)}. Not found: {len(missed)}")
    for text in missed:
        print(f"  {text}")
    tokens = [(int(row["tokens_in"]), int(row["tokens_out"])) for row in big.values()]
    each = sum(a * 0.035 + b * 0.14 for a, b in tokens) / len(tokens) / 1e6
    print(f"\nlarge model, 300 messages a day: ${each * 300 * 365 / 12:.2f} a month")
