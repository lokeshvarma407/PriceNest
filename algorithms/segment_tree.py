"""Segment tree for range minimum, maximum, sum, count and average.

Iterative (bottom-up) form: leaves live at positions size .. size + n - 1 and
node i covers its children 2i and 2i + 1.
Build O(n), point update O(log n), range query O(log n).

It answers AGGREGATE questions about a range of positions. It does not list the
matching records; use binary search on a sorted index for that.
"""

EMPTY = (float("inf"), float("-inf"), 0, 0)  # (min, max, sum, count)


def _combine(a, b):
    return (min(a[0], b[0]), max(a[1], b[1]), a[2] + b[2], a[3] + b[3])


def _leaf(value):
    return EMPTY if value is None else (value, value, value, 1)


class SegmentTree:
    def __init__(self, values):
        """values may contain None for a missing price; those are ignored."""
        self.n = len(values)
        self.size = 1
        while self.size < self.n:
            self.size *= 2
        self.tree = [EMPTY] * (2 * self.size)
        for i, value in enumerate(values):
            self.tree[self.size + i] = _leaf(value)
        for node in range(self.size - 1, 0, -1):
            self.tree[node] = _combine(self.tree[2 * node], self.tree[2 * node + 1])

    def update(self, index, value):
        """Set position index to value and repair the path to the root."""
        if not 0 <= index < self.n:
            raise IndexError("index out of range")
        node = self.size + index
        self.tree[node] = _leaf(value)
        node //= 2
        while node:
            self.tree[node] = _combine(self.tree[2 * node], self.tree[2 * node + 1])
            node //= 2

    def query(self, left, right):
        """Aggregate of positions left..right inclusive."""
        result = EMPTY
        left = max(left, 0) + self.size
        right = min(right, self.n - 1) + self.size + 1  # half-open upper end
        while left < right:
            if left & 1:            # left is a right child: take it, move right
                result = _combine(result, self.tree[left])
                left += 1
            if right & 1:           # right end is odd: take the node before it
                right -= 1
                result = _combine(result, self.tree[right])
            left //= 2
            right //= 2
        low, high, total, count = result
        if count == 0:
            return {"min": None, "max": None, "sum": 0, "count": 0, "average": None}
        return {"min": low, "max": high, "sum": total, "count": count,
                "average": total / count}
