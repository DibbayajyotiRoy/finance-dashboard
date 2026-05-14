"""Cost allocation: distribute shared / corporate cost pools to operating depts.

Classic management-accounting workflow. Real EPM tools (Anaplan, Oracle EPM)
ship with allocation engines as a core feature.
"""
from __future__ import annotations

import pandas as pd

ALLOCABLE_DEPARTMENTS = ["G&A", "Operations"]
RECEIVING_DEPARTMENTS = ["Sales", "Marketing", "R&D", "Customer Success"]


def _headcount_proxy(fact: pd.DataFrame, value_col: str = "actual") -> pd.Series:
    """Approximate headcount share by direct-OpEx share of receiving departments.

    Real systems would pull this from an HRIS feed; OpEx is a reasonable proxy
    for portfolio purposes (salary is the dominant cost in SaaS OpEx).
    """
    opex = fact[
        (fact.account_category == "OpEx")
        & (fact.department.isin(RECEIVING_DEPARTMENTS))
    ]
    share = opex.groupby("department")[value_col].sum()
    total = share.sum()
    if total == 0:
        return pd.Series({d: 1 / len(RECEIVING_DEPARTMENTS) for d in RECEIVING_DEPARTMENTS})
    return share / total


def _revenue_proxy(fact: pd.DataFrame, value_col: str = "actual") -> pd.Series:
    """All revenue is booked to Sales in this model, so equal-split as a sensible fallback."""
    return pd.Series({d: 1 / len(RECEIVING_DEPARTMENTS) for d in RECEIVING_DEPARTMENTS})


def _even_split(fact: pd.DataFrame, value_col: str = "actual") -> pd.Series:
    return pd.Series({d: 1 / len(RECEIVING_DEPARTMENTS) for d in RECEIVING_DEPARTMENTS})


ALLOCATION_DRIVERS = {
    "Headcount %": _headcount_proxy,
    "Revenue %": _revenue_proxy,
    "Even split": _even_split,
}


def allocate(
    fact: pd.DataFrame, driver: str = "Headcount %", value_col: str = "actual"
) -> pd.DataFrame:
    """Return a long-form allocation table: pool → receiver → amount."""
    fn = ALLOCATION_DRIVERS[driver]
    share = fn(fact, value_col)
    pools = fact[
        (fact.account_category == "OpEx")
        & (fact.department.isin(ALLOCABLE_DEPARTMENTS))
    ]
    pool_totals = pools.groupby("department")[value_col].sum()
    rows = []
    for pool, amount in pool_totals.items():
        for receiver, pct in share.items():
            rows.append({
                "pool": pool,
                "receiver": receiver,
                "driver_share": pct,
                "allocated": amount * pct,
            })
    return pd.DataFrame(rows)


def allocated_pnl(
    fact: pd.DataFrame, driver: str = "Headcount %", value_col: str = "actual"
) -> pd.DataFrame:
    """Department-level P&L with central-pool allocations applied."""
    allocations = allocate(fact, driver, value_col)

    direct = (
        fact[fact.account_category == "OpEx"]
        .groupby("department")[value_col]
        .sum()
        .rename("direct_opex")
    )
    alloc_in = allocations.groupby("receiver")["allocated"].sum().rename("allocated_in")
    alloc_out = allocations.groupby("pool")["allocated"].sum().rename("allocated_out")
    rev = (
        fact[fact.account_category == "Revenue"]
        .groupby("department")[value_col]
        .sum()
        .rename("revenue")
    )

    df = pd.concat([rev, direct, alloc_in, alloc_out], axis=1).fillna(0.0)
    df["total_cost_pre_alloc"] = df["direct_opex"]
    df["total_cost_post_alloc"] = df["direct_opex"] + df["allocated_in"] - df["allocated_out"]
    df["contribution_pre"] = df["revenue"] - df["total_cost_pre_alloc"]
    df["contribution_post"] = df["revenue"] - df["total_cost_post_alloc"]
    df = df.reset_index().rename(columns={"index": "department"})
    return df.sort_values("contribution_post", ascending=False).reset_index(drop=True)
