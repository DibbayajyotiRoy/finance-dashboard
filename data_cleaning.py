"""Data cleaning utilities for uploaded finance datasets."""
from __future__ import annotations

import pandas as pd

REQUIRED_COLS = [
    "period", "entity", "department", "account_category",
    "account", "budget", "actual",
]


class SchemaError(ValueError):
    pass


def validate_schema(df: pd.DataFrame) -> None:
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise SchemaError(
            f"Missing required columns: {missing}. "
            f"Found columns: {list(df.columns)}"
        )


def standardize_gl_code(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.upper().str.replace(r"\s+", "", regex=True)


def normalize_dates(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s, errors="coerce") + pd.offsets.MonthEnd(0)


def clean(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    validate_schema(df)
    report: dict = {"input_rows": len(df), "warnings": []}
    df = df.copy()

    df["period"] = normalize_dates(df["period"])
    bad_dates = df["period"].isna().sum()
    if bad_dates:
        report["warnings"].append(f"Dropped {bad_dates} rows with unparseable dates.")
        df = df.dropna(subset=["period"])

    if "gl_code" in df.columns:
        df["gl_code"] = standardize_gl_code(df["gl_code"])
    else:
        df["gl_code"] = "—"

    for col in ("budget", "actual", "prior_year"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    if "prior_year" not in df.columns:
        df["prior_year"] = 0.0

    str_cols = ["entity", "department", "account_category", "account"]
    for c in str_cols:
        df[c] = df[c].astype(str).str.strip()

    before = len(df)
    df = df.drop_duplicates(subset=REQUIRED_COLS)
    dupes = before - len(df)
    if dupes:
        report["warnings"].append(f"Removed {dupes} duplicate rows.")

    valid_categories = {"Revenue", "COGS", "OpEx"}
    bad_cat = ~df["account_category"].isin(valid_categories)
    if bad_cat.any():
        unknown = df.loc[bad_cat, "account_category"].unique().tolist()
        report["warnings"].append(
            f"Found {int(bad_cat.sum())} rows with unrecognized account_category "
            f"({unknown}); these will be excluded from rollups but kept in raw data."
        )

    report["output_rows"] = len(df)
    return df, report
