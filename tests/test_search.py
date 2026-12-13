import unittest

from algorithms.binary_search import lower_bound, range_query, upper_bound
from algorithms.linear_search import linear_range_query, linear_search

PRICES = [100, 200, 200, 200, 500, 900]


class LinearSearchTest(unittest.TestCase):
    def test_matches_and_empty(self):
        self.assertEqual(linear_search(PRICES, lambda p: p == 200), [200, 200, 200])
        self.assertEqual(linear_search([], lambda p: True), [])


class BinarySearchTest(unittest.TestCase):
    def test_bounds_with_duplicates(self):
        self.assertEqual(lower_bound(PRICES, 200), 1)
        self.assertEqual(upper_bound(PRICES, 200), 4)

    def test_bounds_outside_data(self):
        self.assertEqual(lower_bound(PRICES, 1), 0)
        self.assertEqual(upper_bound(PRICES, 10000), len(PRICES))
        self.assertEqual(lower_bound([], 5), 0)

    def test_range_edge_cases(self):
        self.assertEqual(range_query(PRICES, PRICES, 200, 200), [200, 200, 200])
        self.assertEqual(range_query(PRICES, PRICES, 300, 400), [])
        self.assertEqual(range_query(PRICES, PRICES, 900, 100), [])

    def test_agrees_with_full_scan(self):
        for low in range(0, 1000, 100):
            self.assertEqual(range_query(PRICES, PRICES, low, low + 250),
                             linear_range_query(PRICES, low, low + 250))


if __name__ == "__main__":
    unittest.main()
