"""CLI / Interactive Mutual Fund Recommender based on Risk Appetite."""

import argparse
from pathlib import Path
import sys
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# Explicit mapping from 3-tier user risk appetite to the 5 SEBI risk_category grades in fund_master.csv
RISK_MAPPING = {
    "low": ["Low"],
    "moderate": ["Moderate", "Moderately High"],
    "high": ["High", "Very High"],
}


def load_recommendation_data() -> pd.DataFrame:
    """Merge fund_scorecard.csv with var_cvar_report.csv for risk-adjusted recommendations."""
    scorecard = pd.read_csv(PROCESSED_DIR / "fund_scorecard.csv")
    var_cvar = pd.read_csv(PROCESSED_DIR / "var_cvar_report.csv")[["amfi_code", "var_95_pct", "cvar_95_pct"]]
    return scorecard.merge(var_cvar, on="amfi_code", how="left")


def recommend_funds(risk_input: str, top_n: int = 3) -> pd.DataFrame:
    """Filter funds by mapped risk_category and return top N ranked by Sharpe Ratio."""
    key = risk_input.strip().lower()
    if key not in RISK_MAPPING:
        valid = ", ".join(k.capitalize() for k in RISK_MAPPING)
        raise ValueError(f"Invalid risk appetite '{risk_input}'. Choose one of: {valid}.")

    df = load_recommendation_data()
    allowed_grades = RISK_MAPPING[key]
    filtered = df[df["risk_category"].isin(allowed_grades)].copy()
    ranked = filtered.sort_values("sharpe_ratio", ascending=False).head(top_n).reset_index(drop=True)
    return ranked


def main() -> int:
    parser = argparse.ArgumentParser(description="Bluestock Mutual Fund Recommender (Top 3 by Sharpe Ratio)")
    parser.add_argument(
        "--risk",
        type=str,
        default=None,
        help="Risk appetite: Low, Moderate, or High (case-insensitive)",
    )
    args = parser.parse_args()

    risk_input = args.risk
    if risk_input is None:
        try:
            risk_input = input("Enter your risk appetite (Low / Moderate / High): ").strip()
        except EOFError:
            print("Error: No risk appetite provided.", file=sys.stderr)
            return 1

    try:
        recs = recommend_funds(risk_input, top_n=3)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    key = risk_input.strip().lower()
    mapped_grades = RISK_MAPPING[key]
    print("=" * 110)
    print(f"TOP 3 MUTUAL FUND RECOMMENDATIONS | Risk Appetite: {key.capitalize()} (Mapped Grades: {mapped_grades})")
    print("=" * 110)

    display_cols = [
        "amfi_code",
        "scheme_name",
        "fund_house",
        "sub_category",
        "risk_category",
        "sharpe_ratio",
        "cagr_3yr_pct",
        "expense_ratio_pct",
        "var_95_pct",
    ]
    out = recs[display_cols].rename(
        columns={
            "amfi_code": "AMFI Code",
            "scheme_name": "Scheme Name",
            "fund_house": "Fund House",
            "sub_category": "Sub-Category",
            "risk_category": "Risk Grade",
            "sharpe_ratio": "Sharpe Ratio",
            "cagr_3yr_pct": "3Y Return (%)",
            "expense_ratio_pct": "Expense Ratio (%)",
            "var_95_pct": "VaR 95% (%)",
        }
    )
    print(out.to_string(index=False))
    print("=" * 110)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
