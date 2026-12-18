# Bluestock Mutual Fund Analytics (`bluestock-mf-analytics`)

## Project Overview
Mutual fund analytics internship project with structured raw/processed data, SQL, notebooks, dashboard, and reports.

## Environment
- Python: `3.10.10`
- Virtual environment: `venv/` (excluded via `.gitignore`)
- Dependencies: `requirements.txt` (`pandas`, `numpy`, `matplotlib`, `seaborn`, `plotly`, `sqlalchemy`, `requests`, `scipy`, `jupyter`)

## Progress Log
- **Day 1 (2026-12-18):**
  - Created `venv/`, installed packages, generated `requirements.txt` and `.gitignore`.
  - Created and ran `live_nav_fetch.py` to fetch live NAVs from `api.mfapi.in` for 6 scheme codes (`125497`, `119551`, `120503`, `118632`, `119092`, `120841`), producing 6 individual CSVs and `data/raw/live_nav_all_6_schemes.csv` (20,619 total rows).
  - Created and ran `data_ingestion.py` (excluding `live_nav_*.csv` and stripping timestamp/UUID prefixes) to profile all 10 core internship CSVs (`01_fund_master` through `10_benchmark_indices`), explore `fund_master` (10 fund houses, 2 categories, 12 sub-categories, 5 risk grades, 40 6-digit AMFI codes), and validate AMFI codes against `nav_history` (40/40 matched, 0 missing, 0 extra).
  - Updated `reports/data_quality_summary.md` with full profiling results for all 10 core datasets, AMFI validation results, live NAV fetch results, and anomalies.
  - Added `.gitkeep` files to `data/processed`, `notebooks`, `sql`, `dashboard`, and `reports`.

