# Bluestock Mutual Fund Analytics

End-to-end mutual fund performance analytics, exploratory data analysis, risk modeling, CLI fund recommender, and a 4-page Power BI dashboard covering 40 Indian mutual fund schemes (2022–2026).

**Repository:** https://github.com/Krishana-DeepMind/bluestock-mf-analytics

---

## Tech Stack & Tools

- **Language & Libraries:** Python 3 (Pandas, NumPy, SciPy, Matplotlib, Seaborn, Plotly)
- **Notebooks:** Jupyter Notebook
- **BI & Visualization:** Power BI Desktop
- **Version Control:** Git / GitHub

---

## Repository Structure

```text
bluestock-mf-analytics/
├── data/
│   ├── raw/                                # Original raw CSVs & live NAV extracts
│   └── processed/                          # Cleaned & analytics-ready datasets
│       ├── nav_history.csv
│       ├── benchmark_indices.csv
│       ├── portfolio_holdings.csv
│       ├── aum_by_fund_house.csv
│       ├── fund_master.csv
│       ├── monthly_sip_inflows.csv
│       ├── industry_folio_count.csv
│       ├── investor_transactions.csv
│       ├── category_inflows.csv
│       ├── alpha_beta.csv
│       ├── fund_scorecard.csv
│       └── var_cvar_report.csv
├── notebooks/
│   ├── Performance_Analytics.ipynb         # Day 3: Returns, Sharpe/Sortino, Alpha/Beta, Drawdown, Scorecard
│   ├── EDA_Analysis.ipynb                  # Day 4: Exploratory analysis & 16 exported charts
│   └── Advanced_Analytics.ipynb            # Day 5: 95% VaR/CVaR, Rolling Sharpe, Cohorts, SIP Continuity, HHI
├── dashboard/
│   └── bluestock_mf_dashboard.pbix         # 4-page Power BI Desktop report + drill-through
├── reports/
│   ├── eda_charts/                         # 16 high-resolution EDA charts
│   ├── benchmark_comparison_3yr.png        # Top 5 funds vs. NIFTY50 & NIFTY100
│   ├── rolling_sharpe_chart.png            # Rolling 90-day Sharpe ratio chart
│   ├── Dashboard.pdf                       # Exported Power BI dashboard PDF
│   ├── page1_industry_overview.png         # Dashboard screenshot — Page 1
│   ├── page2_fund_performance.png          # Dashboard screenshot — Page 2
│   ├── page3_investor_analytics.png        # Dashboard screenshot — Page 3
│   └── page4_sip_market_trends.png         # Dashboard screenshot — Page 4
├── recommender.py                          # Day 5: CLI risk-graded Sharpe fund recommender
└── requirements.txt                        # Python dependencies
```

### Key Deliverables

- **Source Datasets (`data/processed/`):** `nav_history.csv`, `benchmark_indices.csv`, `portfolio_holdings.csv`, `aum_by_fund_house.csv`, `fund_master.csv`, `monthly_sip_inflows.csv`, `industry_folio_count.csv`, `investor_transactions.csv`, and `category_inflows.csv`.
- **Notebooks & Scripts:**
  - `notebooks/Performance_Analytics.ipynb` — Day 3: daily returns, 1Y/3Y CAGRs, Sharpe & Sortino ratios, OLS Alpha & Beta vs. `NIFTY100`, max drawdown, and a 0–100 composite fund scorecard.
  - `notebooks/EDA_Analysis.ipynb` — Day 4: exploratory analysis and 16 exported charts in `reports/eda_charts/`.
  - `notebooks/Advanced_Analytics.ipynb` — Day 5: 95% Historical VaR & CVaR, rolling 90-day Sharpe ratios, investor cohort & SIP continuity analysis, and sector HHI concentration.
  - `recommender.py` — Day 5: CLI risk-graded Sharpe fund recommender supporting the `--risk` flag and interactive input.
- **Analytics Outputs:** `alpha_beta.csv`, `fund_scorecard.csv`, `var_cvar_report.csv`, `reports/benchmark_comparison_3yr.png`, and `reports/rolling_sharpe_chart.png`.
- **Dashboard & Reports:** `dashboard/bluestock_mf_dashboard.pbix`, `reports/Dashboard.pdf`, `reports/page1_industry_overview.png`, `reports/page2_fund_performance.png`, `reports/page3_investor_analytics.png`, and `reports/page4_sip_market_trends.png`.

---

## Power BI Dashboard Overview

The Power BI report (`dashboard/bluestock_mf_dashboard.pbix`) consists of four main analytical pages and one hidden drill-through page:

- **Page 1 — Industry Overview:** KPI cards for AUM, SIP inflows, folios, and schemes; AUM growth trend; and AUM by fund house.
- **Page 2 — Fund Performance:** 3Y Return vs. Volatility scatter plot, NAV Trend vs. Nifty 100 benchmark, and a ranked fund scorecard table.
- **Page 3 — Investor Analytics:** Transaction amount by state, SIP vs. Lumpsum vs. Redemption split, average SIP by age group, and monthly transaction volume.
- **Page 4 — SIP & Market Trends:** Monthly SIP inflows vs. Nifty 50 dual-axis chart, category net inflows heatmap, and Top 5 categories by net inflow in FY25.
- **Hidden Drill-Through Page — NAV Detail:** Historical daily NAV trend paired with Sharpe Ratio, Expense Ratio, and 3Y CAGR cards filtered by `scheme_name`.

---

## How to Run Locally

### 1. Clone the Repository

```bash
git clone https://github.com/Krishana-DeepMind/bluestock-mf-analytics.git
cd bluestock-mf-analytics
```

### 2. Create & Activate a Virtual Environment and Install Dependencies

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Run the Jupyter Notebooks

Launch Jupyter Notebook from the project root and open any notebook in `notebooks/`:

```bash
jupyter notebook
```

### 4. Run the CLI Fund Recommender

Pass the `--risk` flag (`low`, `moderate`, or `high`) or run interactively without arguments:

```bash
python recommender.py --risk moderate
```

```bash
python recommender.py
```

### 5. Open the Power BI Dashboard

1. Install **Power BI Desktop** (Windows).
2. Open `dashboard/bluestock_mf_dashboard.pbix`.
3. If prompted for data source paths, update the folder path parameter/source settings to point to your local `data/processed/` directory and click **Refresh**.
