"""Data ingestion, profiling, and AMFI code validation for CSV files in data/raw/."""

from pathlib import Path
import re
import pandas as pd

RAW_DIR = Path(__file__).resolve().parent / "data" / "raw"


def normalize_name(name: str) -> str:
    """Normalize a column or file name for case-insensitive matching."""
    return re.sub(r"[^a-z0-9]+", "_", str(name).strip().lower()).strip("_")


def find_column(df: pd.DataFrame, candidates: list[str], allow_substring: bool = True) -> str | None:
    """Find the first matching column name in df using normalized comparisons."""
    norm_map = {normalize_name(col): col for col in df.columns}
    for cand in candidates:
        norm_cand = normalize_name(cand)
        if norm_cand in norm_map:
            return norm_map[norm_cand]

    if allow_substring:
        for cand in candidates:
            norm_cand = normalize_name(cand)
            for norm_col, orig_col in norm_map.items():
                if norm_cand in norm_col:
                    return orig_col
    return None


def strip_prefix(filename: str) -> str:
    """Strip leading timestamp/UUID/index prefix (e.g. '1788499980509-304c1255-08_') from stem."""
    stem = Path(filename).stem
    cleaned = re.sub(r"^\d+-[0-9a-fA-F]+-(?:\d+_)?", "", stem)
    cleaned = re.sub(r"^\d+_", "", cleaned)
    return cleaned


def extract_order_key(filename: str) -> tuple[int, str]:
    """Sort core CSVs by their embedded 01..10 index when present."""
    stem = Path(filename).stem
    match = re.search(r"-(\d{2})_", stem)
    order = int(match.group(1)) if match else 999
    return (order, strip_prefix(filename))


def find_dataset(datasets: dict[str, pd.DataFrame], keywords: list[str]) -> tuple[str, pd.DataFrame] | tuple[None, None]:
    """Find a loaded dataset by matching normalized suffix keywords after stripping prefixes."""
    for name, df in datasets.items():
        norm_stem = normalize_name(strip_prefix(name))
        if all(kw in norm_stem for kw in keywords):
            return name, df
    return None, None


def load_core_csvs(raw_dir: Path) -> tuple[dict[str, pd.DataFrame], list[str]]:
    """Load the core internship CSVs in data/raw/, excluding live_nav_*.csv files."""
    all_csvs = sorted(raw_dir.glob("*.csv"))
    live_nav_files = [p.name for p in all_csvs if p.name.startswith("live_nav_")]
    core_files = sorted(
        [p for p in all_csvs if not p.name.startswith("live_nav_")],
        key=lambda p: extract_order_key(p.name),
    )

    datasets: dict[str, pd.DataFrame] = {}
    for path in core_files:
        datasets[path.name] = pd.read_csv(path, low_memory=False)
    return datasets, live_nav_files


def profile_datasets(datasets: dict[str, pd.DataFrame], live_nav_files: list[str]) -> None:
    """Print shape, dtypes, head(3), duplicate counts, and missing values per dataset."""
    print("=" * 80)
    print(f"LOADED {len(datasets)} CORE INTERNSHIP CSV DATASET(S) FROM {RAW_DIR}")
    if live_nav_files:
        print(f"(Excluded {len(live_nav_files)} live_nav_*.csv file(s) from core profiling)")
    print("=" * 80)

    for filename, df in datasets.items():
        logical_name = strip_prefix(filename)
        print(f"\n--- {logical_name} ({filename}) ---")
        print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns")
        print("Dtypes:")
        for col, dtype in df.dtypes.items():
            print(f"  {col}: {dtype}")

        dup_count = int(df.duplicated().sum())
        print(f"Duplicate rows: {dup_count}")

        missing = df.isna().sum()
        missing_nonzero = missing[missing > 0]
        if missing_nonzero.empty:
            print("Missing values: None (0 across all columns)")
        else:
            print("Missing values:")
            for col, cnt in missing_nonzero.items():
                print(f"  {col}: {int(cnt)}")

        print("Head (3):")
        print(df.head(3).to_string(index=False))


def inspect_amfi_codes(series: pd.Series) -> None:
    """Print length distribution, numeric check, and sample values for AMFI scheme codes."""
    cleaned = series.dropna().astype(str).str.strip()
    cleaned = cleaned.str.replace(r"\.0$", "", regex=True)
    lengths = cleaned.str.len().value_counts().sort_index().to_dict()
    is_numeric = cleaned.str.fullmatch(r"\d+").all() if not cleaned.empty else False
    samples = cleaned.drop_duplicates().head(10).tolist()

    print("\nAMFI Scheme Code Format:")
    print(f"  Non-null count: {len(cleaned)}")
    print(f"  Unique count: {cleaned.nunique()}")
    print(f"  Length distribution: {lengths}")
    print(f"  All numeric digits: {is_numeric}")
    print(f"  Sample values: {samples}")


def normalize_amfi_series(series: pd.Series) -> set[str]:
    """Normalize AMFI codes to stripped strings without trailing .0."""
    cleaned = series.dropna().astype(str).str.strip()
    cleaned = cleaned.str.replace(r"\.0$", "", regex=True)
    return set(cleaned[cleaned != ""])


def explore_fund_master(fund_master_name: str, df: pd.DataFrame) -> str | None:
    """Explore unique attributes and AMFI code format in fund_master."""
    print("\n" + "=" * 80)
    print(f"EXPLORING FUND MASTER: {fund_master_name}")
    print("=" * 80)

    attribute_candidates = {
        "Fund Houses": ["fund_house", "amc_name", "amc", "fund_family"],
        "Categories": ["category", "scheme_category", "fund_category"],
        "Sub-categories": ["sub_category", "subcategory", "scheme_sub_category", "sub_cat"],
        "Risk Grades": ["risk_grade", "riskometer", "risk_level", "risk_rating", "risk"],
    }

    for label, candidates in attribute_candidates.items():
        col = find_column(df, candidates)
        if col:
            uniques = sorted(df[col].dropna().astype(str).str.strip().unique().tolist())
            print(f"\n{label} (column: '{col}', {len(uniques)} unique):")
            print(f"  {uniques}")
        else:
            print(f"\n{label}: [Column not found]")

    amfi_col = find_column(df, ["amfi_code", "amfi_scheme_code", "scheme_code", "amfi", "scheme_id"])
    if amfi_col:
        print(f"\nDetected AMFI code column in fund_master: '{amfi_col}'")
        inspect_amfi_codes(df[amfi_col])
    else:
        print("\nAMFI code column not found in fund_master.")

    return amfi_col


def validate_amfi_codes(
    fund_master_df: pd.DataFrame,
    fm_amfi_col: str | None,
    nav_history_name: str,
    nav_history_df: pd.DataFrame,
) -> None:
    """Validate whether every AMFI code in fund_master exists in nav_history."""
    print("\n" + "=" * 80)
    print(f"AMFI CODE VALIDATION (fund_master vs {nav_history_name})")
    print("=" * 80)

    if not fm_amfi_col:
        print("Cannot validate: AMFI code column missing in fund_master.")
        return

    nav_amfi_col = find_column(
        nav_history_df,
        ["amfi_code", "amfi_scheme_code", "scheme_code", "amfi", "scheme_id"],
    )
    if not nav_amfi_col:
        print(f"Cannot validate: AMFI code column missing in {nav_history_name}.")
        return

    fm_codes = normalize_amfi_series(fund_master_df[fm_amfi_col])
    nav_codes = normalize_amfi_series(nav_history_df[nav_amfi_col])

    matched = sorted(fm_codes & nav_codes)
    missing = sorted(fm_codes - nav_codes)
    extra = sorted(nav_codes - fm_codes)

    print(f"fund_master AMFI codes ({fm_amfi_col}): {len(fm_codes)}")
    print(f"nav_history AMFI codes ({nav_amfi_col}): {len(nav_codes)}")
    print(f"Matched codes: {len(matched)}")
    print(f"Missing in nav_history: {len(missing)}")
    if missing:
        print(f"  Missing sample (up to 20): {missing[:20]}")
    print(f"Extra in nav_history (not in fund_master): {len(extra)}")
    if extra:
        print(f"  Extra sample (up to 20): {extra[:20]}")


def main() -> int:
    if not RAW_DIR.exists():
        print(f"Raw data directory not found: {RAW_DIR}")
        return 1

    datasets, live_nav_files = load_core_csvs(RAW_DIR)
    if not datasets:
        print(f"No core CSV files found in {RAW_DIR}.")
        return 0

    profile_datasets(datasets, live_nav_files)

    fm_name, fm_df = find_dataset(datasets, ["fund", "master"])
    nav_name, nav_df = find_dataset(datasets, ["nav", "history"])

    if fm_df is not None and fm_name is not None:
        fm_amfi_col = explore_fund_master(fm_name, fm_df)
        if nav_df is not None and nav_name is not None:
            validate_amfi_codes(fm_df, fm_amfi_col, nav_name, nav_df)
        else:
            print("\n[INFO] nav_history CSV not found in data/raw/ — skipping AMFI cross-validation.")
    else:
        print("\n[INFO] fund_master CSV not found in data/raw/ — skipping fund_master exploration and AMFI validation.")
        print("Place your 10 project CSV datasets in data/raw/ and re-run data_ingestion.py.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

