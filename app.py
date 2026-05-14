"""AI-Powered FP&A & EPM Analytics Platform — Streamlit application."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from ai_commentary import build_payload, generate_commentary
from cost_allocation import ALLOCATION_DRIVERS, allocated_pnl
from data_cleaning import SchemaError, clean
from forecasting import rolling_forecast
from kpi_engine import compute_kpis, kpi_summary, monthly_pnl
from report_generator import build_excel_report
from scenario_modeling import PRESETS, Drivers, apply_drivers, compare_scenarios, scenario_pnl
from three_statement import (
    BalanceSheetAssumptions,
    balance_sheet,
    cash_flow_indirect,
    income_statement,
)
from utils import SAMPLE_DATA_PATH, ensure_sample_data, fmt_money, fmt_pct, init_session_state, load_fact_table
from variance_analysis import ebitda_bridge, revenue_mix_bridge, variance_by

st.set_page_config(
    page_title="AI FP&A & EPM Analytics Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _kpi_card(label: str, value: str, delta: str | None = None, delta_color: str = "normal") -> None:
    st.metric(label=label, value=value, delta=delta, delta_color=delta_color)


def _filter_fact(fact: pd.DataFrame) -> pd.DataFrame:
    with st.sidebar:
        st.subheader("Filters")
        entities = sorted(fact["entity"].unique())
        sel_entities = st.multiselect("Entity", entities, default=entities)
        depts = sorted(fact["department"].unique())
        sel_depts = st.multiselect("Department", depts, default=depts)
        months = sorted(fact["period"].dt.strftime("%Y-%m").unique())
        start, end = st.select_slider(
            "Period range", options=months, value=(months[0], months[-1])
        )
    start_ts = pd.to_datetime(start + "-01") + pd.offsets.MonthEnd(0)
    end_ts = pd.to_datetime(end + "-01") + pd.offsets.MonthEnd(0)
    return fact[
        fact.entity.isin(sel_entities)
        & fact.department.isin(sel_depts)
        & (fact.period >= start_ts)
        & (fact.period <= end_ts)
    ].copy()


# ───────────────────────── Pages ─────────────────────────


def page_home(fact: pd.DataFrame) -> None:
    st.title("AI-Powered FP&A & EPM Analytics Platform")
    st.caption(
        "Driver-based scenarios · Variance bridges · Rolling forecasts · "
        "Three-statement linkage · AI-generated commentary"
    )

    s = kpi_summary(fact)
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _kpi_card(
            "Revenue (Actual)", fmt_money(s["revenue_actual"]),
            f"{fmt_pct(s['revenue_var_pct'])} vs Budget",
        )
    with c2:
        ebitda_var = (
            (s["ebitda_actual"] - s["ebitda_budget"]) / s["ebitda_budget"]
            if s["ebitda_budget"] else 0.0
        )
        _kpi_card("EBITDA (Actual)", fmt_money(s["ebitda_actual"]),
                  f"{fmt_pct(ebitda_var)} vs Budget")
    with c3:
        margin_delta = (s["ebitda_margin_actual"] - s["ebitda_margin_budget"]) * 100
        _kpi_card("EBITDA Margin", fmt_pct(s["ebitda_margin_actual"]),
                  f"{margin_delta:+.1f} pp vs Budget")
    with c4:
        opex_var = (
            (s["opex_actual"] - s["opex_budget"]) / s["opex_budget"]
            if s["opex_budget"] else 0.0
        )
        _kpi_card("OpEx (Actual)", fmt_money(s["opex_actual"]),
                  f"{fmt_pct(opex_var)} vs Budget", delta_color="inverse")

    st.divider()
    st.subheader("Monthly P&L Trend (Actual)")
    monthly = monthly_pnl(fact, "actual")
    fig = go.Figure()
    for col, color in [("Revenue", "#1f77b4"), ("COGS", "#c0392b"), ("OpEx", "#e67e22")]:
        if col in monthly.columns:
            fig.add_trace(go.Bar(x=monthly["period"], y=monthly[col], name=col, marker_color=color))
    fig.add_trace(go.Scatter(
        x=monthly["period"], y=monthly["Operating Income"],
        mode="lines+markers", name="Operating Income",
        line=dict(color="#2e8b57", width=3),
    ))
    fig.update_layout(barmode="group", height=420, margin=dict(l=20, r=20, t=10, b=20),
                      legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, use_container_width=True)


def page_kpis(fact: pd.DataFrame) -> None:
    st.title("KPI Dashboard")
    k = compute_kpis(fact)
    cols = ["revenue", "gross_profit", "gross_margin", "ebitda", "ebitda_margin",
            "operating_margin", "net_income", "net_margin", "expense_ratio"]
    labels = ["Revenue", "Gross Profit", "Gross Margin", "EBITDA", "EBITDA Margin",
              "Operating Margin", "Net Income", "Net Margin", "Expense Ratio"]
    pretty = k[cols].T
    pretty.index = labels
    formatted = pretty.copy().astype(object)
    for c in formatted.columns:
        formatted[c] = pretty[c].apply(lambda v: fmt_pct(v) if -1 < v < 1 and v != 0 else fmt_money(v))
    st.dataframe(formatted, use_container_width=True)

    st.divider()
    st.subheader("Department OpEx Heatmap (Actual)")
    heat = (
        fact[fact.account_category == "OpEx"]
        .assign(period_label=lambda x: x.period.dt.strftime("%Y-%m"))
        .groupby(["department", "period_label"])["actual"].sum()
        .unstack(fill_value=0.0)
    )
    fig = px.imshow(
        heat.values, x=heat.columns, y=heat.index, aspect="auto",
        color_continuous_scale="Reds", labels=dict(color="OpEx (USD)"),
    )
    fig.update_layout(height=380, margin=dict(l=20, r=20, t=10, b=20))
    st.plotly_chart(fig, use_container_width=True)


def page_variance(fact: pd.DataFrame) -> None:
    st.title("Variance Analysis")
    st.caption("Budget vs Actual — by department, account, entity, with EBITDA bridge.")

    tabs = st.tabs(["EBITDA Bridge", "Revenue Bridge", "OpEx by Department", "By Account", "Revenue by Entity"])
    fmt = {"budget": "${:,.0f}", "actual": "${:,.0f}", "variance": "${:,.0f}", "variance_pct": "{:.1%}"}
    with tabs[0]:
        bridge_df, fig = ebitda_bridge(fact)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(bridge_df.style.format({"value": "${:,.0f}"}), use_container_width=True, hide_index=True)
    with tabs[1]:
        bridge_df, fig = revenue_mix_bridge(fact)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(bridge_df.style.format({"value": "${:,.0f}"}), use_container_width=True, hide_index=True)
    with tabs[2]:
        v = variance_by(fact, "department", category="OpEx")
        st.dataframe(v.style.format(fmt), use_container_width=True, hide_index=True)
    with tabs[3]:
        v = variance_by(fact, "account_category")
        st.dataframe(v.style.format(fmt), use_container_width=True, hide_index=True)
    with tabs[4]:
        v = variance_by(fact, "entity", category="Revenue")
        st.dataframe(v.style.format(fmt), use_container_width=True, hide_index=True)


def page_scenarios(fact: pd.DataFrame) -> None:
    st.title("Driver-Based Scenario Modeling")
    st.caption("Adjust business drivers — see the P&L recompute live. The core of EPM.")

    preset_name = st.selectbox("Start from preset", list(PRESETS.keys()) + ["Custom"], index=0)
    base = PRESETS.get(preset_name, PRESETS["Base"])

    with st.expander("Adjust drivers", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown("**Revenue drivers**")
            price = st.slider("Price growth %", -20.0, 20.0, base.price_growth * 100, 0.5) / 100
            volume = st.slider("Volume growth %", -20.0, 30.0, base.volume_growth * 100, 0.5) / 100
            cogs_pct = st.slider("COGS % of revenue", 15.0, 40.0, base.cogs_pct_of_revenue * 100, 0.5) / 100
        with c2:
            st.markdown("**Front-office OpEx**")
            sales_g = st.slider("Sales growth %", -20.0, 30.0, base.sales_growth * 100, 1.0) / 100
            mktg_g = st.slider("Marketing growth %", -20.0, 50.0, base.marketing_growth * 100, 1.0) / 100
            cs_g = st.slider("Customer Success growth %", -20.0, 30.0, base.cs_growth * 100, 1.0) / 100
        with c3:
            st.markdown("**Back-office OpEx**")
            rd_g = st.slider("R&D growth %", -20.0, 30.0, base.rd_growth * 100, 1.0) / 100
            ga_g = st.slider("G&A growth %", -20.0, 30.0, base.ga_growth * 100, 1.0) / 100
            ops_g = st.slider("Operations growth %", -20.0, 30.0, base.ops_growth * 100, 1.0) / 100

    drivers = Drivers(
        price_growth=price, volume_growth=volume, cogs_pct_of_revenue=cogs_pct,
        sales_growth=sales_g, marketing_growth=mktg_g, rd_growth=rd_g,
        ga_growth=ga_g, cs_growth=cs_g, ops_growth=ops_g,
    )

    base_fact = apply_drivers(fact, PRESETS["Base"])
    base_pnl = scenario_pnl(base_fact)
    scen_fact = apply_drivers(fact, drivers)
    scen_pnl = scenario_pnl(scen_fact)

    st.subheader("Custom Scenario vs Base")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        _kpi_card("Revenue", fmt_money(scen_pnl["revenue"]),
                  fmt_pct((scen_pnl["revenue"] - base_pnl["revenue"]) / base_pnl["revenue"])
                  if base_pnl["revenue"] else None)
    with c2:
        _kpi_card("Gross Margin", fmt_pct(scen_pnl["gross_margin"]),
                  f"{(scen_pnl['gross_margin'] - base_pnl['gross_margin']) * 100:+.1f} pp")
    with c3:
        ebitda_pct = ((scen_pnl["ebitda"] - base_pnl["ebitda"]) / abs(base_pnl["ebitda"])
                       if base_pnl["ebitda"] else 0.0)
        _kpi_card("EBITDA", fmt_money(scen_pnl["ebitda"]), fmt_pct(ebitda_pct))
    with c4:
        _kpi_card("EBITDA Margin", fmt_pct(scen_pnl["ebitda_margin"]),
                  f"{(scen_pnl['ebitda_margin'] - base_pnl['ebitda_margin']) * 100:+.1f} pp")

    st.divider()
    st.subheader("All Scenarios Side-by-Side")
    all_drivers = {**PRESETS, "Custom": drivers}
    comp = compare_scenarios(fact, all_drivers)
    show = comp.T
    formatted = show.copy().astype(object)
    for c in formatted.columns:
        formatted[c] = show[c].apply(lambda v: fmt_pct(v) if -1 < v < 1 and v != 0 else fmt_money(v))
    st.dataframe(formatted, use_container_width=True)

    fig = go.Figure()
    fig.add_trace(go.Bar(x=comp.index, y=comp["revenue"], name="Revenue", marker_color="#1f77b4"))
    fig.add_trace(go.Bar(x=comp.index, y=comp["ebitda"], name="EBITDA", marker_color="#2e8b57"))
    fig.update_layout(barmode="group", height=380, title="Revenue & EBITDA by Scenario",
                      yaxis_title="USD", margin=dict(l=20, r=20, t=60, b=20))
    st.plotly_chart(fig, use_container_width=True)


def page_forecast(fact: pd.DataFrame) -> None:
    st.title("Rolling Forecast")
    st.caption("YTD actuals + Holt-Winters projection with 95% confidence bands.")

    months = sorted(fact["period"].dt.strftime("%Y-%m").unique())
    c1, c2 = st.columns([1, 1])
    with c1:
        horizon = st.slider("Forecast horizon (months)", 1, 12, 6)
    with c2:
        cutoff = st.select_slider("Treat actuals through", options=months, value=months[-1])

    fcs = rolling_forecast(fact, cutoff_period=cutoff, horizon=horizon)
    for label, title in [("revenue", "Revenue"), ("opex", "Operating Expenses"), ("cogs", "COGS")]:
        d = fcs[label]
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=d["actuals"].index, y=d["actuals"].values, name="Actuals",
            mode="lines+markers", line=dict(color="#1f77b4", width=3),
        ))
        fig.add_trace(go.Scatter(
            x=d["budget"].index, y=d["budget"].values, name="Budget",
            mode="lines", line=dict(color="#999", dash="dash"),
        ))
        if not d["forecast"].empty:
            fc = d["forecast"]
            fig.add_trace(go.Scatter(
                x=fc["period"], y=fc["forecast"], name="Forecast",
                mode="lines+markers", line=dict(color="#e67e22", width=3),
            ))
            fig.add_trace(go.Scatter(
                x=list(fc["period"]) + list(fc["period"][::-1]),
                y=list(fc["upper_95"]) + list(fc["lower_95"][::-1]),
                fill="toself", fillcolor="rgba(230,126,34,0.18)",
                line=dict(color="rgba(0,0,0,0)"), name="95% CI", showlegend=False,
            ))
        fig.update_layout(title=title, height=320, margin=dict(l=20, r=20, t=50, b=20),
                          yaxis_title="USD")
        st.plotly_chart(fig, use_container_width=True)


def page_allocation(fact: pd.DataFrame) -> None:
    st.title("Cost Allocation")
    st.caption("Distribute G&A and Operations cost pools to revenue-generating departments.")

    driver = st.radio("Allocation driver", list(ALLOCATION_DRIVERS.keys()), horizontal=True)
    df = allocated_pnl(fact, driver=driver)

    cols = ["revenue", "direct_opex", "allocated_in", "allocated_out",
            "total_cost_pre_alloc", "total_cost_post_alloc",
            "contribution_pre", "contribution_post"]
    show = df.copy()
    for c in cols:
        show[c] = show[c].apply(fmt_money)
    st.dataframe(show, use_container_width=True, hide_index=True)

    st.divider()
    receivers = df[df.department.isin(["Sales", "Marketing", "R&D", "Customer Success"])]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=receivers["department"], y=receivers["contribution_pre"],
                          name="Pre-allocation", marker_color="#1f77b4"))
    fig.add_trace(go.Bar(x=receivers["department"], y=receivers["contribution_post"],
                          name="Post-allocation", marker_color="#e67e22"))
    fig.update_layout(
        barmode="group", title="Department Contribution: Before vs After Allocation",
        height=400, yaxis_title="USD", margin=dict(l=20, r=20, t=60, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)


def page_three_statement(fact: pd.DataFrame) -> None:
    st.title("Three-Statement Model")
    st.caption("Linked Income Statement, Balance Sheet, and Indirect Cash Flow.")
    default = BalanceSheetAssumptions()

    with st.expander("Balance Sheet & CF assumptions"):
        c1, c2 = st.columns(2)
        with c1:
            ar_days = st.number_input("AR Days (DSO)", 0, 180, default.ar_days)
            ap_days = st.number_input("AP Days (DPO)", 0, 180, default.ap_days)
            inv_days = st.number_input("Inventory Days", 0, 60, default.inventory_days)
        with c2:
            ppe_pct = st.number_input("PP&E % of Revenue", 0.0, 0.5, default.ppe_pct_of_revenue, 0.01)
            debt = st.number_input("Long-Term Debt ($)", 0, 200_000_000, int(default.debt_balance), 1_000_000)
            opening_re = st.number_input(
                "Opening Retained Earnings ($)", 0, 500_000_000,
                int(default.opening_retained_earnings), 1_000_000,
            )
        st.caption(
            "Cash is computed as the balancing item so Assets = Liabilities + Equity by construction."
        )

    a = BalanceSheetAssumptions(
        ar_days=ar_days, ap_days=ap_days, inventory_days=inv_days,
        ppe_pct_of_revenue=ppe_pct, debt_balance=debt,
        opening_retained_earnings=opening_re,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("Income Statement")
        st.dataframe(
            income_statement(fact).style.format({"Amount": "${:,.0f}"}),
            use_container_width=True, hide_index=True,
        )
    with c2:
        st.subheader("Balance Sheet")
        st.dataframe(
            balance_sheet(fact, a).style.format({"Amount": "${:,.0f}"}),
            use_container_width=True, hide_index=True,
        )
    with c3:
        st.subheader("Cash Flow (Indirect)")
        st.dataframe(
            cash_flow_indirect(fact, a).style.format({"Amount": "${:,.0f}"}),
            use_container_width=True, hide_index=True,
        )


def page_commentary(fact: pd.DataFrame) -> None:
    st.title("AI Management Commentary")
    st.caption("Executive-style narrative generated by Google Gemini, with rule-based fallback.")

    s = kpi_summary(fact)
    var_df = variance_by(fact, "department", category="OpEx")
    payload = build_payload(s, var_df)

    c1, c2 = st.columns([3, 1])
    with c1:
        force_rb = st.checkbox("Use rule-based generator only (skip Gemini)", value=False)
    with c2:
        gen = st.button("Generate commentary", type="primary", use_container_width=True)

    if gen:
        with st.spinner("Generating commentary…"):
            text, source = generate_commentary(payload, force_rule_based=force_rb)
        st.session_state["last_commentary"] = text
        st.session_state["last_commentary_source"] = source
        st.session_state["last_commentary_at"] = datetime.now().strftime("%H:%M:%S")

    if "last_commentary" in st.session_state:
        src = st.session_state["last_commentary_source"]
        ts = st.session_state["last_commentary_at"]
        badge = "🤖 Gemini" if src == "gemini" else "📋 Rule-based"
        st.success(f"Generated at {ts} via **{badge}**")
        st.markdown(
            f"<div style='background:#fafafa;border-left:4px solid #1f77b4;padding:1rem 1.25rem;"
            f"border-radius:4px;line-height:1.6;'>{st.session_state['last_commentary']}</div>",
            unsafe_allow_html=True,
        )

    with st.expander("Payload sent to the model (for transparency)"):
        st.json(payload, expanded=False)


def _render_upload_format_help() -> None:
    st.subheader("Upload format")
    st.markdown(
        "Your `.xlsx` or `.csv` must contain these columns (case-sensitive). "
        "See **Documentation** for the full spec including cleaner behaviour and gotchas."
    )

    required = pd.DataFrame({
        "Column": ["period", "entity", "department", "account_category", "account", "budget", "actual"],
        "Type": ["date", "string", "string", "enum", "string", "number", "number"],
        "Allowed / Example": [
            "Month-end date — e.g. 2025-08-31",
            "US / EMEA / APAC / India / …",
            "Sales / Marketing / R&D / G&A / …",
            "Revenue · COGS · OpEx (exact spelling)",
            "GL account name — e.g. Subscription",
            "Budgeted amount in one currency",
            "Realised amount in same currency",
        ],
    })
    optional = pd.DataFrame({
        "Column": ["gl_code", "prior_year"],
        "Type": ["string", "number"],
        "Allowed / Example": [
            "GL code — e.g. 4000-SUB (auto-uppercased)",
            "Same-period prior-year actual — enables YoY",
        ],
    })

    st.markdown("**Required columns**")
    st.dataframe(required, use_container_width=True, hide_index=True)
    st.markdown("**Optional columns**")
    st.dataframe(optional, use_container_width=True, hide_index=True)

    st.markdown("**Example — 5 valid rows**")
    st.code(
        "period,entity,department,account_category,account,gl_code,budget,actual,prior_year\n"
        "2025-01-31,US,Sales,Revenue,Subscription,4000-SUB,5500000,5775000,4675000\n"
        "2025-01-31,EMEA,Sales,Revenue,Subscription,4000-SUB,3000000,2940000,2550000\n"
        "2025-01-31,US,Operations,COGS,Hosting,5000-HST,825000,830000,701250\n"
        "2025-01-31,US,Marketing,OpEx,Marketing OpEx,6100-OPX,641667,654500,545417\n"
        "2025-01-31,US,R&D,OpEx,R&D OpEx,6200-OPX,1100000,1100000,935000",
        language="csv",
    )

    ensure_sample_data()
    with open(SAMPLE_DATA_PATH, "rb") as f:
        st.download_button(
            "Download sample template (XLSX)",
            data=f.read(),
            file_name="fpa_upload_template.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    st.caption(
        "Tips · all amounts in one currency (no FX) · long format (one row per period × entity × account) "
        "· `account_category` is case-sensitive · blank numbers become 0."
    )


def page_docs(_fact: pd.DataFrame) -> None:
    st.title("Documentation & Glossary")
    st.caption(
        "Full forms for every acronym, every formula, every workflow used in this app. "
        "Interview cheat-sheet."
    )
    docs_path = Path(__file__).parent / "DOCS.md"
    if docs_path.exists():
        st.markdown(docs_path.read_text(encoding="utf-8"))
    else:
        st.error(f"DOCS.md not found at {docs_path}")


def page_export(fact: pd.DataFrame) -> None:
    st.title("Export Report")
    st.caption("Board-ready Excel pack: KPIs, variance, commentary, raw data.")

    commentary = st.session_state.get(
        "last_commentary",
        "Run the AI Commentary page first to embed a narrative; falling back to a placeholder."
    )
    bytes_ = build_excel_report(fact, commentary)
    st.download_button(
        "Download Excel Report",
        data=bytes_,
        file_name=f"fpa_report_{datetime.now():%Y%m%d}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=False,
    )
    st.info(
        "**Sheets included:** KPIs · Variance by Dept · Variance by Account · "
        "Variance by Entity · Commentary · Fact Data"
    )


# ───────────────────────── App entry ─────────────────────────


PAGES = {
    "Overview": page_home,
    "KPI Dashboard": page_kpis,
    "Variance Analysis": page_variance,
    "Driver Scenarios": page_scenarios,
    "Rolling Forecast": page_forecast,
    "Cost Allocation": page_allocation,
    "Three-Statement": page_three_statement,
    "AI Commentary": page_commentary,
    "Export Report": page_export,
    "Documentation": page_docs,
}


def _load_data() -> pd.DataFrame | None:
    with st.sidebar:
        st.title("FP&A Platform")
        source = st.radio("Data source", ["Sample dataset", "Upload Excel / CSV"])
        if source == "Sample dataset":
            ensure_sample_data()
            return load_fact_table(SAMPLE_DATA_PATH)
        up = st.file_uploader("Upload file", type=["xlsx", "csv"])
        if up is None:
            st.info("Upload a file to continue, or switch to **Sample dataset**.")
            st.session_state["_show_upload_help"] = True
            return None
        st.session_state["_show_upload_help"] = False
        try:
            if up.name.endswith(".csv"):
                raw = pd.read_csv(up)
            else:
                raw = pd.read_excel(up, sheet_name=0)
            fact, report = clean(raw)
            for w in report.get("warnings", []):
                st.warning(w)
            return fact
        except SchemaError as e:
            st.error(str(e))
            return None
        except Exception as e:
            st.error(f"Could not read file: {e}")
            return None


def main() -> None:
    init_session_state()
    fact = _load_data()
    if fact is None:
        st.title("AI-Powered FP&A & EPM Analytics Platform")
        st.write("Pick a data source on the left to get started.")
        if st.session_state.get("_show_upload_help"):
            st.divider()
            _render_upload_format_help()
        return

    with st.sidebar:
        st.divider()
        page = st.radio("Navigate", list(PAGES.keys()))

    filtered = _filter_fact(fact)
    if filtered.empty:
        st.warning("No rows match the current filters. Widen them on the left.")
        return

    PAGES[page](filtered)


if __name__ == "__main__":
    main()
