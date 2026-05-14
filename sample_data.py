"""Generate a believable FY2025 fact table for TechCo Inc., a B2B SaaS company.

Story embedded in the data so AI commentary has something interesting to say:
  * Revenue beat budget by ~+3%, driven by stronger US Subscription growth.
  * EMEA missed by ~-2% from FX headwind.
  * EBITDA came in around 12% margin vs 15% budget — a miss — driven by:
      - Marketing overspend in Q3 (Aug/Sep campaign push, +~70% in those months)
      - R&D headcount ramp earlier than planned (June onward, +~15%)
  * G&A came in slightly under budget (~-2%).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)

ENTITIES_MIX = {"US": 0.55, "EMEA": 0.30, "APAC": 0.15}
PERIODS = pd.date_range("2025-01-31", "2025-12-31", freq="ME")


def _months_grow(base: float, growth: float = 0.012) -> np.ndarray:
    factor = (1 + growth) ** np.arange(len(PERIODS))
    return base * factor


def _build_revenue() -> pd.DataFrame:
    rows = []
    annual_budget = 120_000_000
    for entity, share in ENTITIES_MIX.items():
        annual_entity = annual_budget * share
        base_monthly = annual_entity / 12 / 1.066
        budget_path = _months_grow(base_monthly)
        for product, prod_share, gl in [
            ("Subscription", 0.85, "4000-SUB"),
            ("Professional Services", 0.15, "4100-PS"),
        ]:
            budget_amt = budget_path * prod_share
            if entity == "US":
                multiplier = 1.05 if product == "Subscription" else 1.02
            elif entity == "EMEA":
                multiplier = 0.98
            else:
                multiplier = 1.01
            noise = 1 + RNG.normal(0, 0.015, len(PERIODS))
            actual_amt = budget_amt * multiplier * noise
            prior_amt = budget_amt * 0.85
            for i, p in enumerate(PERIODS):
                rows.append({
                    "period": p,
                    "entity": entity,
                    "department": "Sales",
                    "account_category": "Revenue",
                    "account": product,
                    "gl_code": gl,
                    "budget": round(budget_amt[i], 2),
                    "actual": round(actual_amt[i], 2),
                    "prior_year": round(prior_amt[i], 2),
                })
    return pd.DataFrame(rows)


def _build_cogs() -> pd.DataFrame:
    rows = []
    annual_revenue = 120_000_000
    annual_cogs = annual_revenue * 0.25
    for entity, share in ENTITIES_MIX.items():
        entity_cogs_annual = annual_cogs * share
        base = entity_cogs_annual / 12 / 1.066
        path = _months_grow(base)
        for account, acc_share, gl in [
            ("Hosting", 0.60, "5000-HST"),
            ("Customer Support", 0.40, "5100-SUP"),
        ]:
            budget_amt = path * acc_share
            noise = 1 + RNG.normal(0.005, 0.02, len(PERIODS))
            actual_amt = budget_amt * noise
            prior_amt = budget_amt * 0.85
            for i, p in enumerate(PERIODS):
                rows.append({
                    "period": p,
                    "entity": entity,
                    "department": "Operations",
                    "account_category": "COGS",
                    "account": account,
                    "gl_code": gl,
                    "budget": round(budget_amt[i], 2),
                    "actual": round(actual_amt[i], 2),
                    "prior_year": round(prior_amt[i], 2),
                })
    return pd.DataFrame(rows)


def _build_opex() -> pd.DataFrame:
    rows = []
    dept_order = ["Sales", "Marketing", "R&D", "G&A", "Customer Success", "Operations"]
    department_specs = [
        ("Sales", 18_000_000, lambda i: 1.0 + RNG.normal(0, 0.02)),
        ("Marketing", 14_000_000, lambda i: 1.0 + (0.70 if i in (7, 8) else 0.0) + RNG.normal(0, 0.03)),
        ("R&D", 24_000_000, lambda i: 1.0 + (0.15 if i >= 5 else 0.0) + RNG.normal(0, 0.02)),
        ("G&A", 8_000_000, lambda i: 0.98 + RNG.normal(0, 0.015)),
        ("Customer Success", 6_000_000, lambda i: 1.0 + RNG.normal(0, 0.02)),
        ("Operations", 4_000_000, lambda i: 1.0 + RNG.normal(0, 0.02)),
    ]
    for dept, annual_budget, multiplier in department_specs:
        base = annual_budget / 12 / 1.066
        path = _months_grow(base)
        gl = f"6{dept_order.index(dept)}00-OPX"
        for entity, share in ENTITIES_MIX.items():
            entity_path = path * share
            account = f"{dept} OpEx"
            for i, p in enumerate(PERIODS):
                b = entity_path[i]
                a = b * max(multiplier(i), 0.4)
                pr = b * 0.85
                rows.append({
                    "period": p,
                    "entity": entity,
                    "department": dept,
                    "account_category": "OpEx",
                    "account": account,
                    "gl_code": gl,
                    "budget": round(b, 2),
                    "actual": round(a, 2),
                    "prior_year": round(pr, 2),
                })
    return pd.DataFrame(rows)


def generate(out_path: Path) -> Path:
    fact = pd.concat([_build_revenue(), _build_cogs(), _build_opex()], ignore_index=True)
    fact = fact.sort_values(
        ["period", "entity", "account_category", "department", "account"]
    ).reset_index(drop=True)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    schema = pd.DataFrame({
        "Field": ["period", "entity", "department", "account_category", "account",
                  "gl_code", "budget", "actual", "prior_year"],
        "Description": [
            "Month-end date",
            "Reporting entity (US / EMEA / APAC)",
            "Department / cost center",
            "Revenue, COGS, or OpEx",
            "GL account name",
            "GL code (chart-of-accounts identifier)",
            "Budgeted amount in USD",
            "Actual amount in USD",
            "Prior-year same-period actual in USD",
        ],
    })

    with pd.ExcelWriter(out_path, engine="openpyxl") as xw:
        fact.to_excel(xw, sheet_name="fact", index=False)
        schema.to_excel(xw, sheet_name="schema", index=False)
    return out_path


if __name__ == "__main__":
    out = Path(__file__).parent / "data" / "sample_data.xlsx"
    generate(out)
    print(f"Wrote {out}")
