import random
import unittest

from algorithms.segment_tree import SegmentTree


class SegmentTreeTest(unittest.TestCase):
    def check(self, tree, values):
        for left in range(len(values)):
            for right in range(left, len(values)):
                part = [v for v in values[left:right + 1] if v is not None]
                got = tree.query(left, right)
                self.assertEqual(got["count"], len(part))
                self.assertEqual(got["sum"], sum(part))
                self.assertEqual(got["min"], min(part) if part else None)
                self.assertEqual(got["max"], max(part) if part else None)

    def test_build_query_update_against_direct(self):
        rng = random.Random(7)
        for n in (1, 2, 5, 16, 23):
            values = [rng.choice([None, 10, 20, rng.randint(1, 99)]) for _ in range(n)]
            tree = SegmentTree(values)
            self.check(tree, values)
            for _ in range(10):
                i, value = rng.randrange(n), rng.randint(1, 99)
                values[i] = value
                tree.update(i, value)
            self.check(tree, values)

    def test_empty_and_invalid(self):
        self.assertIsNone(SegmentTree([]).query(0, 0)["min"])
        self.assertIsNone(SegmentTree([1, 2]).query(1, 0)["average"])
        with self.assertRaises(IndexError):
            SegmentTree([1]).update(1, 5)


if __name__ == "__main__":
    unittest.main()
