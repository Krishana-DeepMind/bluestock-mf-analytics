-- Bluestock Mutual Fund Analytics - 10 Analytical SQLite Queries
-- Database: bluestock_mf.db

-- ============================================================================
-- Query 1: Top 5 Funds by AUM
-- ============================================================================
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.sub_category,
    f.plan,
    p.aum_crore,
    p.morningstar_rating
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.aum_crore DESC
LIMIT 5;

-- ============================================================================
-- Query 2: Average NAV per Month
-- ============================================================================
SELECT
    d.year_month,
    COUNT(DISTINCT n.amfi_code) AS active_schemes,
    ROUND(AVG(n.nav), 4) AS avg_nav,
    ROUND(MIN(n.nav), 4) AS min_nav,
    ROUND(MAX(n.nav), 4) AS max_nav
FROM fact_nav n
JOIN dim_date d ON n.date = d.date
GROUP BY d.year_month
ORDER BY d.year_month;

-- ============================================================================
-- Query 3: SIP YoY Growth Over Time
-- ============================================================================
SELECT
    month,
    sip_inflow_crore,
    active_sip_accounts_crore,
    sip_aum_lakh_crore,
    yoy_growth_pct
FROM monthly_sip_inflows
ORDER BY month;

-- ============================================================================
-- Query 4: Investor Transactions by State
-- ============================================================================
SELECT
    state,
    COUNT(*) AS txn_count,
    ROUND(SUM(amount_inr), 2) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS avg_amount_inr,
    SUM(CASE WHEN transaction_type = 'SIP' THEN 1 ELSE 0 END) AS sip_count,
    SUM(CASE WHEN transaction_type = 'Redemption' THEN 1 ELSE 0 END) AS redemption_count
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_inr DESC;

-- ============================================================================
-- Query 5: Funds with Expense Ratio Less Than 1%
-- ============================================================================
SELECT
    f.amfi_code,
    f.scheme_name,
    f.fund_house,
    f.category,
    f.sub_category,
    f.plan,
    f.expense_ratio_pct,
    p.return_3yr_pct,
    p.aum_crore
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
WHERE f.expense_ratio_pct < 1.0
ORDER BY f.expense_ratio_pct ASC, p.aum_crore DESC;

-- ============================================================================
-- Query 6: Category & Sub-Category Average Returns and Sharpe Ratio
-- ============================================================================
SELECT
    f.category,
    f.sub_category,
    COUNT(*) AS scheme_count,
    ROUND(AVG(p.return_1yr_pct), 2) AS avg_return_1yr_pct,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_return_3yr_pct,
    ROUND(AVG(p.return_5yr_pct), 2) AS avg_return_5yr_pct,
    ROUND(AVG(p.sharpe_ratio), 2) AS avg_sharpe_ratio
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
GROUP BY f.category, f.sub_category
ORDER BY avg_return_3yr_pct DESC;

-- ============================================================================
-- Query 7: Transaction Volume & Value by Type (SIP vs Lumpsum vs Redemption)
-- ============================================================================
SELECT
    transaction_type,
    COUNT(*) AS txn_count,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM fact_transactions), 2) AS pct_of_txns,
    ROUND(SUM(amount_inr) / 10000000.0, 2) AS total_amount_crore,
    ROUND(AVG(amount_inr), 2) AS avg_ticket_size_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_crore DESC;

-- ============================================================================
-- Query 8: Risk-Grade Distribution of Schemes
-- ============================================================================
SELECT
    f.risk_category,
    COUNT(*) AS scheme_count,
    ROUND(AVG(p.aum_crore), 2) AS avg_aum_crore,
    ROUND(AVG(p.return_3yr_pct), 2) AS avg_return_3yr_pct,
    ROUND(AVG(p.std_dev_ann_pct), 2) AS avg_std_dev_pct,
    ROUND(AVG(p.max_drawdown_pct), 2) AS avg_max_drawdown_pct
FROM dim_fund f
JOIN fact_performance p ON f.amfi_code = p.amfi_code
GROUP BY f.risk_category
ORDER BY scheme_count DESC;

-- ============================================================================
-- Query 9: Top 10 Schemes by 3-Year Return with Positive Alpha
-- ============================================================================
SELECT
    f.amfi_code,
    f.scheme_name,
    f.plan,
    f.sub_category,
    p.return_3yr_pct,
    p.return_5yr_pct,
    p.benchmark_3yr_pct,
    p.alpha,
    p.sharpe_ratio
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
WHERE p.alpha > 0
ORDER BY p.return_3yr_pct DESC, p.return_5yr_pct DESC
LIMIT 10;

-- ============================================================================
-- Query 10: Monthly Investor Transaction Trends (SIP vs Lumpsum vs Redemption)
-- ============================================================================
SELECT
    d.year_month,
    COUNT(*) AS total_txns,
    ROUND(SUM(CASE WHEN t.transaction_type = 'SIP' THEN t.amount_inr ELSE 0 END) / 10000000.0, 2) AS sip_crore,
    ROUND(SUM(CASE WHEN t.transaction_type = 'Lumpsum' THEN t.amount_inr ELSE 0 END) / 10000000.0, 2) AS lumpsum_crore,
    ROUND(SUM(CASE WHEN t.transaction_type = 'Redemption' THEN t.amount_inr ELSE 0 END) / 10000000.0, 2) AS redemption_crore,
    ROUND(SUM(CASE WHEN t.transaction_type IN ('SIP', 'Lumpsum') THEN t.amount_inr ELSE -t.amount_inr END) / 10000000.0, 2) AS net_flow_crore
FROM fact_transactions t
JOIN dim_date d ON t.transaction_date = d.date
GROUP BY d.year_month
ORDER BY d.year_month;
