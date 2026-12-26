import importlib
import os
import unittest

drill = importlib.import_module(os.environ.get("DRILL", "drill"))


def option(name, wait, month):
    return {"name": name, "wait": wait, "month": month}


class ThreeWays(unittest.TestCase):
    def test_a_machine_for_one_file(self):
        seconds, month = drill.batch(1000)
        self.assertAlmostEqual(seconds, 300)
        self.assertAlmostEqual(month, 300 / 3600 * 0.115 * 365 / 12)

    def test_when_the_first_answer_is_slow(self):
        self.assertEqual(drill.slow_ones([480, 485, 495, 506, 507]), 2)
        self.assertEqual(drill.slow_ones([480, 490, 500]), 1)
        self.assertEqual(drill.slow_ones([]), 0)
        self.assertEqual(drill.slow_ones([3, 1436]), 1)
        self.assertEqual(drill.slow_ones(list(range(1440))), 0)

    def test_pay_for_the_answers_only(self):
        wait, month = drill.serverless(10_000, 3)
        self.assertAlmostEqual(wait, 8.06)
        self.assertAlmostEqual(month, 10_000 * 0.06 * 0.00004 * 365 / 12)
        self.assertAlmostEqual(drill.serverless(10_000, 0)[0], 0.06)

    def test_enough_machines_for_each_hour(self):
        self.assertEqual(drill.machines([0, 40, 84, 85, 200]), [2, 2, 2, 3, 5])
        self.assertEqual(drill.machines([10, 25], each=10, full=0.5, least=1), [2, 5])


class Choice(unittest.TestCase):
    def test_the_wait_decides_first(self):
        options = [option("batch", 300, 0.3), option("serverless", 8, 5), option("always on", 0.1, 170)]
        self.assertEqual(drill.choose(options, 0.5), "always on")
        self.assertEqual(drill.choose(options, 10), "serverless")

    def test_a_few_cents_do_not_matter(self):
        options = [option("batch", 300, 0.3), option("serverless", 8, 0.01), option("always on", 0.1, 170)]
        self.assertEqual(drill.choose(options, 1800), "batch")
        self.assertEqual(drill.choose([option("batch", 300, 40), *options[1:]], 1800), "serverless")

    def test_sometimes_nothing_fits(self):
        self.assertEqual(drill.choose([option("batch", 300, 0.3)], 5), "nothing fits")


if __name__ == "__main__":
    unittest.main()
