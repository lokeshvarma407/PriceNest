# Study the code in 12 phases

The project is complete; use this order to understand it. For each phase: read, run,
then make the small change yourself.

| Phase | Read | Try it yourself |
|---|---|---|
| 1 Setup | `app.py`, `config.py` | Add a `/health` route |
| 2 Database | `database/schema.sql`, `db.py`, `seed.py` | Add a fifth seller and reseed |
| 3 Homepage | `templates/base.html`, `index.html`, `style.css` | Add a section of cheapest products |
| 4 Search, comparison | `catalog.py`, `routes/products.py`, `comparison.py`, `products.js` | Add a minimum-discount filter |
| 5 Searching | `linear_search.py`, `binary_search.py` | Rewrite both bounds from memory |
| 6 Sorting | the three sort files | Trace merge sort on 8 numbers on paper |
| 7 Segment tree | `segment_tree.py` | Draw the tree for [5, 2, 8, 1] |
| 8 History | `routes/price_history.py`, `history.js` | Add a "last 30 days" button |
| 9 Admin, login | `routes/auth.py`, `admin.py` | Let admin rename a seller |
| 10 Benchmarks | `algorithms/benchmark.py` | Add a 20,000 size |
| 11 Testing | `tests/` | Write one test for your phase 4 filter |
| 12 Documentation | `docs/` | Explain the whole flow aloud in 3 minutes |

Tips: break a line on purpose and see which test fails. Set a breakpoint with F9 and use
"Run PriceNest" (F5) to watch variables. Commit after every change you make.
