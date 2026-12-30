# Data Dictionary — Bluestock Mutual Fund Analytics

This document defines all columns across the **10 cleaned CSV datasets** (`data/processed/`) and the **6 SQLite star-schema tables** (`bluestock_mf.db`, defined in `sql/schema.sql`).

---

## Part 1: SQLite Star-Schema Tables (`bluestock_mf.db`)

### 1. `dim_fund` (Source: `data/processed/fund_master.csv`, 40 rows)
| Column Name | SQLite Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `amfi_code` | `INTEGER` | Unique 6-digit AMFI scheme code | `PRIMARY KEY`, 6-digit numeric | `fund_master.csv` |
| `fund_house` | `TEXT` | Asset Management Company (AMC) name | `NOT NULL`, trimmed string | `fund_master.csv` |
| `scheme_name` | `TEXT` | Full mutual fund scheme name | `NOT NULL`, trimmed string | `fund_master.csv` |
| `category` | `TEXT` | Broad SEBI asset category (`Equity`, `Debt`) | `NOT NULL` | `fund_master.csv` |
| `sub_category` | `TEXT` | Scheme sub-category (e.g., `Large Cap`, `ELSS`, `Liquid`) | `NOT NULL` | `fund_master.csv` |
| `plan` | `TEXT` | Plan type (`Regular`, `Direct`) | `NOT NULL` | `fund_master.csv` |
| `launch_date` | `TEXT` | Scheme inception/launch date (`YYYY-MM-DD`) | `NOT NULL`, ISO date | `fund_master.csv` |
| `benchmark` | `TEXT` | Official benchmark index (e.g., `NIFTY 100 TRI`) | `NOT NULL` | `fund_master.csv` |
| `expense_ratio_pct` | `REAL` | Total Expense Ratio (TER) percentage | `NOT NULL`, 0.1%–2.5% | `fund_master.csv` |
| `exit_load_pct` | `REAL` | Exit load percentage charged on early redemption | `NOT NULL`, >= 0 | `fund_master.csv` |
| `min_sip_amount` | `INTEGER` | Minimum SIP installment amount (INR) | `NOT NULL`, > 0 | `fund_master.csv` |
| `min_lumpsum_amount` | `INTEGER` | Minimum lumpsum investment amount (INR) | `NOT NULL`, > 0 | `fund_master.csv` |
| `fund_manager` | `TEXT` | Lead fund manager name | `NOT NULL` | `fund_master.csv` |
| `risk_category` | `TEXT` | SEBI Riskometer grade (`Low` to `Very High`) | `NOT NULL` | `fund_master.csv` |
| `sebi_category_code` | `TEXT` | Internal/SEBI category classification code | `NOT NULL` | `fund_master.csv` |

### 2. `dim_date` (Generated from time-series datasets, 1,608 rows)
| Column Name | SQLite Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `date` | `TEXT` | Calendar date (`YYYY-MM-DD`) | `PRIMARY KEY`, ISO date | Derived from `nav_history.csv`, `investor_transactions.csv`, `aum_by_fund_house.csv`, `portfolio_holdings.csv`, `benchmark_indices.csv` |
| `year` | `INTEGER` | Calendar year (e.g., `2024`) | `NOT NULL` | Derived |
| `quarter` | `INTEGER` | Calendar quarter (`1`–`4`) | `NOT NULL` | Derived |
| `month` | `INTEGER` | Calendar month number (`1`–`12`) | `NOT NULL` | Derived |
| `month_name` | `TEXT` | Full month name (e.g., `January`) | `NOT NULL` | Derived |
| `year_month` | `TEXT` | Year-month key (`YYYY-MM`) | `NOT NULL` | Derived |
| `day` | `INTEGER` | Day of month (`1`–`31`) | `NOT NULL` | Derived |
| `day_of_week` | `TEXT` | Day name (e.g., `Monday`) | `NOT NULL` | Derived |
| `is_weekend` | `INTEGER` | Weekend indicator (`1` = Sat/Sun, `0` = Weekday) | `NOT NULL`, `CHECK (is_weekend IN (0, 1))` | Derived |

### 3. `fact_nav` (Source: `data/processed/nav_history.csv`, 64,320 rows)
| Column Name | SQLite Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `amfi_code` | `INTEGER` | AMFI scheme identifier | `PRIMARY KEY (amfi_code, date)`, `FK -> dim_fund(amfi_code)` | `nav_history.csv` |
| `date` | `TEXT` | NAV valuation date (`YYYY-MM-DD`) | `PRIMARY KEY (amfi_code, date)`, `FK -> dim_date(date)` | `nav_history.csv` |
| `nav` | `REAL` | Net Asset Value per unit (INR); forward-filled on holidays/weekends | `NOT NULL`, `CHECK (nav > 0)` | `nav_history.csv` |

### 4. `fact_transactions` (Source: `data/processed/investor_transactions.csv`, 32,778 rows)
| Column Name | SQLite Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `transaction_id` | `INTEGER` | Surrogate transaction identifier | `PRIMARY KEY AUTOINCREMENT` | Generated in SQLite |
| `investor_id` | `TEXT` | Anonymized investor identifier (e.g., `INV003054`) | `NOT NULL` | `investor_transactions.csv` |
| `transaction_date` | `TEXT` | Transaction execution date (`YYYY-MM-DD`) | `NOT NULL`, `FK -> dim_date(date)` | `investor_transactions.csv` |
| `amfi_code` | `INTEGER` | AMFI scheme identifier | `NOT NULL`, `FK -> dim_fund(amfi_code)` | `investor_transactions.csv` |
| `transaction_type` | `TEXT` | Standardized transaction category | `NOT NULL`, `CHECK (transaction_type IN ('SIP', 'Lumpsum', 'Redemption'))` | `investor_transactions.csv` |
| `amount_inr` | `REAL` | Transaction value in INR | `NOT NULL`, `CHECK (amount_inr > 0)` | `investor_transactions.csv` |
| `state` | `TEXT` | Investor state | `NOT NULL` | `investor_transactions.csv` |
| `city` | `TEXT` | Investor city | `NOT NULL` | `investor_transactions.csv` |
| `city_tier` | `TEXT` | AMFI city classification (`T30` or `B30`) | `NOT NULL` | `investor_transactions.csv` |
| `age_group` | `TEXT` | Investor age bracket (e.g., `18-25`, `56+`) | `NOT NULL` | `investor_transactions.csv` |
| `gender` | `TEXT` | Investor gender | `NOT NULL` | `investor_transactions.csv` |
| `annual_income_lakh` | `REAL` | Reported annual income in INR Lakhs | `NOT NULL` | `investor_transactions.csv` |
| `payment_mode` | `TEXT` | Payment channel (e.g., `UPI`, `NetBanking`, `Cheque`) | `NOT NULL` | `investor_transactions.csv` |
| `kyc_status` | `TEXT` | KYC verification status (`Verified`, `Pending`) | `NOT NULL` | `investor_transactions.csv` |

### 5. `fact_performance` (Source: `data/processed/scheme_performance.csv`, 40 rows)
| Column Name | SQLite Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `amfi_code` | `INTEGER` | AMFI scheme identifier | `PRIMARY KEY`, `FK -> dim_fund(amfi_code)` | `scheme_performance.csv` |
| `scheme_name` | `TEXT` | Full scheme name | `NOT NULL` | `scheme_performance.csv` |
| `fund_house` | `TEXT` | AMC name | `NOT NULL` | `scheme_performance.csv` |
| `category` | `TEXT` | Scheme sub-category label | `NOT NULL` | `scheme_performance.csv` |
| `plan` | `TEXT` | Plan type (`Regular`, `Direct`) | `NOT NULL` | `scheme_performance.csv` |
| `return_1yr_pct` | `REAL` | 1-year annualized return (%) | Numeric | `scheme_performance.csv` |
| `return_3yr_pct` | `REAL` | 3-year CAGR (%) | Numeric | `scheme_performance.csv` |
| `return_5yr_pct` | `REAL` | 5-year CAGR (%) | Numeric | `scheme_performance.csv` |
| `benchmark_3yr_pct` | `REAL` | Benchmark 3-year CAGR (%) | Numeric | `scheme_performance.csv` |
| `alpha` | `REAL` | Excess return over benchmark (%) | Numeric | `scheme_performance.csv` |
| `beta` | `REAL` | Sensitivity to benchmark volatility | Numeric | `scheme_performance.csv` |
| `sharpe_ratio` | `REAL` | Risk-adjusted return (Sharpe ratio) | Numeric | `scheme_performance.csv` |
| `sortino_ratio` | `REAL` | Downside risk-adjusted return (Sortino ratio) | Numeric | `scheme_performance.csv` |
| `std_dev_ann_pct` | `REAL` | Annualized standard deviation (%) | Numeric | `scheme_performance.csv` |
| `max_drawdown_pct` | `REAL` | Maximum peak-to-trough decline (%) | Numeric | `scheme_performance.csv` |
| `aum_crore` | `REAL` | Scheme Assets Under Management (INR Crore) | Numeric, > 0 | `scheme_performance.csv` |
| `expense_ratio_pct` | `REAL` | Total Expense Ratio (%) | Validated within `0.1%`–`2.5%` | `scheme_performance.csv` |
| `morningstar_rating` | `INTEGER` | Star rating (`1`–`5`) | Integer | `scheme_performance.csv` |
| `risk_grade` | `TEXT` | Riskometer classification | Text | `scheme_performance.csv` |

### 6. `fact_aum` (Source: `data/processed/aum_by_fund_house.csv`, 90 rows)
| Column Name | SQLite Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `date` | `TEXT` | Reporting quarter-end date (`YYYY-MM-DD`) | `PRIMARY KEY (date, fund_house)`, `FK -> dim_date(date)` | `aum_by_fund_house.csv` |
| `fund_house` | `TEXT` | Asset Management Company name | `PRIMARY KEY (date, fund_house)` | `aum_by_fund_house.csv` |
| `aum_lakh_crore` | `REAL` | Total AMC AUM in INR Lakh Crore | `NOT NULL` | `aum_by_fund_house.csv` |
| `aum_crore` | `REAL` | Total AMC AUM in INR Crore | `NOT NULL` | `aum_by_fund_house.csv` |
| `num_schemes` | `INTEGER` | Number of active schemes managed by the AMC | `NOT NULL` | `aum_by_fund_house.csv` |

---

## Part 2: Additional Cleaned Datasets (`data/processed/` & Supplementary SQLite Tables)

*(Note: `fund_master.csv`, `nav_history.csv`, `aum_by_fund_house.csv`, `scheme_performance.csv`, and `investor_transactions.csv` map 1-to-1 to the star-schema tables documented in Part 1.)*

### 7. `monthly_sip_inflows.csv` (48 rows)
| Column Name | Data Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `month` | `TEXT` | Reporting month (`YYYY-MM`) | `PRIMARY KEY` | `monthly_sip_inflows.csv` |
| `sip_inflow_crore` | `REAL` | Monthly industry SIP inflow (INR Crore) | `NOT NULL` | `monthly_sip_inflows.csv` |
| `active_sip_accounts_crore` | `REAL` | Active SIP accounts (Crore) | `NOT NULL` | `monthly_sip_inflows.csv` |
| `new_sip_accounts_lakh` | `REAL` | New SIP accounts registered in month (Lakh) | `NOT NULL` | `monthly_sip_inflows.csv` |
| `sip_aum_lakh_crore` | `REAL` | Total SIP-linked AUM (INR Lakh Crore) | `NOT NULL` | `monthly_sip_inflows.csv` |
| `yoy_growth_pct` | `REAL` | Year-over-year SIP inflow growth (%) | Nullable; first 12 months (`2022-01`–`2022-12`) preserved as `NULL` | `monthly_sip_inflows.csv` |

### 8. `category_inflows.csv` (144 rows)
| Column Name | Data Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `month` | `TEXT` | Reporting month (`YYYY-MM`) | `PRIMARY KEY (month, category)` | `category_inflows.csv` |
| `category` | `TEXT` | Mutual fund category name | `PRIMARY KEY (month, category)` | `category_inflows.csv` |
| `net_inflow_crore` | `REAL` | Net monthly inflow/outflow (INR Crore) | `NOT NULL` | `category_inflows.csv` |

### 9. `industry_folio_count.csv` (21 rows)
| Column Name | Data Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `month` | `TEXT` | Reporting month (`YYYY-MM`) | `PRIMARY KEY` | `industry_folio_count.csv` |
| `total_folios_crore` | `REAL` | Total industry investor folios (Crore) | `NOT NULL` | `industry_folio_count.csv` |
| `equity_folios_crore` | `REAL` | Equity scheme folios (Crore) | `NOT NULL` | `industry_folio_count.csv` |
| `debt_folios_crore` | `REAL` | Debt scheme folios (Crore) | `NOT NULL` | `industry_folio_count.csv` |
| `hybrid_folios_crore` | `REAL` | Hybrid scheme folios (Crore) | `NOT NULL` | `industry_folio_count.csv` |
| `others_folios_crore` | `REAL` | Other scheme folios (Crore) | `NOT NULL` | `industry_folio_count.csv` |

### 10. `portfolio_holdings.csv` (322 rows)
| Column Name | Data Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `amfi_code` | `INTEGER` | AMFI scheme identifier | `PRIMARY KEY (amfi_code, stock_symbol, portfolio_date)`, `FK -> dim_fund(amfi_code)` | `portfolio_holdings.csv` |
| `stock_symbol` | `TEXT` | NSE/BSE ticker symbol | `PRIMARY KEY (amfi_code, stock_symbol, portfolio_date)` | `portfolio_holdings.csv` |
| `stock_name` | `TEXT` | Listed company name | `NOT NULL` | `portfolio_holdings.csv` |
| `sector` | `TEXT` | Industry sector | `NOT NULL` | `portfolio_holdings.csv` |
| `weight_pct` | `REAL` | Portfolio allocation weight (%) | `NOT NULL` | `portfolio_holdings.csv` |
| `market_value_cr` | `REAL` | Holding market value (INR Crore) | `NOT NULL` | `portfolio_holdings.csv` |
| `current_price_inr` | `REAL` | Stock price on portfolio date (INR) | `NOT NULL` | `portfolio_holdings.csv` |
| `portfolio_date` | `TEXT` | Portfolio disclosure date (`YYYY-MM-DD`) | `PRIMARY KEY`, `FK -> dim_date(date)` | `portfolio_holdings.csv` |

### 11. `benchmark_indices.csv` (8,050 rows)
| Column Name | Data Type | Business Definition | Constraints / Validation Rules | Source File |
|---|---|---|---|---|
| `date` | `TEXT` | Trading date (`YYYY-MM-DD`) | `PRIMARY KEY (date, index_name)`, `FK -> dim_date(date)` | `benchmark_indices.csv` |
| `index_name` | `TEXT` | Market index name (e.g., `NIFTY50`) | `PRIMARY KEY (date, index_name)` | `benchmark_indices.csv` |
| `close_value` | `REAL` | Index closing level | `NOT NULL` | `benchmark_indices.csv` |
