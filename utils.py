"""Shared helpers: data loading, formatting, session-state init."""
from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).parent / "data"
SAMPLE_DATA_PATH = DATA_DIR / "sample_data.xlsx"


def ensure_sample_data() -> Path:
    if not SAMPLE_DATA_PATH.exists():
        from sample_data import generate

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        generate(SAMPLE_DATA_PATH)
    return SAMPLE_DATA_PATH


def load_fact_table(source: Path | io.BytesIO) -> pd.DataFrame:
    df = pd.read_excel(source, sheet_name="fact")
    df["period"] = pd.to_datetime(df["period"]) + pd.offsets.MonthEnd(0)
    return df


def fmt_money(x: float, currency: str = "$") -> str:
    if pd.isna(x):
        return "-"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1_000_000_000:
        return f"{sign}{currency}{x/1_000_000_000:.2f}B"
    if x >= 1_000_000:
        return f"{sign}{currency}{x/1_000_000:.2f}M"
    if x >= 1_000:
        return f"{sign}{currency}{x/1_000:.1f}K"
    return f"{sign}{currency}{x:,.0f}"


def fmt_pct(x: float, decimals: int = 1) -> str:
    if pd.isna(x):
        return "-"
    return f"{x*100:.{decimals}f}%"


def pct_change(actual: float, baseline: float) -> float:
    if baseline == 0 or pd.isna(baseline):
        return float("nan")
    return (actual - baseline) / baseline


def init_session_state() -> None:
    st.session_state.setdefault("fact", None)
    st.session_state.setdefault("data_source", "sample")
