"""Load cleaned CSV datasets into SQLite star-schema database (bluestock_mf.db)."""

from pathlib import Path
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, event, text

PROJECT_ROOT = Path(__file__).resolve().parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"
DB_PATH = PROJECT_ROOT / "bluestock_mf.db"


def build_dim_date(dfs: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Build dim_date from all unique YYYY-MM-DD dates across time-series datasets."""
    date_sources = [
        dfs["nav_history"]["date"],
        dfs["investor_transactions"]["transaction_date"],
        dfs["aum_by_fund_house"]["date"],
        dfs["portfolio_holdings"]["portfolio_date"],
        dfs["benchmark_indices"]["date"],
    ]
    all_dates = pd.Series(pd.concat(date_sources, ignore_index=True).dropna().unique())
    parsed = pd.to_datetime(all_dates, format="%Y-%m-%d").sort_values().reset_index(drop=True)

    dim_date = pd.DataFrame(
        {
            "date": parsed.dt.strftime("%Y-%m-%d"),
            "year": parsed.dt.year.astype(int),
            "quarter": parsed.dt.quarter.astype(int),
            "month": parsed.dt.month.astype(int),
            "month_name": parsed.dt.strftime("%B"),
            "year_month": parsed.dt.strftime("%Y-%m"),
            "day": parsed.dt.day.astype(int),
            "day_of_week": parsed.dt.strftime("%A"),
            "is_weekend": parsed.dt.dayofweek.isin([5, 6]).astype(int),
        }
    )
    return dim_date


def main() -> int:
    if DB_PATH.exists():
        DB_PATH.unlink()

    # Initialize schema with sqlite3 executescript (supports multi-statement DDL + PRAGMA)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(schema_sql)

    engine = create_engine(f"sqlite:///{DB_PATH.as_posix()}")

    @event.listens_for(engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON;")
        cursor.close()

    csv_names = [
        "fund_master",
        "nav_history",
        "aum_by_fund_house",
        "monthly_sip_inflows",
        "category_inflows",
        "industry_folio_count",
        "scheme_performance",
        "investor_transactions",
        "portfolio_holdings",
        "benchmark_indices",
    ]
    dfs = {name: pd.read_csv(PROCESSED_DIR / f"{name}.csv", low_memory=False) for name in csv_names}
    dim_date_df = build_dim_date(dfs)

    table_mapping = [
        ("dim_fund", dfs["fund_master"]),
        ("dim_date", dim_date_df),
        ("fact_nav", dfs["nav_history"]),
        ("fact_transactions", dfs["investor_transactions"]),
        ("fact_performance", dfs["scheme_performance"]),
        ("fact_aum", dfs["aum_by_fund_house"]),
        ("monthly_sip_inflows", dfs["monthly_sip_inflows"]),
        ("category_inflows", dfs["category_inflows"]),
        ("industry_folio_count", dfs["industry_folio_count"]),
        ("portfolio_holdings", dfs["portfolio_holdings"]),
        ("benchmark_indices", dfs["benchmark_indices"]),
    ]

    print("=" * 80)
    print(f"LOADING DATA INTO SQLITE: {DB_PATH.name}")
    print("=" * 80)

    all_matched = True
    with engine.begin() as conn:
        for table_name, df in table_mapping:
            df.to_sql(table_name, con=conn, if_exists="append", index=False, chunksize=5000)

    with engine.connect() as conn:
        for table_name, df in table_mapping:
            db_count = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}")).scalar_one()
            csv_count = len(df)
            status = "MATCH" if db_count == csv_count else "MISMATCH"
            if db_count != csv_count:
                all_matched = False
            print(f"  {table_name:<25} | Source: {csv_count:>8,} | SQLite: {db_count:>8,} | {status}")

    print("=" * 80)
    if all_matched:
        print("100% row count match verified across all 11 tables (6 star-schema + 5 supplementary).")
        return 0
    print("WARNING: Row count mismatch detected!")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
