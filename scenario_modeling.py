"""Driver-based scenario modeling: recompute P&L from key business drivers.

The classic EPM workflow: pick a set of business drivers (price, volume,
cost ratios, department spend growth), apply them to a baseline, and see
the resulting P&L. This mirrors Anaplan / Oracle EPM / SAP BPC patterns.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from kpi_engine import DA_PCT_OF_REVENUE, TAX_RATE


@dataclass
class Drivers:
    price_growth: float = 0.0
    volume_growth: float = 0.0
    cogs_pct_of_revenue: float = 0.25
    sales_growth: float = 0.0
    marketing_growth: float = 0.0
    rd_growth: float = 0.0
    ga_growth: float = 0.0
    cs_growth: float = 0.0
    ops_growth: float = 0.0


PRESETS: dict[str, Drivers] = {
    "Base": Drivers(),
    "Best Case": Drivers(
        price_growth=0.05, volume_growth=0.08, cogs_pct_of_revenue=0.23,
        marketing_growth=-0.05, ga_growth=-0.05,
    ),
    "Worst Case": Drivers(
        price_growth=-0.03, volume_growth=-0.05, cogs_pct_of_revenue=0.28,
        marketing_growth=0.10, rd_growth=0.05,
    ),
}


_DEPT_TO_DRIVER = {
    "Sales": "sales_growth",
    "Marketing": "marketing_growth",
    "R&D": "rd_growth",
    "G&A": "ga_growth",
    "Customer Success": "cs_growth",
    "Operations": "ops_growth",
}


def apply_drivers(
    baseline_fact: pd.DataFrame, drivers: Drivers, value_col: str = "actual"
) -> pd.DataFrame:
    """Apply driver adjustments, returning fact with a `scenario_value` column."""
    df = baseline_fact.copy()
    scen = df[value_col].astype(float).copy()

    rev_mask = df.account_category == "Revenue"
    scen.loc[rev_mask] = (
        df.loc[rev_mask, value_col]
        * (1 + drivers.price_growth)
        * (1 + drivers.volume_growth)
    )

    cogs_mask = df.account_category == "COGS"
    if cogs_mask.any():
        new_rev_total = scen.loc[rev_mask].sum()
        baseline_cogs_total = df.loc[cogs_mask, value_col].sum()
        if baseline_cogs_total > 0:
            scale = (new_rev_total * drivers.cogs_pct_of_revenue) / baseline_cogs_total
            scen.loc[cogs_mask] = df.loc[cogs_mask, value_col] * scale

    opex_mask = df.account_category == "OpEx"
    for dept, attr in _DEPT_TO_DRIVER.items():
        m = opex_mask & (df.department == dept)
        growth = getattr(drivers, attr)
        scen.loc[m] = df.loc[m, value_col] * (1 + growth)

    df["scenario_value"] = scen
    return df


def scenario_pnl(scenario_fact: pd.DataFrame) -> dict[str, float]:
    g = scenario_fact.groupby("account_category")["scenario_value"].sum().to_dict()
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
        "ebitda": ebitda,
        "ebitda_margin": ebitda / rev if rev else float("nan"),
        "operating_margin": ebit / rev if rev else float("nan"),
        "net_income": ni,
        "net_margin": ni / rev if rev else float("nan"),
    }


def compare_scenarios(
    baseline_fact: pd.DataFrame,
    drivers_by_name: dict[str, Drivers],
    value_col: str = "actual",
) -> pd.DataFrame:
    rows = []
    for name, drv in drivers_by_name.items():
        fact = apply_drivers(baseline_fact, drv, value_col)
        pnl = scenario_pnl(fact)
        pnl["scenario"] = name
        rows.append(pnl)
    return pd.DataFrame(rows).set_index("scenario")
