"""KPI engine: roll up the fact table to standard FP&A metrics."""
from __future__ import annotations

import pandas as pd

TAX_RATE = 0.25
DA_PCT_OF_REVENUE = 0.03


def _agg(fact: pd.DataFrame, value_col: str) -> dict[str, float]:
    g = fact.groupby("account_category")[value_col].sum().to_dict()
    rev = g.get("Revenue", 0.0)
    cogs = g.get("COGS", 0.0)
    opex = g.get("OpEx", 0.0)
    gp = rev - cogs
    ebit = gp - opex
    da = rev * DA_PCT_OF_REVENUE
    ebitda = ebit + da
    ni = ebit * (1 - TAX_RATE) if ebit > 0 else ebit
    return {
        "revenue": rev,
        "cogs": cogs,
        "gross_profit": gp,
        "gross_margin": gp / rev if rev else float("nan"),
        "opex": opex,
        "ebit": ebit,
        "ebitda": ebitda,
        "ebitda_margin": ebitda / rev if rev else float("nan"),
        "operating_margin": ebit / rev if rev else float("nan"),
        "net_income": ni,
        "net_margin": ni / rev if rev else float("nan"),
        "expense_ratio": opex / rev if rev else float("nan"),
    }


def compute_kpis(fact: pd.DataFrame) -> pd.DataFrame:
    """Compute Budget / Actual / Prior Year KPI rollups."""
    rows = []
    for label, col in [("Budget", "budget"), ("Actual", "actual"), ("Prior Year", "prior_year")]:
        if col not in fact.columns:
            continue
        kpis = _agg(fact, col)
        kpis["scenario"] = label
        rows.append(kpis)
    return pd.DataFrame(rows).set_index("scenario")


def kpi_summary(fact: pd.DataFrame) -> dict:
    """Compact headline KPIs + variance figures for cards and AI prompts."""
    k = compute_kpis(fact)
    rev_b = k.loc["Budget", "revenue"]
    rev_a = k.loc["Actual", "revenue"]
    rev_py = k.loc["Prior Year", "revenue"] if "Prior Year" in k.index else float("nan")
    return {
        "revenue_actual": rev_a,
        "revenue_budget": rev_b,
        "revenue_var_pct": (rev_a - rev_b) / rev_b if rev_b else float("nan"),
        "revenue_yoy_pct": (rev_a - rev_py) / rev_py if rev_py else float("nan"),
        "gross_margin_actual": k.loc["Actual", "gross_margin"],
        "gross_margin_budget": k.loc["Budget", "gross_margin"],
        "ebitda_actual": k.loc["Actual", "ebitda"],
        "ebitda_budget": k.loc["Budget", "ebitda"],
        "ebitda_margin_actual": k.loc["Actual", "ebitda_margin"],
        "ebitda_margin_budget": k.loc["Budget", "ebitda_margin"],
        "opex_actual": k.loc["Actual", "opex"],
        "opex_budget": k.loc["Budget", "opex"],
        "net_income_actual": k.loc["Actual", "net_income"],
        "net_margin_actual": k.loc["Actual", "net_margin"],
    }


def monthly_pnl(fact: pd.DataFrame, value_col: str = "actual") -> pd.DataFrame:
    p = fact.copy()
    p["period"] = pd.to_datetime(p["period"]) + pd.offsets.MonthEnd(0)
    pivot = p.groupby(["period", "account_category"])[value_col].sum().unstack(fill_value=0.0)
    pivot["Gross Profit"] = pivot.get("Revenue", 0) - pivot.get("COGS", 0)
    pivot["Operating Income"] = pivot["Gross Profit"] - pivot.get("OpEx", 0)
    return pivot.reset_index()
