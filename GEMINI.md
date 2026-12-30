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
- **Day 2 (2026-12-30):**
  - Created and ran `data_cleaning.py` to clean all 10 core CSVs into `data/processed/` (`nav_history.csv` expanded from 46,000 to 64,320 rows via daily holiday/weekend forward-fill; `investor_transactions.csv` standardized to `SIP`/`Lumpsum`/`Redemption` with `kyc_status` enums `['Pending', 'Verified']`; `scheme_performance.csv` validated for numeric returns and `expense_ratio_pct` in `[0.1, 2.5]`; preserved 12 expected nulls in `monthly_sip_inflows.csv`).
  - Created `sql/schema.sql` with `PRAGMA foreign_keys = ON;` defining the 6 star-schema tables (`dim_fund`, `dim_date`, `fact_nav`, `fact_transactions`, `fact_performance`, `fact_aum`) plus 5 supplementary industry/benchmark tables.
  - Created and ran `load_sqlite.py` to populate `bluestock_mf.db` via SQLAlchemy and verify 100% row-count parity across all 11 tables.
  - Created and verified `sql/queries.sql` with 10 executable analytical SQLite queries against `bluestock_mf.db`.
  - Created `data_dictionary.md` documenting all 10 cleaned datasets and 6 star-schema tables.
- **Day 3 (2026-12-30):**
  - Created and executed `notebooks/Performance_Analytics.ipynb` via `jupyter nbconvert --execute` with all outputs rendered.
  - Computed daily returns (noting expected 0-return forward-filled weekend/holiday days), 1Y/3Y/5Y CAGRs (flagging 5Y as `N/A (<5Y: 4.40Y)`), Sharpe & Sortino ratios (`Rf = 6.5%`), OLS Alpha & Beta vs. `NIFTY100`, Maximum Drawdown with peak/trough dates, and a 0–100 Composite Fund Scorecard across all 40 schemes.
  - Exported `data/processed/alpha_beta.csv` (40 x 13), `data/processed/fund_scorecard.csv` (40 x 27), and `reports/benchmark_comparison_3yr.png` (top 5 funds vs. `NIFTY50` and `NIFTY100`, plus annualized tracking error).
- **Day 4 (2026-12-30):**
  - Created and executed `notebooks/EDA_Analysis.ipynb` via `jupyter nbconvert --execute` with all interactive Plotly figures, Matplotlib/Seaborn charts, and 10 data-backed key EDA findings rendered.
  - Exported 16 high-resolution PNG charts to `reports/eda_charts/` covering NAV trends (2023 bull run & 2024 correction), AMC AUM growth (highlighting SBI Mutual Fund at ₹12.50L Cr), monthly SIP inflows (peak ₹31,002 Cr in Dec 2025), category inflow heatmap, investor demographics (age, SIP ticket box plot, gender), state & T30/B30 geography, industry folio growth (13.26 Cr to 26.12 Cr), 10-fund return correlation matrix, equity sector donut, transaction mix, expense ratio by plan/category, 3Y risk-return scatter, and top 10 equity holdings.
- **Day 5 (2026-12-30):**
  - Created and executed `notebooks/Advanced_Analytics.ipynb` via `jupyter nbconvert --execute` (761,139 bytes) using trading-day aligned returns (`benchmark_indices.csv` dates) to avoid 0.0 holiday return dilution.
  - Computed Historical VaR (95%) & CVaR across all 40 schemes (`data/processed/var_cvar_report.csv`), Rolling 90-Day Sharpe Ratio for top 5 funds (`reports/rolling_sharpe_chart.png`), Investor Cohort Analysis (`2024`: 4,803 investors, `2025`: 197 investors), SIP Continuity Analysis (`1,362` 6+ SIP investors, `97.80%` at-risk >35 days), Sector HHI Concentration across 34 Equity funds (`Axis Bluechip Fund` highest at `2,967.69`; `UTI Mid Cap Fund` lowest at `1,240.20`), and 5 advanced insights.
  - Created and tested `recommender.py` CLI (`Low` / `Moderate` / `High` risk mapping to `fund_master.csv` risk grades, returning Top 3 schemes ranked by Sharpe Ratio with VaR 95%).

