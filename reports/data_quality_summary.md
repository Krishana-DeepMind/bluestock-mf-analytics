# Day 1 Data Quality Summary

**Project:** Bluestock Mutual Fund Analytics (`bluestock-mf-analytics`)  
**Date:** 2026-12-18

---

## 1. Core Internship Datasets Loaded from `data/raw/`

All **10 core internship CSV datasets** (with timestamp/UUID prefixes stripped) were loaded and profiled using `data_ingestion.py` (excluding the 7 `live_nav_*.csv` files from core profiling):

| # | Logical Dataset | File | Shape (Rows x Cols) | Duplicate Rows | Missing Values |
|---:|---|---|---|---:|---|
| 01 | `fund_master` | `1788499983024-b042c300-01_fund_master.csv` | 40 x 15 | 0 | 0 |
| 02 | `nav_history` | `1788499983331-4389156d-02_nav_history.csv` | 46,000 x 3 | 0 | 0 |
| 03 | `aum_by_fund_house` | `1788499984134-b0cbf625-03_aum_by_fund_house.csv` | 90 x 5 | 0 | 0 |
| 04 | `monthly_sip_inflows` | `1788499984405-d702a6c6-04_monthly_sip_inflows.csv` | 48 x 6 | 0 | `yoy_growth_pct`: 12 |
| 05 | `category_inflows` | `1788499984721-4b860901-05_category_inflows.csv` | 144 x 3 | 0 | 0 |
| 06 | `industry_folio_count` | `1788499985036-da4a0c4a-06_industry_folio_count.csv` | 21 x 6 | 0 | 0 |
| 07 | `scheme_performance` | `1788499985420-bb134abf-07_scheme_performance.csv` | 40 x 19 | 0 | 0 |
| 08 | `investor_transactions` | `1788499980509-304c1255-08_investor_transactions.csv` | 32,778 x 13 | 0 | 0 |
| 09 | `portfolio_holdings` | `1788499982117-e3d6ab98-09_portfolio_holdings.csv` | 322 x 8 | 0 | 0 |
| 10 | `benchmark_indices` | `1788499982615-f9647ab2-10_benchmark_indices.csv` | 8,050 x 3 | 0 | 0 |

---

## 2. `fund_master` Exploration & AMFI Code Validation

- **Fund Houses (10):** `Aditya Birla Sun Life MF`, `Axis Mutual Fund`, `DSP Mutual Fund`, `HDFC Mutual Fund`, `ICICI Prudential MF`, `Kotak Mahindra MF`, `Mirae Asset MF`, `Nippon India MF`, `SBI Mutual Fund`, `UTI Mutual Fund`
- **Categories (2):** `Debt`, `Equity`
- **Sub-categories (12):** `ELSS`, `Flexi Cap`, `Gilt`, `Index`, `Index/ETF`, `Large & Mid Cap`, `Large Cap`, `Liquid`, `Mid Cap`, `Short Duration`, `Small Cap`, `Value`
- **Risk Grades (`risk_category`, 5):** `High`, `Low`, `Moderate`, `Moderately High`, `Very High`
- **AMFI Scheme Code Format (`amfi_code`):** `40` non-null, `40` unique, 100% 6-digit numeric strings.

### AMFI Cross-Validation (`fund_master` vs `nav_history`)
- `fund_master` AMFI codes: **40**
- `nav_history` AMFI codes: **40**
- **Matched:** **40** (100% match)
- **Missing in `nav_history`:** **0**
- **Extra in `nav_history`:** **0**

---

## 3. Live NAV Fetch Results (`live_nav_fetch.py`)

- **Source:** `https://api.mfapi.in/mf/{scheme_code}`
- **Status:** All 6 schemes fetched successfully (`HTTP 200`), parsed from `meta` and `data`, with `date` converted from `DD-MM-YYYY` to datetime and `nav` converted to numeric (`float64`).
- **Combined Output:** `data/raw/live_nav_all_6_schemes.csv` (**20,619 rows** across `2012-12-31` to `2026-12-17`), with `0` duplicate rows and `0` missing values:
  - `live_nav_118632.csv`: 3,435 rows (`2013-01-02` to `2026-12-17`)
  - `live_nav_119092.csv`: 3,701 rows (`2012-12-31` to `2026-12-17`)
  - `live_nav_119551.csv`: 3,372 rows (`2013-01-02` to `2026-12-17`)
  - `live_nav_120503.csv`: 3,444 rows (`2013-01-02` to `2026-12-17`)
  - `live_nav_120841.csv`: 3,438 rows (`2013-01-07` to `2026-12-17`)
  - `live_nav_125497.csv`: 3,229 rows (`2013-11-18` to `2026-12-17`)

---

## 4. Anomalies & Observations

1. **Expected Missing Values in `monthly_sip_inflows`:**  
   `yoy_growth_pct` has `12` missing values (`NaN`) corresponding to the first 12 months (`2022-01` onward) where prior-year data is not available for YoY calculation.
2. **Date Columns Stored as `object` in Raw CSVs:**  
   All date/month columns (`launch_date`, `date`, `month`, `transaction_date`, `portfolio_date`) are loaded as `object` (strings) in raw ingestion and should be parsed to `datetime64` during Day 2 cleaning/transformation.
3. **`api.mfapi.in` Scheme Code vs. `fund_master` / Expected Name Mismatch:**  
   In `fund_master`, `119551` is *SBI Bluechip Fund - Regular Plan - Growth*, whereas `api.mfapi.in` returned *Aditya Birla Sun Life Banking & PSU Debt Fund - Direct Plan - IDCW-Re-investment* for `119551` (and similarly mismatched names for `119092`, `120503`, `120841`, and `125497`). Use `fund_master` + `nav_history` as the authoritative reference for core analytics, and reconcile `api.mfapi.in` scheme codes before merging live NAVs.
