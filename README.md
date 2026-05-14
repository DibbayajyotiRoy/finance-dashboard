# AI-Powered FP&A & EPM Analytics Platform

A cloud-deployable Python application that automates the work of an FP&A
analyst: budget-vs-actual variance analysis, driver-based scenario modeling,
rolling forecasts, three-statement linkage, and AI-generated management
commentary.

Built as a portfolio piece for **Analytics & EPM consulting** roles — pairs
finance domain depth (CA / CMA / ACCA workflows) with Python, AI, and
free-tier cloud deployment.

> **Live demo:** _add your Streamlit Cloud URL here once deployed_
>
> **Screencast:** _add a 30-second GIF showing upload → KPIs → variance bridge → AI commentary → forecast_

---

## What it does

| Module | What it automates |
|---|---|
| **Data Cleaning** | Schema validation, GL-code standardization, date normalization, dedup, currency parsing |
| **KPI Engine** | Revenue, Gross Margin, EBITDA / EBITDA Margin, Operating Margin, Net Margin, Expense Ratio, YoY growth |
| **Variance Analysis** | Budget-vs-Actual by department / account / entity + **EBITDA waterfall bridge** + revenue mix bridge |
| **Driver Scenarios** | Live sliders for price, volume, COGS %, and per-department OpEx growth — Base / Best / Worst presets with custom overrides |
| **Rolling Forecast** | YTD actuals + Holt-Winters projection with 95% confidence bands; adjustable cutoff and horizon |
| **Cost Allocation** | Allocate G&A and Operations cost pools to revenue-generating departments by Headcount % / Revenue % / Even split |
| **Three-Statement Model** | P&L → Balance Sheet → Indirect Cash Flow, with tweakable DSO / DPO / inventory / debt assumptions |
| **AI Commentary** | Executive-style narrative via Google Gemini, cached per-payload to protect free-tier quota, with a deterministic rule-based fallback so the app works without an API key |
| **Excel Export** | Board-ready download: KPIs, variance tables, commentary, raw fact data |

## Tech stack

`Python 3.11` · `Streamlit` · `pandas` · `Plotly` · `statsmodels` · `openpyxl` · `xlsxwriter` · `google-generativeai`

Dependency management with [`uv`](https://docs.astral.sh/uv/).

---

## Quick start (local)

```bash
git clone <your-repo>
cd ai-fpa-platform

# install Python + dependencies via uv
uv sync

# (optional) wire up Gemini for AI commentary
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# edit .streamlit/secrets.toml and paste your key from https://ai.google.dev

# run
uv run streamlit run app.py
```

The app opens at <http://localhost:8501>. On first launch it generates a
believable **TechCo Inc. FY2025** sample dataset (~$123M revenue, EBITDA
miss driven by Q3 marketing overspend and an earlier-than-planned R&D
ramp) so you can demo the full flow without any setup.

## Upload your own data

Drop an `.xlsx` or `.csv` with these columns into the uploader:

| Column | Type | Required | Description |
|---|---|---|---|
| `period` | date | ✓ | Month-end date |
| `entity` | string | ✓ | Reporting entity / subsidiary |
| `department` | string | ✓ | Cost center |
| `account_category` | string | ✓ | `Revenue` · `COGS` · `OpEx` |
| `account` | string | ✓ | GL account name |
| `gl_code` | string |  | GL code (auto-standardized) |
| `budget` | number | ✓ | Budgeted amount |
| `actual` | number | ✓ | Realized amount |
| `prior_year` | number |  | Same-period prior-year actual (used for YoY) |

---

## Deploy to Streamlit Community Cloud (free)

1. Push this repo to a public GitHub repository.
2. Sign in at [streamlit.io/cloud](https://streamlit.io/cloud) with that GitHub account.
3. Click **New app**, pick the repo and branch, and set the entry point to `app.py`.
4. Open **Advanced settings → Secrets** and paste:
   ```toml
   GEMINI_API_KEY = "your-key-here"
   ```
   (Free tier from [ai.google.dev](https://ai.google.dev).)
5. Hit **Deploy**. First boot generates the sample dataset automatically.

Cost: **$0** — Streamlit Community Cloud + Gemini free tier.

> The free tier sleeps after inactivity. Visit your URL once a few minutes
> before any interview to warm it up.

---

## Project structure

```
.
├── app.py                  # Streamlit entry point + page router
├── pyproject.toml          # uv-managed dependencies
├── sample_data.py          # synthetic dataset generator
├── utils.py                # formatting + data loading
├── data_cleaning.py        # schema validation + cleanup
├── kpi_engine.py           # KPI calculations
├── variance_analysis.py    # variance tables + EBITDA / revenue bridges
├── scenario_modeling.py    # driver-based scenarios + presets
├── forecasting.py          # rolling Holt-Winters forecast
├── cost_allocation.py      # corporate cost allocation
├── three_statement.py      # P&L → BS → CF linkage
├── ai_commentary.py        # Gemini + rule-based commentary
├── report_generator.py     # Excel export
├── data/                   # sample dataset (auto-generated on first run)
├── reports/                # output reports (gitignored)
└── .streamlit/
    ├── config.toml         # theme + server settings
    └── secrets.toml        # API keys (gitignored)
```

---

## Why this project

Finance teams burn weeks every quarter on manual close, variance
commentary, and reforecasts. This platform shows how a CA / CMA / ACCA-trained
analyst can pair finance fundamentals with Python and AI to compress
that work — exactly the capability profile EPM consulting and CFO
advisory practices are hiring for.

The features are deliberately patterned after real-world workflows in
Anaplan, Oracle EPM, and SAP BPC: driver-based planning, allocation
engines, scenario versioning, and three-statement linkage.

---

## Resume bullet

> **AI-Powered FP&A & EPM Analytics Platform** — Built and deployed a
> cloud-based financial analytics platform that automates variance
> analysis, KPI tracking, driver-based scenario modeling, and rolling
> forecasts, with AI-generated management commentary powered by Google
> Gemini. Implemented a linked three-statement model (P&L → BS → CF),
> cost-allocation engine, and board-ready Excel export. Deployed free
> on Streamlit Community Cloud. _Python, Streamlit, pandas, Plotly,
> statsmodels, Gemini API._

## License

MIT.
