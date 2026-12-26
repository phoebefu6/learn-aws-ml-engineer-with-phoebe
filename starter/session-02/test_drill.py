import importlib
import json
import os
import tempfile
import unittest
from pathlib import Path

drill = importlib.import_module(os.environ.get("DRILL", "drill"))
ROWS = [{"ahead": a, "missed": str(m), "moved": "0", "came": "no" if m else "yes"} for a in ("0-2", "10+") for m in (0, 1) for _ in range(9)]


class Folder(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.folder = Path(self.box.name)

    def tearDown(self):
        self.box.cleanup()


class Saving(Folder):
    def test_the_newest_state_comes_back(self):
        self.assertIsNone(drill.load(self.folder))
        for minute in (5, 10, 100):
            drill.save(self.folder, {"minute": minute, "weights": {"always": 0.5}})
        self.assertEqual(drill.load(self.folder), {"minute": 100, "weights": {"always": 0.5}})
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["minute-005.json", "minute-010.json", "minute-100.json"])

    def test_a_broken_file_is_skipped(self):
        drill.save(self.folder, {"minute": 5, "weights": {}})
        (self.folder / "minute-010.json").write_text('{"minute": 10, "wei')
        (self.folder / "minute-015.part").write_text('{"minute": 15}')
        self.assertEqual(drill.load(self.folder)["minute"], 5)


class Training(Folder):
    def test_it_works_for_all_minutes_and_saves(self):
        machine = drill.Machine()
        weights = drill.train(ROWS, self.folder, machine, minutes=12, every=5)
        self.assertEqual(machine.worked, 12)
        self.assertGreater(weights["missed=1"], weights["missed=0"])
        self.assertEqual(sorted(p.name for p in self.folder.glob("*.json")), ["minute-005.json", "minute-010.json"])
        self.assertEqual(json.loads((self.folder / "minute-010.json").read_text())["minute"], 10)

    def test_the_same_model_after_an_interruption(self):
        with tempfile.TemporaryDirectory() as other:
            whole = drill.train(ROWS, Path(other), drill.Machine(), minutes=30, every=5)
        for lives in (13, 9):
            with self.assertRaises(drill.TakenBack):
                drill.train(ROWS, self.folder, drill.Machine(lives), minutes=30, every=5)
        last = drill.Machine()
        self.assertEqual(drill.train(ROWS, self.folder, last, minutes=30, every=5), whole)
        self.assertEqual(last.worked, 15)


class Money(unittest.TestCase):
    def test_saved_in_percent(self):
        self.assertAlmostEqual(drill.saved({"TrainingTimeInSeconds": 500, "BillableTimeInSeconds": 100}), 80)
        self.assertAlmostEqual(drill.saved({"TrainingTimeInSeconds": 300, "BillableTimeInSeconds": 300}), 0)

    def test_stop_a_weak_attempt(self):
        earlier = [[0.6, 0.4, 0.2], [0.6, 0.5, 0.4], [0.7, 0.7, 0.7]]
        self.assertEqual(drill.stops_at([0.6, 0.56, 0.3], earlier, first=1), 2)
        self.assertIsNone(drill.stops_at([0.6, 0.5, 0.45], earlier, first=1))
        self.assertIsNone(drill.stops_at([0.6, 0.56, 0.3], earlier, first=3))

    def test_the_first_attempt_and_a_short_one(self):
        self.assertIsNone(drill.stops_at([0.9, 0.9], [], first=1))
        self.assertIsNone(drill.stops_at([0.7, 0.7, 0.69], [[0.7, 0.7]], first=1))
        self.assertEqual(drill.stops_at([0.7, 0.7, 0.71], [[0.7, 0.7]], first=1), 3)


if __name__ == "__main__":
    unittest.main()
