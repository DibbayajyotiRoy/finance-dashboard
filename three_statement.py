"""Simplified three-statement model: P&L → Balance Sheet → Indirect Cash Flow.

Synthesizes BS + CF from the P&L using reasonable SaaS-company ratios. The
point is to demonstrate accounting linkages (a CA/CMA/ACCA-level skill),
not to be a full general-ledger model.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from kpi_engine import DA_PCT_OF_REVENUE, TAX_RATE


@dataclass
class BalanceSheetAssumptions:
    ar_days: int = 45
    ap_days: int = 30
    inventory_days: int = 5
    debt_balance: float = 25_000_000
    ppe_pct_of_revenue: float = 0.10
    opening_retained_earnings: float = 10_000_000
    opening_equity_capital: float = 30_000_000


def income_statement(fact: pd.DataFrame, value_col: str = "actual") -> pd.DataFrame:
    g = fact.groupby("account_category")[value_col].sum()
    rev = float(g.get("Revenue", 0.0))
    cogs = float(g.get("COGS", 0.0))
    opex = float(g.get("OpEx", 0.0))
    gp = rev - cogs
    ebit = gp - opex
    da = rev * DA_PCT_OF_REVENUE
    ebitda = ebit + da
    tax = max(ebit, 0) * TAX_RATE
    ni = ebit - tax
    return pd.DataFrame({
        "Line": ["Revenue", "COGS", "Gross Profit", "Operating Expenses",
                 "EBITDA", "D&A", "EBIT", "Tax", "Net Income"],
        "Amount": [rev, -cogs, gp, -opex, ebitda, -da, ebit, -tax, ni],
    })


def balance_sheet(
    fact: pd.DataFrame,
    assumptions: BalanceSheetAssumptions | None = None,
    value_col: str = "actual",
) -> pd.DataFrame:
    a = assumptions or BalanceSheetAssumptions()
    rev = float(fact[fact.account_category == "Revenue"][value_col].sum())
    cogs = float(fact[fact.account_category == "COGS"][value_col].sum())
    is_ = income_statement(fact, value_col).set_index("Line")["Amount"]
    ni = float(is_.loc["Net Income"])

    ar = rev * a.ar_days / 365
    inventory = cogs * a.inventory_days / 365
    ppe = rev * a.ppe_pct_of_revenue
    ap = cogs * a.ap_days / 365
    debt = a.debt_balance
    retained = a.opening_retained_earnings + ni
    equity_cap = a.opening_equity_capital

    total_liab_eq = ap + debt + retained + equity_cap
    # Cash is the balancing item: real three-statement models plug here.
    cash = total_liab_eq - (ar + inventory + ppe)
    total_assets = cash + ar + inventory + ppe

    return pd.DataFrame({
        "Line": [
            "Cash & Equivalents", "Accounts Receivable", "Inventory",
            "Property, Plant & Equipment", "Total Assets",
            "Accounts Payable", "Long-Term Debt",
            "Retained Earnings", "Share Capital", "Total Liab. & Equity",
            "Check (Assets − L&E)",
        ],
        "Amount": [
            cash, ar, inventory, ppe, total_assets,
            ap, debt, retained, equity_cap, total_liab_eq,
            total_assets - total_liab_eq,
        ],
    })


def cash_flow_indirect(
    fact: pd.DataFrame,
    assumptions: BalanceSheetAssumptions | None = None,
    value_col: str = "actual",
) -> pd.DataFrame:
    a = assumptions or BalanceSheetAssumptions()
    is_ = income_statement(fact, value_col).set_index("Line")["Amount"]
    ni = float(is_.loc["Net Income"])
    da = -float(is_.loc["D&A"])
    rev = float(fact[fact.account_category == "Revenue"][value_col].sum())
    cogs = float(fact[fact.account_category == "COGS"][value_col].sum())

    delta_ar = -(rev * a.ar_days / 365)
    delta_inv = -(cogs * a.inventory_days / 365)
    delta_ap = (cogs * a.ap_days / 365)

    cfo = ni + da + delta_ar + delta_inv + delta_ap
    capex = -(rev * a.ppe_pct_of_revenue * 0.30)
    cfi = capex
    cff = 0.0
    net_change = cfo + cfi + cff

    return pd.DataFrame({
        "Line": [
            "Net Income", "+ D&A", "Δ AR", "Δ Inventory", "Δ AP",
            "Cash from Operations", "Capex", "Cash from Investing",
            "Cash from Financing", "Net Change in Cash",
        ],
        "Amount": [ni, da, delta_ar, delta_inv, delta_ap, cfo, capex, cfi, cff, net_change],
    })
