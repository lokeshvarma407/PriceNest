import random
import unittest

from algorithms.benchmark import WORKLOADS, run_benchmark
from algorithms.bubble_sort import bubble_sort
from algorithms.merge_sort import merge_sort
from algorithms.quick_sort import quick_sort

SORTERS = (merge_sort, quick_sort, bubble_sort)


class SortingTest(unittest.TestCase):
    def test_edge_cases_and_random_data(self):
        rng = random.Random(1)
        cases = [[], [5], [2, 1], [7] * 20, list(range(50)), list(range(50, 0, -1)),
                 [rng.randint(1, 30) for _ in range(300)]]
        for sorter in SORTERS:
            for case in cases:
                original = list(case)
                self.assertEqual(sorter(case), sorted(original), sorter.__name__)
                self.assertEqual(case, original, "input must not change")

    def test_merge_sort_is_stable_both_ways(self):
        data = [("a", 2), ("b", 1), ("c", 2)]
        key = lambda row: row[1]
        self.assertEqual(merge_sort(data, key), sorted(data, key=key))
        self.assertEqual(merge_sort(data, key, reverse=True), sorted(data, key=key, reverse=True))


class BenchmarkTest(unittest.TestCase):
    def test_every_combination_runs(self):
        for workload, (_, algorithms) in WORKLOADS.items():
            for algorithm in algorithms:
                result = run_benchmark(workload, algorithm, 1000, 1)
                self.assertGreater(result["total_ms"], 0)

    def test_bubble_limit_and_bad_input(self):
        self.assertIn("skipped", run_benchmark("sort", "bubble", 10000, 1))
        with self.assertRaises(ValueError):
            run_benchmark("sort", "linear", 1000, 1)
        with self.assertRaises(ValueError):
            run_benchmark("sort", "merge", 999, 1)


if __name__ == "__main__":
    unittest.main()
