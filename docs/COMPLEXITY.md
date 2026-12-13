# Algorithm complexity

n = number of records, k = number of matches.

| Algorithm | Best | Average | Worst | Extra space | Used for |
|---|---|---|---|---|---|
| Linear search | O(n) | O(n) | O(n) | O(k) | Text, brand, category search |
| Binary search (bounds) | O(log n) | O(log n) | O(log n) | O(1), plus O(k) to return | Price range filter |
| Merge sort | O(n log n) | O(n log n) | O(n log n) | O(n) | Price index, result ordering |
| Quick sort | O(n log n) | O(n log n) | O(n^2) | O(n) here (copy) | Benchmark comparison |
| Bubble sort | O(n) | O(n^2) | O(n^2) | O(n) here (copy) | Benchmark baseline |
| Segment tree | build O(n) | query/update O(log n) | O(log n) | O(n) | Price history statistics |

- With three-way partitioning, quick sort is O(n) when all keys are equal.
- The price index costs O(n log n) once, then each range query is O(log n + k).
  It is rebuilt after an admin price change.
- The whole search request is **not** O(log n + k): product text filtering and sorting
  the results are additional steps. Say this if asked.
- The history page builds a segment tree per request (O(n)) and queries it once, so it
  is no faster than a plain loop there. The tree pays off with many queries and updates
  on the same data, which the Performance page measures.
