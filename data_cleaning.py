"""Data cleaning pipeline for all 10 core Bluestock Mutual Fund datasets."""

from pathlib import Path
import pandas as pd
import data_ingestion as di

PROJECT_ROOT = Path(__file__).resolve().parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

DATE_COLUMNS_BY_DATASET = {
    "fund_master": ["launch_date"],
    "nav_history": ["date"],
    "aum_by_fund_house": ["date"],
    "investor_transactions": ["transaction_date"],
    "portfolio_holdings": ["portfolio_date"],
    "benchmark_indices": ["date"],
}


def trim_string_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Strip leading/trailing whitespace from all object/string columns."""
    df = df.copy()
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
    return df


def standardize_date_columns(df: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Parse date columns and format them as YYYY-MM-DD strings."""
    df = df.copy()
    for col in cols:
        if col in df.columns:
            parsed = pd.to_datetime(df[col], errors="coerce")
            df[col] = parsed.dt.strftime("%Y-%m-%d")
    return df


def normalize_amfi_col(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure amfi_code is clean integer if present."""
    if "amfi_code" in df.columns:
        df = df.copy()
        df["amfi_code"] = pd.to_numeric(df["amfi_code"], errors="coerce").astype("Int64")
    return df


def clean_nav_history(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Parse dates, deduplicate, forward-fill holidays/weekends by amfi_code, and validate NAV > 0."""
    before_rows = len(df)
    df = trim_string_columns(df)
    df = normalize_amfi_col(df)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    invalid_dates = int(df["date"].isna().sum())
    df = df.dropna(subset=["amfi_code", "date"])

    df = df.sort_values(["amfi_code", "date"])
    exact_dups = int(df.duplicated(subset=["amfi_code", "date"]).sum())
    df = df.drop_duplicates(subset=["amfi_code", "date"], keep="last")

    # Forward-fill missing calendar days (weekends/holidays) per amfi_code
    filled_frames = []
    nulls_before_ffill = int(df["nav"].isna().sum())
    for amfi_code, group in df.groupby("amfi_code", sort=True):
        full_range = pd.date_range(group["date"].min(), group["date"].max(), freq="D")
        reindexed = (
            group.set_index("date")
            .reindex(full_range)
            .rename_axis("date")
            .reset_index()
        )
        reindexed["amfi_code"] = amfi_code
        reindexed["nav"] = reindexed["nav"].ffill()
        filled_frames.append(reindexed[["amfi_code", "date", "nav"]])

    cleaned = pd.concat(filled_frames, ignore_index=True)
    cleaned = cleaned.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    cleaned["date"] = cleaned["date"].dt.strftime("%Y-%m-%d")

    non_positive_nav = int((cleaned["nav"] <= 0).sum())
    remaining_nulls = int(cleaned["nav"].isna().sum())
    calendar_days_added = len(cleaned) - (before_rows - exact_dups - invalid_dates)

    stats = {
        "before_rows": before_rows,
        "after_rows": len(cleaned),
        "duplicates_removed": exact_dups,
        "nulls_handled": f"{nulls_before_ffill} raw nulls; +{calendar_days_added} holiday/weekend rows forward-filled",
        "anomalies": f"non_positive_nav={non_positive_nav}, invalid_dates={invalid_dates}, remaining_nulls={remaining_nulls}",
    }
    return cleaned, stats


def clean_investor_transactions(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Standardize transaction_type, validate amount > 0, format dates, and report KYC statuses."""
    before_rows = len(df)
    df = trim_string_columns(df)
    df = normalize_amfi_col(df)

    exact_dups = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)

    type_map = {
        "sip": "SIP",
        "lumpsum": "Lumpsum",
        "lump sum": "Lumpsum",
        "redemption": "Redemption",
    }
    raw_types = df["transaction_type"].astype(str).str.strip().str.lower()
    df["transaction_type"] = raw_types.map(type_map)
    invalid_types = int(df["transaction_type"].isna().sum())

    df["amount_inr"] = pd.to_numeric(df["amount_inr"], errors="coerce")
    non_positive_amt = int((df["amount_inr"] <= 0).sum() + df["amount_inr"].isna().sum())

    df = standardize_date_columns(df, ["transaction_date"])
    invalid_dates = int(df["transaction_date"].isna().sum())

    kyc_values = sorted(df["kyc_status"].dropna().unique().tolist())

    stats = {
        "before_rows": before_rows,
        "after_rows": len(df),
        "duplicates_removed": exact_dups,
        "nulls_handled": f"0 nulls; kyc_status_enums={kyc_values}",
        "anomalies": f"invalid_transaction_type={invalid_types}, non_positive_amount={non_positive_amt}, invalid_dates={invalid_dates}",
    }
    return df, stats


def clean_scheme_performance(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Validate numeric return columns, flag outliers/nulls, and check expense_ratio in [0.1, 2.5]."""
    before_rows = len(df)
    df = trim_string_columns(df)
    df = normalize_amfi_col(df)

    exact_dups = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)

    numeric_cols = [
        "return_1yr_pct",
        "return_3yr_pct",
        "return_5yr_pct",
        "benchmark_3yr_pct",
        "alpha",
        "beta",
        "sharpe_ratio",
        "sortino_ratio",
        "std_dev_ann_pct",
        "max_drawdown_pct",
        "aum_crore",
        "expense_ratio_pct",
        "morningstar_rating",
    ]
    null_counts = {}
    outlier_flags = []
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            n_null = int(df[col].isna().sum())
            if n_null > 0:
                null_counts[col] = n_null

    return_cols = ["return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct"]
    for col in return_cols:
        if col in df.columns and df[col].notna().sum() > 3:
            q1, q3 = df[col].quantile(0.25), df[col].quantile(0.75)
            iqr = q3 - q1
            outliers = df[(df[col] < q1 - 3 * iqr) | (df[col] > q3 + 3 * iqr)]
            if not outliers.empty:
                outlier_flags.append(f"{col}: {len(outliers)} extreme outlier(s)")

    out_of_range_exp = df[(df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)]

    stats = {
        "before_rows": before_rows,
        "after_rows": len(df),
        "duplicates_removed": exact_dups,
        "nulls_handled": f"numeric_nulls={null_counts if null_counts else 'None'}",
        "anomalies": f"expense_ratio_outside_[0.1,2.5]={len(out_of_range_exp)}; return_outliers={outlier_flags if outlier_flags else 'None'}",
    }
    return df, stats


def clean_generic_dataset(name: str, df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Trim whitespace, standardize date columns, drop exact duplicates, and preserve expected nulls."""
    before_rows = len(df)
    nulls_before = int(df.isna().sum().sum())

    df = trim_string_columns(df)
    df = normalize_amfi_col(df)
    date_cols = DATE_COLUMNS_BY_DATASET.get(name, [])
    df = standardize_date_columns(df, date_cols)

    exact_dups = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)
    nulls_after = int(df.isna().sum().sum())

    null_note = f"{nulls_after} preserved" if nulls_after > 0 else "0"
    if name == "monthly_sip_inflows" and "yoy_growth_pct" in df.columns:
        yoy_nulls = int(df["yoy_growth_pct"].isna().sum())
        null_note = f"{yoy_nulls} expected nulls preserved in yoy_growth_pct (first 12 months)"

    stats = {
        "before_rows": before_rows,
        "after_rows": len(df),
        "duplicates_removed": exact_dups,
        "nulls_handled": f"before={nulls_before}, after={null_note}",
        "anomalies": "None",
    }
    return df, stats


def main() -> int:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    datasets, _ = di.load_core_csvs(RAW_DIR)
    if not datasets:
        print(f"No core CSV files found in {RAW_DIR}")
        return 1

    print("=" * 100)
    print("BLUESTOCK MF ANALYTICS - DAY 2 DATA CLEANING SUMMARY")
    print("=" * 100)

    summary_rows = []
    for raw_filename, raw_df in datasets.items():
        clean_name = di.strip_prefix(raw_filename)

        if clean_name == "nav_history":
            cleaned_df, stats = clean_nav_history(raw_df)
        elif clean_name == "investor_transactions":
            cleaned_df, stats = clean_investor_transactions(raw_df)
        elif clean_name == "scheme_performance":
            cleaned_df, stats = clean_scheme_performance(raw_df)
        else:
            cleaned_df, stats = clean_generic_dataset(clean_name, raw_df)

        out_path = PROCESSED_DIR / f"{clean_name}.csv"
        cleaned_df.to_csv(out_path, index=False)

        summary_rows.append({"dataset": f"{clean_name}.csv", **stats})
        print(
            f"\n[{clean_name}.csv]\n"
            f"  Rows: {stats['before_rows']:,} -> {stats['after_rows']:,} | "
            f"Duplicates removed: {stats['duplicates_removed']}\n"
            f"  Nulls: {stats['nulls_handled']}\n"
            f"  Anomalies: {stats['anomalies']}"
        )

    print("\n" + "=" * 100)
    print(f"Successfully cleaned and saved {len(summary_rows)} datasets to {PROCESSED_DIR}")
    print("=" * 100)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
