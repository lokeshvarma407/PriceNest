"""Quick sort with a random pivot and three-way partitioning.

Average O(n log n), worst case O(n^2). The random pivot makes the worst case
very unlikely, and three-way partitioning handles duplicate prices well.
An explicit stack replaces recursion, so large inputs cannot overflow it.
"""
import random


def quick_sort(items, key=lambda x: x):
    """Return a new sorted list. Not stable."""
    a = list(items)
    stack = [(0, len(a) - 1)]
    while stack:
        low, high = stack.pop()
        if low >= high:
            continue
        pivot = key(a[random.randint(low, high)])
        less, i, greater = low, low, high
        while i <= greater:
            value = key(a[i])
            if value < pivot:
                a[less], a[i] = a[i], a[less]
                less += 1
                i += 1
            elif value > pivot:
                a[i], a[greater] = a[greater], a[i]
                greater -= 1
            else:
                i += 1
        stack.append((low, less - 1))
        stack.append((greater + 1, high))
    return a
