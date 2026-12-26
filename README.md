# Discount Check

Discount Check compares a store's advertised discount with the drop from a listing's earlier prices. It tracks a specific size or pack, keeps the daily observations in SQLite and shows the results in Streamlit.

## Current status

**The category question is still open.** From 24 to 26 December 2026, the trial covered five Al-Fatah shoe listings. It recorded 10 of 15 expected checks and missed 25 December. All five sales were already active when tracking began. Neither method could classify a listing. See the [trial report](report/report.md).

## Install and run the tests

Use Python 3.11 or newer. These commands are for Windows PowerShell. Open it in the project folder, where `requirements.txt` is located. The commands use the project's own Python so you do not need to activate it.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest tests -q
```

On macOS or Linux, create the environment with `python3 -m venv .venv` and use `.venv/bin/python` in place of `.\.venv\Scripts\python.exe`.

## Try the TEST dashboard first

A fresh clone includes fictional results in `dashboard/TEST_results/`. You can explore all four pages without contacting a store or collecting prices.

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py -- --test
```

Open the local URL printed by Streamlit. Look for the red **TEST DATA. Not real prices.** banner. Use the sidebar to explore Listings, Price history and Method and limits. Press Ctrl+C in the terminal to stop the server.

To regenerate the fictional results, run `.\.venv\Scripts\python.exe -m dashboard.make_test_data`. The dashboard never runs this step itself.

## Work with real observations

Git excludes the raw files, SQLite database and real result CSVs. A fresh clone needs a separate copy of the raw observations to reproduce the trial. Restore the dated CSVs to `data/raw/` with the matching `data/listings.csv`. Back up the raw files separately.

With those files in place, run these commands in order.

```powershell
.\.venv\Scripts\python.exe -m database.build
.\.venv\Scripts\python.exe -m analysis.run
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

The database selects a daily record and flags issues. Analysis writes four CSVs to `data/results/`. The dashboard reads those files. If the real results already exist, only the last command is needed.

**Live collection is separate.** Permission for automated collection at Al-Fatah is unclear. Review the [store checks](collector/STORE_CHECKS.md) and confirm permission before any new collection. Only then use `.\.venv\Scripts\python.exe -m collector.run --limit 5` for a small check. Stop if blocked.

See the [calculation rules](prd.md), [file formats](data_contracts.md), [dashboard specification](ui.md) and [project roles](AGENTS.md).

## What I built and where AI tools helped

- What I built myself — _To be written by the project owner._
- Where AI tools helped — _To be written by the project owner._
