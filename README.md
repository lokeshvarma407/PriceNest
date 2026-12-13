# PriceNest

Smart Price Comparison and Offer Finder using range query and sorting algorithms
(Flask, SQLite, Bootstrap 5, Chart.js). M.Tech academic project.

**The built-in catalog, prices, offers and history are simulated sample data.**
Product searches use live Google Shopping results through SerpApi when a key is configured.

## Run on Windows

Needs Python 3.10 or newer. Open this folder in VS Code (File > Open Folder), then
open a terminal (Ctrl + `) and run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000. Or simply double-click `start.bat`.
The first setup needs internet to install Flask; the front-end libraries are included.

## Live product search

Create a SerpApi account and obtain an API key. Copy `.env.example` to `.env`, then
replace the placeholder with your key:

```text
SERPAPI_API_KEY=your_key_here
```

Restart the app after editing `.env`. Search terms are sent to SerpApi's Google
Shopping engine with India (`gl=in`) selected. SerpApi usage limits or charges may
apply. A product search without a configured key shows an error rather than quietly
returning unrelated sample products. Browsing, price history and seller comparisons
remain sample-data features.

## Admin account

No default password is shipped. Create your own, then log in:

```powershell
python create_admin.py
```

## Tests and data

```powershell
python -m unittest -v
python -m database.seed --reset   # stop the server first; deletes your changes to products
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `running scripts is disabled` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `No module named flask` | Activate `.venv`, or pick it with "Python: Select Interpreter" |
| `py` is not recognized | Install Python from python.org with the launcher and PATH options |
| Port 5000 busy | Stop the other server, or change to `run(debug=True, port=5001)` in `app.py` |

## Layout

| Folder | Contents |
|---|---|
| `algorithms/` | The six algorithms and the benchmark, with no Flask code |
| `database/` | Schema, connection, sample data, search logic (`catalog.py`) |
| `routes/` | One file per feature |
| `templates/`, `static/` | Pages, styles, scripts, bundled libraries |
| `tests/` | unittest suite |
| `docs/` | Architecture, ER diagram, complexity, study guide, report, slides, viva |

## Limits to state honestly

- Runs with Flask's development server in debug mode; not hardened for public hosting
  (no login rate limiting).
- The price index is cached in memory per process. Restart the server after changing
  the database outside the app.
- Product pictures are simple category illustrations.
