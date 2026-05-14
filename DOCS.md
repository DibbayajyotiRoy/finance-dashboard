# Documentation & Glossary

A one-page reference for everything in this project: what the acronyms
mean, how each metric is calculated, what each module does, and where
to publish the finished app for a free demo link.

Use this page as your interview cheat-sheet — if a hiring manager points
at any chart and asks "what is that exactly", the answer is here.

---

## 1. What is FP&A? What is EPM?

| Term | Full form | What it means in practice |
|---|---|---|
| **FP&A** | Financial Planning & Analysis | The team inside a company that builds budgets, forecasts, variance reports, KPIs, and management commentary. They sit between Accounting (which records what happened) and the CFO (who decides what to do). |
| **EPM** | Enterprise Performance Management | The broader discipline — and the category of software (Anaplan, Oracle EPM, SAP BPC, OneStream, Workday Adaptive) — that automates FP&A: planning, consolidation, allocation, reporting, and analytics across the whole enterprise. |
| **CPM** | Corporate Performance Management | Synonym for EPM; older terminology, same meaning. |
| **CFO** | Chief Financial Officer | The executive who owns finance, treasury, FP&A, accounting, tax, and investor relations. |
| **CA / CMA / ACCA** | Chartered Accountant / Cost & Management Accountant / Association of Chartered Certified Accountants | Three globally recognised professional finance qualifications. All three teach financial accounting, management accounting, audit, tax, and corporate finance — the foundation a consultant uses every day in an EPM/FP&A engagement. |

**Why this project matters for an Analytics & EPM consulting role:** an
EPM consultant's job is to walk into a client, understand their close /
budget / forecast / reporting workflows, and replace the manual spreadsheet
work with a tool-driven process. This app reproduces, end-to-end, the
artefacts a consultant would deliver in such an engagement.

---

## 2. Glossary of every acronym used

### Accounting & Finance

| Acronym | Full form | Plain-English meaning |
|---|---|---|
| **GL** | General Ledger | The master record of every transaction a company posts, tagged by an account code. |
| **CoA** | Chart of Accounts | The structured list of GL accounts a company uses (e.g., `4000-SUB` for Subscription Revenue). |
| **P&L** | Profit & Loss statement | Revenue minus expenses → profit. Also called Income Statement (IS). |
| **IS** | Income Statement | Same thing as P&L. |
| **BS** | Balance Sheet | Snapshot of what the company owns (assets) vs what it owes (liabilities + equity) at a point in time. Must balance: **Assets = Liabilities + Equity**. |
| **CF** | Cash Flow statement | How cash moved during a period: from operations (CFO), investing (CFI), financing (CFF). |
| **NI** | Net Income | Profit after tax. Also called "bottom line." |
| **GP** | Gross Profit | Revenue − COGS. |
| **GM** | Gross Margin | Gross Profit ÷ Revenue. |
| **OpEx** | Operating Expenses | Costs of running the business: salaries, marketing, rent, software, etc. Excludes COGS. |
| **COGS** | Cost of Goods Sold (sometimes Cost of Revenue or COR) | Direct costs of delivering the product — for SaaS, mostly hosting and customer support. |
| **EBIT** | Earnings Before Interest and Taxes | Operating Income. Revenue − COGS − OpEx. |
| **EBITDA** | Earnings Before Interest, Taxes, Depreciation & Amortization | EBIT + D&A. The most-cited "profitability before financing & accounting choices" metric in tech and PE/VC. |
| **D&A** | Depreciation & Amortization | The expense booked each period to recognise the wear-and-tear / consumption of long-lived assets (PP&E, software). |
| **Capex** | Capital Expenditure | Cash spent to buy long-lived assets (PP&E, capitalised software). Sits in CFI, not OpEx. |
| **WC** | Working Capital | Current Assets − Current Liabilities. Or in this app's flow: AR + Inventory − AP. |
| **AR** | Accounts Receivable | Money customers owe you for invoices already issued. |
| **AP** | Accounts Payable | Money you owe suppliers for bills not yet paid. |
| **PP&E** | Property, Plant & Equipment | Long-lived physical assets (servers, offices, furniture). |
| **DSO** | Days Sales Outstanding | Avg days to collect cash after a sale. `DSO = AR × 365 / Revenue`. Lower is better. |
| **DPO** | Days Payable Outstanding | Avg days you take to pay suppliers. `DPO = AP × 365 / COGS`. Higher = more "free" supplier credit. |
| **DIO / DSI** | Days Inventory Outstanding / Days Sales of Inventory | Avg days inventory sits before being sold. |
| **CCC** | Cash Conversion Cycle | DSO + DIO − DPO. How many days cash is tied up in the operating cycle. |
| **FX** | Foreign Exchange | Currency translation — the EMEA revenue miss in the sample data is an FX headwind. |
| **R&D** | Research & Development | In SaaS, mostly engineering payroll plus a smaller share of test tooling. |
| **G&A** | General & Administrative | Back-office: HR, Finance, Legal, IT-internal, executive payroll. |
| **S&M** | Sales & Marketing | Front-office go-to-market spend. This app splits it into Sales (dept) and Marketing (dept). |
| **CS** | Customer Success | Post-sale function: onboarding, renewals, upsell. |
| **CAC** | Customer Acquisition Cost | S&M spend ÷ new customers acquired. (Not used in this app, but a key SaaS KPI.) |
| **LTV** | Lifetime Value | Expected gross profit from a customer over their lifetime. |
| **ARR / MRR** | Annual / Monthly Recurring Revenue | Predictable subscription revenue, annualised or monthly. |
| **NRR / GRR** | Net / Gross Revenue Retention | % of last year's revenue you kept (NRR includes upsell, GRR doesn't). |
| **PS** | Professional Services | Implementation, training, custom-work revenue — usually low-margin, used to land big SaaS deals. |

### Time & Comparison

| Acronym | Full form | Meaning |
|---|---|---|
| **FY** | Fiscal Year | A company's 12-month accounting year (e.g., FY2025 = Jan–Dec 2025 here). |
| **YTD** | Year-to-Date | All months from start of FY through the current month. |
| **MTD / QTD** | Month-to-Date / Quarter-to-Date | Same idea, narrower window. |
| **YoY** | Year-over-Year | Current period vs same period last year. |
| **MoM** | Month-over-Month | Current month vs previous month. |
| **QoQ** | Quarter-over-Quarter | Current quarter vs previous quarter. |
| **LTM / TTM** | Last / Trailing Twelve Months | Rolling 12-month window — smooths out seasonality. |
| **NTM** | Next Twelve Months | Forward 12-month forecast view. |
| **CAGR** | Compound Annual Growth Rate | Geometric growth rate over multiple years. |
| **BvA** | Budget vs Actual | The headline FP&A comparison this app automates. |

### Systems & Process

| Acronym | Full form | What it is |
|---|---|---|
| **ERP** | Enterprise Resource Planning | The system of record for transactions (SAP, Oracle Fusion, NetSuite, Microsoft Dynamics, Workday Financials). |
| **EPM** | Enterprise Performance Management | The planning layer that sits on top of ERP (Anaplan, Oracle EPM, SAP BPC, OneStream, Adaptive). |
| **HRIS** | Human Resources Information System | Workday HCM, BambooHR, etc. — the source of headcount-based allocation drivers. |
| **CRM** | Customer Relationship Management | Salesforce, HubSpot — sales pipeline data feeds into forecast. |
| **BI** | Business Intelligence | Tableau, Power BI, Looker — dashboards on top of curated data. |
| **DW / DWH** | Data Warehouse | Snowflake, BigQuery, Databricks, Redshift. Where ERP/CRM/HRIS data is consolidated. |
| **ETL / ELT** | Extract-Transform-Load / Extract-Load-Transform | The pipeline that moves data from source systems into the warehouse. |
| **KPI** | Key Performance Indicator | A metric tracked by management because it summarises performance. |
| **OKR** | Objectives & Key Results | Goal-setting framework — distinct from KPIs but often confused. |

### KPI & Analytics

| Acronym | Full form | Definition |
|---|---|---|
| **NPM** | Net Profit Margin | NI / Revenue. |
| **OPM** | Operating Margin | EBIT / Revenue. |
| **ROIC** | Return on Invested Capital | NOPAT / Invested Capital. |
| **ROE** | Return on Equity | NI / Avg Shareholders' Equity. |
| **ROA** | Return on Assets | NI / Avg Total Assets. |
| **WACC** | Weighted Average Cost of Capital | Blended cost of debt and equity. |
| **NPV / IRR** | Net Present Value / Internal Rate of Return | Discounted-cash-flow valuation metrics. |
| **CI** | Confidence Interval | Range around a forecast point inside which the true value should fall with a given probability (95% in this app). |

### Tech

| Acronym | Full form | What it is here |
|---|---|---|
| **API** | Application Programming Interface | How this app calls Google Gemini. |
| **LLM** | Large Language Model | The class of AI that generates the commentary. |
| **SDK** | Software Development Kit | The `google-generativeai` Python library used to call Gemini. |
| **JSON** | JavaScript Object Notation | Data-interchange format Gemini receives and returns. |
| **CSV / XLSX** | Comma-Separated Values / Excel Open XML | Supported upload formats. |
| **TTL** | Time to Live | How long a cached value stays valid before being recomputed. |

---

## 3. Every formula used in this app

| KPI | Formula | Why management looks at it |
|---|---|---|
| Revenue Growth (YoY) | `(Revenueₜ − Revenueₜ₋₁) / Revenueₜ₋₁` | Top-line momentum. |
| Revenue Variance % | `(Actual − Budget) / Budget` | Did sales hit plan? |
| Gross Profit | `Revenue − COGS` | Profit before running the company. |
| Gross Margin | `Gross Profit / Revenue` | Unit economics. For SaaS, 70–80% is healthy. |
| EBIT (Operating Income) | `Revenue − COGS − OpEx` | Profit from running the business, ignoring capital structure and tax. |
| Operating Margin | `EBIT / Revenue` | How efficiently revenue converts to profit. |
| EBITDA | `EBIT + D&A` | Profitability before non-cash charges. The metric VCs and PE quote most. |
| EBITDA Margin | `EBITDA / Revenue` | Comparable across firms with different asset bases. |
| Net Income | `EBIT × (1 − Tax Rate)` (this app: 25% flat) | Bottom line. |
| Net Margin | `Net Income / Revenue` | Final profitability. |
| Expense Ratio | `OpEx / Revenue` | How much of every dollar of revenue is consumed by operating spend. |
| DSO | `AR × 365 / Revenue` | Working-capital efficiency on the receivable side. |
| DPO | `AP × 365 / COGS` | Supplier credit you're using. |
| Variance (absolute) | `Actual − Budget` | Dollar gap to plan. |
| Variance (relative) | `(Actual − Budget) / Budget` | Percentage gap to plan. |

---

## 4. Workflows explained (the FP&A vocabulary)

### Variance analysis
Comparing **what happened (Actual)** to **what was planned (Budget)** to
**what happened last year (Prior Year)**. The art is in *attribution* —
not just measuring the gap, but explaining why it opened.

- **EBITDA bridge**: walks from Budget EBITDA to Actual EBITDA, one
  P&L line at a time. The waterfall chart on the Variance page is the
  single most-recognised artefact in a management pack.
- **Revenue bridge by entity**: same idea applied to revenue,
  decomposing the variance by reporting entity (US / EMEA / APAC).
  Production-grade bridges go further: **Price × Volume × Mix × FX**
  decomposition. This app simplifies to entity-mix only.

### Driver-based planning
Instead of forecasting every account line independently, identify a
small set of **business drivers** (e.g., price growth, volume growth,
headcount, cost ratios) and let the model recompute everything else.
This is the *defining* feature of EPM tools.

Drivers in this app's Scenario page:
- `price_growth` — change in average selling price
- `volume_growth` — change in customer/unit count
- `cogs_pct_of_revenue` — gross-margin target
- per-department OpEx growth — sales, marketing, R&D, G&A, CS, ops

### Scenario planning
Run the model under different driver sets — usually **Base**, **Best**,
**Worst** — to bracket outcomes. The Board sees an expected case plus
the downside it should plan for.

### Rolling forecast
Replace the static annual budget with a **forecast that updates each
month**: keep YTD actuals, project the remaining months forward,
always show a full 12-month forward view. Hated when first introduced
because it ends the "lock the budget in October" tradition, loved
afterwards because it stays useful.

This app uses **Holt-Winters exponential smoothing** (additive trend,
no seasonality) for the projection. The shaded band on the forecast
chart is the **95% confidence interval** — derived from the standard
deviation of in-sample residuals.

### Cost allocation
Central cost pools (G&A, IT, Facilities) get **allocated** to the
revenue-generating departments using a driver — headcount %, revenue %,
square footage, etc. Without allocation, R&D and Marketing always look
unprofitable because they bear all their direct cost; with allocation,
each department gets a true fully-loaded cost view.

This app shows three drivers: **Headcount %** (using OpEx-share as
proxy for headcount-share), **Revenue %**, **Even split**.

### Three-statement model
A linked **P&L + Balance Sheet + Cash Flow** model where changing one
input ripples through all three. The classic "I'm a real finance
person, not just a Python person" demonstration. CA / CMA / ACCA
candidates are trained to read and build these.

Key linkages:
- Net Income → Retained Earnings on the BS
- Net Income + D&A + ΔWC → Cash from Operations on the CF
- Cash plug: in this app, **cash is the balancing item** so the BS
  balances exactly (a standard modelling convention).

### Management commentary
The 100–200-word narrative at the front of the board pack: what
happened, why, what to do about it. Auto-generated here by Google
Gemini from the variance data, with a rule-based template as a
fallback so the app works without an API key.

---

## 5. The EPM tools a consultant actually works with

| Tool | Vendor | What it's strongest at |
|---|---|---|
| **Anaplan** | Anaplan / Thoma Bravo | Driver-based planning at scale. Multi-dimensional "Hyperblock" engine. |
| **Oracle EPM Cloud** (formerly Hyperion) | Oracle | Enterprise consolidation, statutory reporting, plus planning modules. |
| **SAP BPC** / **SAC Planning** | SAP | Tight integration with SAP ERP. |
| **OneStream** | OneStream | "Single platform" close + consolidation + planning. |
| **Workday Adaptive Planning** | Workday | Mid-market favourite; tight with Workday HCM. |
| **Jedox** | Jedox | Excel-friendly, common in EMEA mid-market. |
| **IBM Planning Analytics (TM1)** | IBM | The original OLAP cube engine, still strong in banking and CPG. |
| **Pigment** | Pigment | New-generation cloud planning tool. |
| **Cube** / **Mosaic** / **Vena** | Various | Excel-overlay tools for SMB FP&A. |

This app does **not** replace any of these — it demonstrates the
*workflows* they automate, in a language (Python) a consultant can
extend and customise.

---

## 6. App reference — every page, every factor

| Page | What it shows | Inputs / factors |
|---|---|---|
| **Overview** | Revenue / EBITDA / EBITDA margin / OpEx headline KPIs + monthly P&L trend | Filtered fact table |
| **KPI Dashboard** | Full KPI table (Budget / Actual / Prior Year) + department OpEx heatmap | Filtered fact table |
| **Variance Analysis** | EBITDA waterfall bridge, Revenue mix bridge, OpEx variance by department, variance by account category, revenue variance by entity | Filtered fact table |
| **Driver Scenarios** | Live P&L from sliders + comparison vs Base/Best/Worst | 9 drivers (price, volume, cogs %, 6 dept growth %s) |
| **Rolling Forecast** | Actuals + Holt-Winters projection with 95% CI, for revenue / OpEx / COGS | Cutoff month, forecast horizon (1–12 months) |
| **Cost Allocation** | Department contribution before vs after allocation of G&A + Operations pools | Driver: Headcount % / Revenue % / Even split |
| **Three-Statement** | Linked Income Statement, Balance Sheet (cash-plug), Indirect Cash Flow | DSO days, DPO days, Inventory days, PP&E % of revenue, debt balance, opening retained earnings |
| **AI Commentary** | Executive narrative from KPI + variance payload | KPI summary dict + top-8 OpEx variance rows; Gemini key optional |
| **Export Report** | Multi-sheet xlsxwriter download | Latest filtered fact + latest generated commentary |

---

## 7. Publish to a free demo link

> **Bottom line:** for a Streamlit app, **Streamlit Community Cloud** is
> the right answer. It's free, made for this framework, and gives you a
> shareable `https://<your-app>.streamlit.app` URL.

### Option A — Streamlit Community Cloud (recommended)

1. **Push to a public GitHub repo.** Create the repo on github.com, then:
   ```bash
   cd /home/roy/programs/sinchan-da
   git init
   git add .
   git commit -m "Initial commit: AI FP&A and EPM analytics platform"
   git branch -M main
   git remote add origin https://github.com/<your-username>/<repo-name>.git
   git push -u origin main
   ```
2. **Sign in** at <https://streamlit.io/cloud> with the same GitHub account.
3. **New app** → pick the repo, branch (`main`), and entry-point (`app.py`).
4. **Advanced settings → Python version: `3.11`**.
5. **Advanced settings → Secrets**, paste:
   ```toml
   GEMINI_API_KEY = "your-key-here"
   ```
   (Get a free key at <https://ai.google.dev>.)
6. **Deploy.** First boot takes ~2 minutes (resolves uv → installs deps → generates sample data on first request).
7. You'll get a URL like `https://ai-fpa-platform-<hash>.streamlit.app`. **Put this on your CV / LinkedIn.**

**Cost:** $0. **Limits:** 1 GB RAM per app, sleeps after ~7 days of inactivity (auto-wakes on visit).

### Option B — Hugging Face Spaces (also free)

1. Create a free account at <https://huggingface.co>.
2. **New Space** → SDK: **Streamlit** → public.
3. Push the same repo to the Space's Git remote.
4. Add `GEMINI_API_KEY` under **Settings → Repository secrets**.
5. URL pattern: `https://huggingface.co/spaces/<user>/<space>`.

Good backup if Streamlit Cloud is full / slow that day.

### Option C — Render.com (free tier)

Works but you'd need a `render.yaml` and a startCommand like
`streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.
Sleeps after 15 min of inactivity on the free tier.

### What does **not** work for a Streamlit app

- **GitHub Pages** — static-site only; can't run Python.
- **Vercel / Netlify** — built for Node/JS; no Python web server out of the box.
- **AWS / GCP / Azure free tiers** — possible but require Docker + IAM
  + load-balancer config. Overkill for a portfolio demo.

### After publishing — make it discoverable

- **Pin the repo** on your GitHub profile so it appears top of your page.
- **LinkedIn Featured** section: add the deployed URL and a one-line
  description ("AI-powered FP&A & EPM platform — driver scenarios,
  rolling forecast, AI-generated commentary").
- **Record a 30-second screencast** (OBS / Loom / QuickTime) of the
  full flow — upload, KPIs, scenario sliders, AI commentary, Excel
  download — and embed it in the README. Recruiters watch the GIF
  before they click anything.
- Add a one-line link to the deployed URL on your CV next to the
  project bullet.

---

## 8. Further reading (free, reputable)

- **CFI** — Corporate Finance Institute. Free articles on every FP&A concept above.
- **Wall Street Prep** — three-statement modelling tutorials.
- **Stratos / Mostly Metrics** — Substack on SaaS finance KPIs.
- **A Smart Bear** — Jason Cohen's blog, SaaS unit economics.
- **Anaplan / Oracle / Workday** — vendor docs are surprisingly readable for understanding what each EPM tool actually does.

---

_Last updated: project initial release._
