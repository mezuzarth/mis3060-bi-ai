# HW8 App Spec: Wildcat Capital Insights
MIS3060 Business Intelligence with AI | Villanova University | Megan Zuzarth

**Request from the managing director:** *"Give us one app where we can see how the firm, each advisor and each client is doing, and trust the numbers."*

The app rebuilds my Assignment 7 Power BI report (*Where did 2024 growth come from?*) as a multi-page Streamlit app on the Wildcat Capital Clean data. It uses the same Assignment 6 KPI definitions and extends the report with advisor and client drill-downs, a CSV download and automated tests.

---

## 1. Users and questions

| Page | Who opens it | The one question it answers |
|---|---|---|
| **Growth Overview** | Managing director | Where did AUM growth come from (markets or new money), and which client tiers and regions drove it? |
| **Advisor Explorer** | Managing director, regional heads | How is each advisor doing (book size, clients, fee rate vs. the firm), and who are one advisor's biggest clients? |
| **Client Explorer** | Advisors, client-service team | Which clients match my criteria, and is a given client beating their benchmark? |
| **About** | Anyone who needs to trust a number | How is each KPI defined, what are the data's limits, and where does each number in the summary come from? |

---

## 2. Design from Power BI

Screenshots of the Assignment 7 report are in `design/`: `powerbi_page1_growth_drivers.png` and `powerbi_page2_segment_detail.png`. `design/side_by_side.png` compares Power BI Page 1 with the Streamlit Growth Overview.

### Power BI Page 1, "Growth Drivers" → Streamlit **Growth Overview**

| # | Power BI visual | Streamlit element | Add / change |
|---|---|---|---|
| 1 | KPI card: Ending AUM + vs. 2023 | `st.metric` with YoY delta | Same |
| 2 | KPI card: Net Flows | `st.metric` | **Add:** delta vs. prior year |
| 3 | KPI card: Market Change | `st.metric` | Same (n/a in 2020) |
| 4 | KPI card: Organic Growth Rate | `st.metric` | **Add:** delta in percentage points vs. prior year |
| 5 | Waterfall: Net Flows → Market Change → Total change | Plotly `go.Waterfall` | **Change:** starts from Ending AUM 2023 and ends at Ending AUM 2024, so the reader sees the change in the context of the whole book (bars from zero) |
| 6 | Stacked bar by client tier (net flows + market change) | Plotly horizontal stacked bar, sorted, + `st.dataframe` | **Add:** a formatted table with Ending AUM, YoY, flows, market change and organic growth (replaces the tooltip rates) |
| 7 | Stacked bar by region | Same as 6, in a second tab | Tabs keep the page short |
| 8 | Text box: Market Change caveat | `st.caption` under the waterfall, and the About page | Same text |
| 9 | Slicers: year, risk profile | Year → **sidebar** `selectbox`; risk profile → **Client Explorer** page filter | **Change:** the monthly table is month × tier × advisor and has no risk profile, so risk profile is filtered at the client level. **Add:** client tier and region as sidebar filters for every page |
| — | Dynamic insight titles (DAX `Title Growth`) | f-string titles from the metrics functions | Same idea: the title states the year, growth and the market share of growth, and handles 2020 and negative years |
| — | Edited interactions (tier chart ↔ region chart) | Sidebar filters | **Change:** instead of clicking a bar, the reader picks a tier or region in the sidebar, and every chart and card updates |
| — | — | Plotly AUM trend line, selected year highlighted | **Add** |

### Power BI Page 2, "Segment Detail" (drill-through) → **Growth Overview segment row** + **Advisor/Client Explorers**

| # | Power BI visual | Streamlit element | Add / change |
|---|---|---|---|
| 1 | Dynamic subtitle (tier + year) | Bold label "Segment detail: UHNW, 2024" + filter caption | Same |
| 2 | 5 KPI cards: Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield, AUM-Weighted Alpha + Alpha Signal | `st.metric` row on the Growth Overview (Ending AUM is in the top row) | **Change:** drill-through is replaced by picking one client tier in the sidebar. Values match Power BI for UHNW: 244 clients, $39.5M, 36.1 bps, 1.41% In line |
| 3 | Line chart: segment Ending AUM by month | AUM trend on the Growth Overview (follows the sidebar tier) | Same |
| 4 | Top 10 clients table | Advisor Explorer: top 10 clients of one advisor; Client Explorer: full client list sorted by AUM | **Add:** drill by advisor, client filters, CSV download, client detail |
| 5 | Back button | `st.navigation` sidebar | Not needed |

### New pages (beyond Power BI)

| Page | Streamlit elements | Why |
|---|---|---|
| **Advisor Explorer** | Scorecard `st.dataframe` with `st.column_config` (Ending AUM, clients, fees, fee rate, **gap vs. firm**, flag, alpha); sorted bar of the fee-rate gap; `selectbox` drill → 5 `st.metric` cards, AUM trend, top 10 clients | The managing director asked for "each advisor" |
| **Client Explorer** | Risk profile `multiselect`, AUM range `slider`, "Exclude suspect returns" `checkbox`; client list `st.dataframe`; `st.download_button` (CSV); `selectbox` → 4 `st.metric` cards + return vs. benchmark line chart | The managing director asked for "each client" |
| **About** | KPI definitions, data limitations, audited AI-assisted summary with an audit table | "Trust the numbers" |

**Also added beyond Power BI:** 11 `pytest` tests on the metrics module, empty-state warnings, and a public deployment.

**Design rules (Week 11):** insight titles, bars sorted and starting at zero, one accent color (Villanova navy `#00205B`; everything else grey), readable formats ($B / $M, bps, %), tables formatted with `st.column_config`, no pie or 3D charts. **Change from Power BI:** Power BI's blue is replaced by the navy theme in `.streamlit/config.toml`.

---

## 3. Data plan

Data is loaded once by `wildcat/data.py` and cached with `@st.cache_data` in `streamlit_app.py`.

| Table | Built by | Grain | Rows | Used by |
|---|---|---|---:|---|
| `monthly` | `build_monthly()` | month × client tier × advisor (with advisor name and region) | 4,500 | Growth Overview, Advisor Explorer |
| `client_snapshots` | `client_snapshots()` | client × month (name, tier, risk profile, advisor, region, benchmark, AUM, returns, alpha, suspect flag) | 129,547 | Client Explorer, Advisor Explorer top 10 |

Source CSVs: `dim_advisor`, `dim_client`, `dim_benchmark`, `fact_portfolio_snapshot`, `fact_fees`, `fact_transactions`.

### Balances vs. flows

| Measure | Type | Rule |
|---|---|---|
| Ending AUM, Ending clients | **Balance** | Last month in the selection; summed across clients within that month, **never across months** |
| Ending AUM LY | **Balance** | Last month of the prior year; NaN in 2020 (no prior year) |
| Weighted alpha | **Balance-weighted rate** | `alpha_num ÷ alpha_den` at the last month; suspect returns excluded |
| Net Flows | **Flow** | Sum of Deposits − Withdrawals only |
| Total Fees | **Flow** | Sum of fee amounts |
| Effective fee rate, Fee yield | **Rate** | Recomputed from sums (fees × 12 × 10,000 ÷ fee basis or ÷ sum of monthly AUM); never averaged |
| Market Change, Organic Growth, AUM YoY | **Derived** | From Ending AUM, Ending AUM LY and Net Flows; NaN in 2020 |
| Avg AUM per client | **Derived** | Ending AUM ÷ Ending clients |

---

## 4. Shared state

| Filter | Where | Stored as | Applies to |
|---|---|---|---|
| Year | Sidebar (`streamlit_app.py`) | `st.session_state["year"]` (`key="year"`, default 2024) | Every page |
| Client tier | Sidebar | `st.session_state["tiers"]` (`key="tiers"`, default all) | Every page |
| Region | Sidebar | `st.session_state["regions"]` (`key="regions"`, default all) | Every page |
| Reset filters | Sidebar button | Puts the three keys back to their defaults | Every page |
| Advisor drill | Advisor Explorer | `key="advisor_pick"` | Page only |
| Risk profile, AUM range, Exclude suspect returns, Client detail | Client Explorer | `key="risk"`, `"aum_range"`, `"exclude_suspect"`, `"client_pick"` | Page only |

The sidebar is drawn in `streamlit_app.py`, before `st.navigation(...).run()`, so the shared filters keep their values when switching pages. Every page shows a caption with the active filters, and a selection with no data shows `st.warning` + `st.stop()`.
