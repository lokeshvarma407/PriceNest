"""Bubble sort: O(n^2) average/worst, O(n) if already sorted. Baseline only."""


def bubble_sort(items, key=lambda x: x):
    """Return a new sorted list."""
    a = list(items)
    for end in range(len(a) - 1, 0, -1):
        swapped = False
        for i in range(end):
            if key(a[i]) > key(a[i + 1]):
                a[i], a[i + 1] = a[i + 1], a[i]
                swapped = True
        if not swapped:
            break
    return a
