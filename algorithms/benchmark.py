"""Reproducible benchmarks. Every number shown on the dashboard is measured here.

Time and memory are measured in SEPARATE runs, because tracemalloc slows Python
down and would distort the timings.
"""
import random
import time
import tracemalloc

from algorithms.binary_search import range_query
from algorithms.bubble_sort import bubble_sort
from algorithms.linear_search import linear_range_query
from algorithms.merge_sort import merge_sort
from algorithms.quick_sort import quick_sort
from algorithms.segment_tree import SegmentTree

SIZES = [1000, 5000, 10000, 50000]
BUBBLE_LIMIT = 5000
QUERIES_PER_TRIAL = 50
SEED = 42

WORKLOADS = {
    "search": ("Exact price search", ["linear", "binary"]),
    "range": ("Price range query: full scan vs sorted index", ["linear", "binary"]),
    "sort": ("Sorting prices", ["bubble", "merge", "quick"]),
    "aggregate": ("Range min / max / average", ["direct", "segment"]),
    "update": ("Price update, then query", ["rebuild", "segment"]),
}

ALGORITHMS = {
    "linear": ("Linear search", "O(n) per query",
               "Checks every record. Needs no preparation and works on unsorted data."),
    "binary": ("Binary search", "Build O(n log n), query O(log n + k)",
               "Sorts once, then finds both ends of the range by halving the search space."),
    "bubble": ("Bubble sort", "O(n²)",
               "Repeatedly swaps neighbours that are out of order. Kept as a baseline."),
    "merge": ("Merge sort", "O(n log n)",
              "Splits the list in half, sorts each half and merges them. Stable."),
    "quick": ("Quick sort", "Average O(n log n), worst O(n²)",
              "Partitions around a random pivot, then sorts each side."),
    "segment": ("Segment tree", "Build O(n), query and update O(log n)",
                "Stores min, max and sum for blocks of positions in a binary tree."),
    "direct": ("Direct aggregation", "O(n) per query",
               "Loops over the requested range and computes the totals each time."),
    "rebuild": ("Rebuild sorted index", "O(n log n) per update",
                "Sorts all prices again after every change."),
}


def make_prices(size, seed=SEED):
    rng = random.Random(seed)
    return [rng.randint(199, 200000) for _ in range(size)]


def _build_sorted(prices):
    return merge_sort(prices)


def _scenario(workload, algorithm, prices, rng):
    """Return (build, run). build() prepares a structure; run(structure) does the work
    and returns (number_of_operations, result_count)."""
    n = len(prices)

    if workload == "sort":
        sorter = {"bubble": bubble_sort, "merge": merge_sort, "quick": quick_sort}[algorithm]
        return (lambda: None), (lambda _: (1, len(sorter(prices))))

    if workload in ("search", "range"):
        if workload == "search":
            ranges = [(p, p) for p in rng.sample(prices, QUERIES_PER_TRIAL)]
        else:
            ranges = []
            for _ in range(QUERIES_PER_TRIAL):
                low = rng.randint(199, 180000)
                ranges.append((low, low + 20000))
        if algorithm == "linear":
            def run(_):
                total = sum(len(linear_range_query(prices, a, b)) for a, b in ranges)
                return len(ranges), total // len(ranges)
            return (lambda: None), run

        def run(keys):
            total = sum(len(range_query(keys, keys, a, b)) for a, b in ranges)
            return len(ranges), total // len(ranges)
        return (lambda: _build_sorted(prices)), run

    spans = []
    for _ in range(QUERIES_PER_TRIAL):
        a, b = sorted(rng.sample(range(n), 2))
        spans.append((a, b))

    if workload == "aggregate":
        if algorithm == "direct":
            def run(_):
                for a, b in spans:
                    part = prices[a:b + 1]
                    min(part), max(part), sum(part) / len(part)
                return len(spans), 1
            return (lambda: None), run

        def run(tree):
            for a, b in spans:
                tree.query(a, b)
            return len(spans), 1
        return (lambda: SegmentTree(prices)), run

    # workload == "update": change one price, then ask for the overall minimum.
    changes = [(rng.randrange(n), rng.randint(199, 200000)) for _ in range(5)]
    if algorithm == "rebuild":
        def run(data):
            for index, value in changes:
                data[index] = value
                _build_sorted(data)[0]
            return len(changes), 1
        return (lambda: list(prices)), run

    def run(tree):
        for index, value in changes:
            tree.update(index, value)
            tree.query(0, n - 1)
        return len(changes), 1
    return (lambda: SegmentTree(prices)), run


def run_benchmark(workload, algorithm, size, repetitions):
    if workload not in WORKLOADS or algorithm not in WORKLOADS[workload][1]:
        raise ValueError("That algorithm does not apply to this query type.")
    if size not in SIZES:
        raise ValueError("Unsupported dataset size.")
    if not 1 <= repetitions <= 10:
        raise ValueError("Repetitions must be between 1 and 10.")
    result = {"algorithm": algorithm, "name": ALGORITHMS[algorithm][0],
              "complexity": ALGORITHMS[algorithm][1], "size": size,
              "repetitions": repetitions, "workload": workload}
    if algorithm == "bubble" and size > BUBBLE_LIMIT:
        result["skipped"] = f"Skipped: bubble sort is limited to {BUBBLE_LIMIT:,} records."
        return result

    prices = make_prices(size)
    build, run = _scenario(workload, algorithm, prices, random.Random(SEED))

    run(build())  # warm-up, not recorded

    build_ms = work_ms = 0.0
    for _ in range(repetitions):
        start = time.perf_counter()
        structure = build()
        middle = time.perf_counter()
        operations, count = run(structure)
        end = time.perf_counter()
        build_ms += (middle - start) * 1000
        work_ms += (end - middle) * 1000

    tracemalloc.start()
    run(build())
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    build_ms /= repetitions
    work_ms /= repetitions
    result.update({
        "build_ms": build_ms if algorithm in ("binary", "segment", "rebuild") else 0.0,
        "operation_ms": work_ms / operations,
        "operations": operations,
        "total_ms": build_ms + work_ms,
        "memory_kb": peak / 1024,
        "records": size,
        "result_count": count,
    })
    return result
