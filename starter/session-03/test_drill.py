import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def visit(name, day, came, **scores):
    return {"visit": name, "day": day, "came": came, **scores}


ROWS = [visit("A", "1", "no", v1=0.9, v2=0.1), visit("B", "1", "yes", v1=0.8, v2=0.9), visit("C", "1", "no", v1=0.1, v2=0.8),
        visit("D", "2", "no", v1=0.2, v2=0.3), visit("E", "2", "yes", v1=0.1, v2=0.2)]


class TwoLists(unittest.TestCase):
    def test_the_highest_scores_of_each_day(self):
        self.assertEqual(drill.on_list(ROWS, "v1", 2), {"A", "B", "D", "E"})
        self.assertEqual(drill.on_list(ROWS, "v2", 1), {"B", "D"})

    def test_only_patients_who_did_not_come_count(self):
        self.assertEqual(drill.only_one(ROWS, {"A", "B", "D"}, {"C", "D", "E"}), (1, 1))
        self.assertEqual(drill.only_one(ROWS, {"A", "B", "C"}, {"B"}), (2, 0))


class Luck(unittest.TestCase):
    def test_a_fair_coin(self):
        self.assertAlmostEqual(drill.luck(3, 0), 1 / 8)
        self.assertAlmostEqual(drill.luck(2, 1), 4 / 8)
        self.assertAlmostEqual(drill.luck(0, 5), 1)
        self.assertAlmostEqual(drill.luck(0, 0), 1)

    def test_the_same_share_with_more_patients(self):
        self.assertGreater(drill.luck(6, 3), 0.2)
        self.assertLess(drill.luck(60, 30), 0.01)


class Decision(unittest.TestCase):
    def test_three_words(self):
        self.assertEqual(drill.verdict(30, 10), "worse")
        self.assertEqual(drill.verdict(12, 10), "ok")
        self.assertEqual(drill.verdict(5, 25), "ok")
        self.assertEqual(drill.verdict(2, 4), "too few")

    def test_worse_wins_also_in_a_small_group(self):
        self.assertEqual(drill.verdict(9, 0), "worse")

    def test_what_the_registry_gets(self):
        self.assertEqual(drill.decide({"all": "ok", "Mill Lane": "ok"}), "Approved")
        self.assertEqual(drill.decide({"all": "ok", "Orchard Road": "too few"}), "PendingManualApproval")
        self.assertEqual(drill.decide({"all": "ok", "Orchard Road": "too few", "Harbour Street": "worse"}), "Rejected")


if __name__ == "__main__":
    unittest.main()
