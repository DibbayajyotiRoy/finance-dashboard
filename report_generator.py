"""Excel report generator: board-ready download with KPIs, variance, commentary."""
from __future__ import annotations

import io

import pandas as pd

from kpi_engine import compute_kpis
from variance_analysis import variance_by


def build_excel_report(fact: pd.DataFrame, commentary: str) -> bytes:
    kpis = compute_kpis(fact)
    var_dept = variance_by(fact, "department")
    var_account = variance_by(fact, "account_category")
    var_entity = variance_by(fact, "entity")

    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="xlsxwriter") as xw:
        wb = xw.book
        money_fmt = wb.add_format({"num_format": "$#,##0"})
        pct_fmt = wb.add_format({"num_format": "0.0%"})
        title_fmt = wb.add_format({"bold": True, "font_size": 16})
        header_fmt = wb.add_format({"bold": True, "bg_color": "#1f77b4", "font_color": "white"})
        wrap_fmt = wb.add_format({"text_wrap": True, "valign": "top"})

        kpis.reset_index().to_excel(xw, sheet_name="KPIs", index=False, startrow=2)
        ws = xw.sheets["KPIs"]
        ws.write("A1", "KPI Summary — Budget vs Actual vs Prior Year", title_fmt)
        ws.set_column("A:A", 18)
        ws.set_column("B:Z", 18, money_fmt)

        for name, frame in [
            ("Variance by Dept", var_dept),
            ("Variance by Account", var_account),
            ("Variance by Entity", var_entity),
        ]:
            frame.to_excel(xw, sheet_name=name, index=False)
            ws = xw.sheets[name]
            ws.set_column("A:A", 22)
            ws.set_column("B:D", 18, money_fmt)
            ws.set_column("E:E", 14, pct_fmt)
            ws.set_column("F:F", 14)

        pd.DataFrame({"Management Commentary": [commentary]}).to_excel(
            xw, sheet_name="Commentary", index=False
        )
        ws = xw.sheets["Commentary"]
        ws.set_column("A:A", 100, wrap_fmt)
        ws.set_row(1, 240)

        fact.to_excel(xw, sheet_name="Fact Data", index=False)
        ws = xw.sheets["Fact Data"]
        ws.set_column("A:A", 12)
        ws.set_column("B:F", 16)
        ws.set_column("G:I", 14, money_fmt)

    return buf.getvalue()
