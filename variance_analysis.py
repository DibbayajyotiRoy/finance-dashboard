"""Variance analysis: budget vs actual decomposition and waterfall bridges."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from kpi_engine import DA_PCT_OF_REVENUE


def _status(row: pd.Series) -> str:
    if pd.isna(row["variance_pct"]):
        return "—"
    if abs(row["variance_pct"]) < 0.02:
        return "On track"
    return "Over plan" if row["variance"] > 0 else "Under plan"


def variance_by(
    fact: pd.DataFrame, by: str, category: str | None = None
) -> pd.DataFrame:
    """Aggregate budget vs actual by a dimension, optionally filtered to one P&L category.

    Filter by `category` (Revenue / COGS / OpEx) when the dimension mixes
    line types — e.g., `by="department"` would otherwise blend revenue
    (booked to Sales) with cost-center spend.
    """
    if category is not None:
        fact = fact[fact.account_category == category]
    g = (
        fact.groupby(by)
        .agg(budget=("budget", "sum"), actual=("actual", "sum"))
        .reset_index()
    )
    g["variance"] = g["actual"] - g["budget"]
    g["variance_pct"] = g["variance"] / g["budget"].replace(0, pd.NA)
    g["status"] = g.apply(_status, axis=1)
    return g.sort_values("variance", key=lambda s: s.abs(), ascending=False).reset_index(drop=True)


def ebitda_bridge(fact: pd.DataFrame) -> tuple[pd.DataFrame, go.Figure]:
    """Budget EBITDA → Actual EBITDA, decomposed by P&L line.

    A real management-pack waterfall: starts at Budget EBITDA, applies each
    delta (revenue / COGS / each OpEx department), lands at Actual EBITDA.
    """
    rev_b = fact[fact.account_category == "Revenue"]["budget"].sum()
    rev_a = fact[fact.account_category == "Revenue"]["actual"].sum()
    cogs_b = fact[fact.account_category == "COGS"]["budget"].sum()
    cogs_a = fact[fact.account_category == "COGS"]["actual"].sum()
    opex_b = fact[fact.account_category == "OpEx"].groupby("department")["budget"].sum()
    opex_a = fact[fact.account_category == "OpEx"].groupby("department")["actual"].sum()

    ebit_b = rev_b - cogs_b - opex_b.sum()
    ebit_a = rev_a - cogs_a - opex_a.sum()
    ebitda_b = ebit_b + rev_b * DA_PCT_OF_REVENUE
    ebitda_a = ebit_a + rev_a * DA_PCT_OF_REVENUE

    steps: list[tuple[str, float, str]] = [
        ("Budget EBITDA", ebitda_b, "total"),
        ("Δ Revenue", rev_a - rev_b, "relative"),
        ("Δ COGS", -(cogs_a - cogs_b), "relative"),
    ]
    for dept in opex_a.index:
        delta = -(opex_a.get(dept, 0) - opex_b.get(dept, 0))
        steps.append((f"Δ {dept}", delta, "relative"))
    steps.append(("Δ D&A", (rev_a - rev_b) * DA_PCT_OF_REVENUE, "relative"))
    steps.append(("Actual EBITDA", ebitda_a, "total"))

    bridge_df = pd.DataFrame(steps, columns=["label", "value", "measure"])
    fig = go.Figure(
        go.Waterfall(
            x=bridge_df["label"],
            y=bridge_df["value"],
            measure=bridge_df["measure"],
            textposition="outside",
            text=[f"${v/1_000_000:.2f}M" for v in bridge_df["value"]],
            connector={"line": {"color": "#aaa"}},
            increasing={"marker": {"color": "#2e8b57"}},
            decreasing={"marker": {"color": "#c0392b"}},
            totals={"marker": {"color": "#1f77b4"}},
        )
    )
    fig.update_layout(
        title="EBITDA Bridge: Budget → Actual",
        showlegend=False,
        height=520,
        margin=dict(l=20, r=20, t=60, b=40),
        yaxis_title="USD",
    )
    return bridge_df, fig


def revenue_mix_bridge(fact: pd.DataFrame) -> tuple[pd.DataFrame, go.Figure]:
    """Revenue variance decomposed by entity (mix contribution)."""
    rev = fact[fact.account_category == "Revenue"]
    by_entity = (
        rev.groupby("entity")
        .agg(budget=("budget", "sum"), actual=("actual", "sum"))
    )
    by_entity["variance"] = by_entity["actual"] - by_entity["budget"]
    total_b = by_entity["budget"].sum()
    total_a = by_entity["actual"].sum()

    steps: list[tuple[str, float, str]] = [("Budget Revenue", total_b, "total")]
    for entity, row in by_entity.iterrows():
        steps.append((f"Δ {entity}", row["variance"], "relative"))
    steps.append(("Actual Revenue", total_a, "total"))

    bridge_df = pd.DataFrame(steps, columns=["label", "value", "measure"])
    fig = go.Figure(
        go.Waterfall(
            x=bridge_df["label"],
            y=bridge_df["value"],
            measure=bridge_df["measure"],
            textposition="outside",
            text=[f"${v/1_000_000:.2f}M" for v in bridge_df["value"]],
            increasing={"marker": {"color": "#2e8b57"}},
            decreasing={"marker": {"color": "#c0392b"}},
            totals={"marker": {"color": "#1f77b4"}},
            connector={"line": {"color": "#aaa"}},
        )
    )
    fig.update_layout(
        title="Revenue Variance by Entity",
        showlegend=False,
        height=440,
        margin=dict(l=20, r=20, t=60, b=40),
        yaxis_title="USD",
    )
    return bridge_df, fig
