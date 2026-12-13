# Viva questions and answers

**Why binary search for the price filter?** Prices are kept in a sorted index, so two
searches find both ends of the range in O(log n), then k matches are copied.

**Difference between lower and upper bound?** Lower bound is the first key >= target;
upper bound is the first key > target. Together they include duplicates.

**What is the cost of sorting first?** O(n log n) once. It is worthwhile when many
queries reuse the index.

**Why merge sort for the index?** Guaranteed O(n log n) and stable.

**When does quick sort degrade?** When pivots are repeatedly extreme. A random pivot
makes that unlikely.

**Why keep bubble sort?** As a baseline that shows the effect of O(n^2) growth.

**What does the segment tree give?** Range min, max, sum and count in O(log n), with
O(log n) point updates.

**Can it list all products in a price range?** No. It aggregates a range of positions.
Listing uses the sorted index.

**Why is the history tree ordered by date?** So a date range becomes a contiguous range
of positions. Over price-sorted data the minimum would just be the first element.

**Why not only use SQL?** SQL with an index is the right choice in production. The
algorithms are written by hand here to study and measure them.

**How are passwords stored?** As salted hashes using Werkzeug.

**How is SQL injection prevented?** Parameterised queries.

**What is CSRF protection for?** It stops another site from submitting forms using a
logged-in user's session.

**Why are time and memory measured separately?** tracemalloc slows execution.

**Is the data real?** No. It is simulated and labelled as such.
