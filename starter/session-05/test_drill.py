import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def people(reception, away, came, promise=0.5):
    return [{"reception": reception, "came": "no" if i < away else "yes", "promise": promise} for i in range(away + came)]


class Results(unittest.TestCase):
    def test_wait_until_the_result_is_there(self):
        rows = [{"visit": "A", "recorded": "2026-06-30"}, {"visit": "B", "recorded": "2026-07-01"}, {"visit": "C", "recorded": "2026-03-02"}]
        self.assertEqual([row["visit"] for row in drill.arrived(rows, "2026-07-01")], ["A", "C"])

    def test_the_share_who_stayed_away(self):
        self.assertAlmostEqual(drill.away(people("called", 1, 3)), 0.25)
        self.assertEqual(drill.away([]), 0)


class Month(unittest.TestCase):
    def test_the_calls_work(self):
        self.assertEqual(drill.verdict(people("called", 80, 320) + people("left alone", 52, 48)), "calls work")
        self.assertEqual(drill.verdict(people("called", 210, 190) + people("left alone", 52, 48)), "no effect")

    def test_a_real_fault(self):
        self.assertEqual(drill.verdict(people("called", 40, 360) + people("left alone", 25, 75)), "fault")
        self.assertEqual(drill.verdict(people("called", 40, 360) + people("left alone", 5, 15)), "too few")

    def test_a_column_that_changed(self):
        before = [{"missed": value} for value in "0012"]
        self.assertAlmostEqual(drill.changed(before, [{"missed": "0"}] * 3, "missed"), 0.5)
        self.assertAlmostEqual(drill.changed(before, before * 2, "missed"), 0)
        self.assertAlmostEqual(drill.changed(before, [{"missed": "9"}], "missed"), 1)


class NextTraining(unittest.TestCase):
    def test_called_patients_are_left_out(self):
        rows = people("called", 2, 6) + people("left alone", 1, 1) + people("not on the list", 1, 4)
        chosen = drill.next_rows(rows)
        self.assertEqual({row["reception"] for row, _ in chosen}, {"left alone", "not on the list"})
        self.assertEqual(len(chosen), 7)

    def test_the_others_speak_for_the_whole_list(self):
        rows = people("called", 2, 6) + people("left alone", 1, 1) + people("not on the list", 1, 4)
        weights = [(row["reception"], weight) for row, weight in drill.next_rows(rows)]
        self.assertEqual(weights, [("left alone", 5)] * 2 + [("not on the list", 1)] * 5)


if __name__ == "__main__":
    unittest.main()
