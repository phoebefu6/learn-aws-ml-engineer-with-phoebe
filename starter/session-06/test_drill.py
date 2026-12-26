import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def message(text, group="book"):
    return {"text": text, "group": group}


SMALL = [message("please cancel my visit", "cancel"), message("cancel it", "cancel"), message("more tablets please", "medicine"), message("tablets tablets again", "medicine")]


class Split(unittest.TestCase):
    def test_each_different_message_once(self):
        rows = [message(t) for t in ("one", "two", "three", "Visit on Monday 3 March", "five", "visit on Friday 21 January", "one")]
        old, test = drill.split(rows)
        self.assertEqual([row["text"] for row in test], ["Visit on Monday 3 March"])
        self.assertEqual([row["text"] for row in old], ["one", "two", "three", "five"])


class Model(unittest.TestCase):
    def test_count_each_word_once_in_a_message(self):
        model = drill.learn(SMALL)
        self.assertEqual(set(model), set(drill.GROUPS))
        self.assertEqual((model["medicine"]["tablets"], model["medicine"]["(messages)"]), (2, 2))
        self.assertEqual((model["cancel"]["cancel"], model["cancel"]["please"], model["book"]["cancel"]), (2, 1, 0))

    def test_the_best_group_and_how_sure(self):
        model = {"cancel": drill.Counter({"(messages)": 3, "stop": 3}), "medicine": drill.Counter({"(messages)": 1})}
        group, sure = drill.sort_message(model, "Stop, stop!")
        self.assertEqual(group, "cancel")
        self.assertAlmostEqual(sure, (3 * 3.5 / 4) / (3 * 3.5 / 4 + 1 * 0.5 / 2))


class Route(unittest.TestCase):
    def setUp(self):
        self.model = drill.learn(SMALL)

    def test_urgent_comes_first(self):
        self.assertEqual(drill.route(self.model, "Please cancel, I have CHEST PAIN"), "urgent")

    def test_not_sure_means_a_person(self):
        self.assertEqual(drill.route(self.model, "cancel cancel"), "cancel")
        self.assertEqual(drill.route(self.model, "where is the bus stop"), "a person")


class Results(unittest.TestCase):
    def test_right_in_each_group(self):
        self.assertEqual(drill.results(SMALL, ["cancel", "move", "medicine", "medicine"]), {"cancel": (1, 2), "medicine": (2, 2)})

    def test_a_person_is_not_a_right_answer(self):
        self.assertEqual(drill.results(SMALL[:1], ["a person"]), {"cancel": (0, 1)})


if __name__ == "__main__":
    unittest.main()
