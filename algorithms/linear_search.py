"""Linear search: check every record. O(n) time, O(k) extra space for k matches."""


def linear_search(records, matches):
    """Return every record for which matches(record) is True."""
    found = []
    for record in records:
        if matches(record):
            found.append(record)
    return found


def linear_range_query(records, low, high, key=lambda r: r):
    """Full scan for low <= key(record) <= high."""
    return linear_search(records, lambda r: low <= key(r) <= high)
