import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def event(visit, what, happened, recorded):
    return {"visit": visit, "patient": "P-1", "what": what, "happened": happened, "recorded": recorded}


MISSED = event("V-1", "missed", "2026-03-02 09:15", "2026-04-01 10:00")
LETTER = event("V-1", "letter", "2026-04-03 10:00", "2026-04-03 10:00")
MOVED = event("V-2", "moved", "2026-03-10 11:00", "2026-03-10 11:00")
VISIT = {"visit": "V-2", "patient": "P-1", "clinic": "Harbour Street", "booked": "2026-03-06", "starts": "2026-03-16 10:00", "came": "yes"}


def row(visit, came, **columns):
    return {"visit": visit, "came": came, **columns}


class WhatWeKnew(unittest.TestCase):
    def test_only_what_was_typed_in_before(self):
        events = [MISSED, LETTER, MOVED]
        self.assertEqual(drill.known(events, "2026-03-16 07:00"), [MOVED])
        self.assertEqual(drill.known(events, "2026-04-01 10:00"), [MOVED])
        self.assertEqual(drill.known(events, "2026-04-02 07:00"), [MISSED, MOVED])

    def test_the_other_clock_sees_more(self):
        self.assertEqual(drill.known([MISSED, MOVED], "2026-03-16 07:00", "happened"), [MISSED, MOVED])


class OneRow(unittest.TestCase):
    def test_a_row_from_the_events_you_get(self):
        self.assertEqual(drill.features(VISIT, [MOVED]), {"ahead": "10+", "missed": 0, "moved": 1, "letter": 0})
        self.assertEqual(drill.features({**VISIT, "booked": "2026-03-14"}, []), {"ahead": "0-2", "missed": 0, "moved": 0, "letter": 0})
        self.assertEqual(drill.features({**VISIT, "booked": "2026-03-13"}, [])["ahead"], "3-9")

    def test_missed_is_about_the_patient_but_letter_is_about_the_visit(self):
        self.assertEqual(drill.features(VISIT, [MISSED, LETTER]), {"ahead": "10+", "missed": 1, "moved": 0, "letter": 0})
        self.assertEqual(drill.features(VISIT, [MISSED] * 5)["missed"], 2)


class Checking(unittest.TestCase):
    def test_learn_from_the_past_and_test_on_the_future(self):
        rows = [{"starts": "2026-06-01 08:00"}, {"starts": "2026-05-29 16:45"}, {"starts": "2026-06-02 09:00"}]
        old, new = drill.split(rows, "2026-06-01")
        self.assertEqual((old, new), ([rows[1]], [rows[0], rows[2]]))

    def test_a_column_that_gives_the_answer_away(self):
        rows = [row(i, "no", letter=1, moved=1, rare=0) for i in range(40)] + [row(i, "yes", letter=0, moved=1, rare=0) for i in range(60)]
        rows += [row(i, "no", letter=0, moved=0, rare=1) for i in range(5)]
        self.assertEqual(drill.too_good(rows, ["letter", "moved", "rare"]), ["letter"])

    def test_compare_with_what_the_morning_saw(self):
        learned = [row("V-1", "no", missed=1, letter=1), row("V-2", "yes", missed=1, letter=0), row("V-3", "yes", missed=0, letter=0)]
        seen = [row("V-3", "yes", missed=0, letter=0), row("V-1", "no", missed=0, letter=0), row("V-2", "yes", missed=0, letter=0)]
        self.assertEqual(drill.differences(learned, seen, ["missed", "letter"]), {"missed": 2, "letter": 1})
        self.assertEqual(drill.differences(seen, seen, ["missed", "letter"]), {})


if __name__ == "__main__":
    unittest.main()
