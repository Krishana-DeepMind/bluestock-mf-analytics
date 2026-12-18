"""Fetch live NAV history from api.mfapi.in for 6 large-cap mutual fund schemes."""

from pathlib import Path
import sys
import pandas as pd
import requests

SCHEMES = {
    125497: "HDFC Top 100 Direct",
    119551: "SBI Bluechip",
    120503: "ICICI Bluechip",
    118632: "Nippon Large Cap",
    119092: "Axis Bluechip",
    120841: "Kotak Bluechip",
}

API_URL = "https://api.mfapi.in/mf/{scheme_code}"
RAW_DIR = Path(__file__).resolve().parent / "data" / "raw"
COMBINED_FILE = RAW_DIR / "live_nav_all_6_schemes.csv"


def fetch_scheme_nav(scheme_code: int, label: str, timeout: int = 30) -> pd.DataFrame:
    """Fetch and parse NAV JSON for a single scheme from api.mfapi.in."""
    url = API_URL.format(scheme_code=scheme_code)
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    payload = response.json()

    meta = payload.get("meta") or {}
    records = payload.get("data") or []
    if not records:
        raise ValueError(f"No NAV records returned for scheme {scheme_code} ({label})")

    df = pd.DataFrame(records)
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

    df["scheme_code"] = str(meta.get("scheme_code", scheme_code))
    df["scheme_name"] = meta.get("scheme_name", label)
    df["fund_house"] = meta.get("fund_house")
    df["scheme_type"] = meta.get("scheme_type")
    df["scheme_category"] = meta.get("scheme_category")
    df["scheme_label"] = label

    cols = [
        "scheme_code",
        "scheme_label",
        "scheme_name",
        "fund_house",
        "scheme_type",
        "scheme_category",
        "date",
        "nav",
    ]
    df = df[cols].sort_values("date").reset_index(drop=True)
    return df


def main() -> int:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    all_frames: list[pd.DataFrame] = []
    failed: list[tuple[int, str, str]] = []

    print(f"Fetching live NAV data for {len(SCHEMES)} schemes into {RAW_DIR}...")
    for scheme_code, label in SCHEMES.items():
        try:
            df = fetch_scheme_nav(scheme_code, label)
            out_path = RAW_DIR / f"live_nav_{scheme_code}.csv"
            df.to_csv(out_path, index=False)
            all_frames.append(df)

            min_date = df["date"].min().strftime("%Y-%m-%d") if df["date"].notna().any() else "N/A"
            max_date = df["date"].max().strftime("%Y-%m-%d") if df["date"].notna().any() else "N/A"
            print(f"  [OK] {scheme_code} ({label}): {len(df)} rows | {min_date} to {max_date} -> {out_path.name}")
        except Exception as exc:
            failed.append((scheme_code, label, str(exc)))
            print(f"  [FAIL] {scheme_code} ({label}): {exc}", file=sys.stderr)

    if not all_frames:
        print("No scheme data was fetched.", file=sys.stderr)
        return 1

    combined = pd.concat(all_frames, ignore_index=True)
    combined.to_csv(COMBINED_FILE, index=False)
    print(f"\nCombined CSV saved: {COMBINED_FILE.name} ({len(combined)} total rows)")

    if failed:
        print(f"\nCompleted with {len(failed)} failure(s).", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

