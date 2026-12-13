"""Merge sort: O(n log n) in all cases, O(n) extra space, stable."""


def merge_sort(items, key=lambda x: x, reverse=False):
    """Return a new sorted list. The input is not changed."""
    items = list(items)
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid], key, reverse)
    right = merge_sort(items[mid:], key, reverse)

    merged, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        a, b = key(left[i]), key(right[j])
        # Take from the right only when it must come first; ties keep original order.
        take_right = b > a if reverse else b < a
        if take_right:
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
