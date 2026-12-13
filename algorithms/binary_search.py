"""Binary search on a SORTED list of keys."""


def lower_bound(keys, target):
    """Index of the first key >= target (len(keys) if there is none). O(log n)."""
    left, right = 0, len(keys)
    while left < right:
        mid = (left + right) // 2
        if keys[mid] < target:
            left = mid + 1
        else:
            right = mid
    return left


def upper_bound(keys, target):
    """Index of the first key > target (len(keys) if there is none). O(log n)."""
    left, right = 0, len(keys)
    while left < right:
        mid = (left + right) // 2
        if keys[mid] <= target:
            left = mid + 1
        else:
            right = mid
    return left


def range_query(keys, records, low, high):
    """Records whose key lies in [low, high]. O(log n + k).

    keys must be sorted and keys[i] must belong to records[i].
    """
    if low > high:
        return []
    return records[lower_bound(keys, low):upper_bound(keys, high)]
