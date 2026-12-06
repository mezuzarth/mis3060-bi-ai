# HW8: Wildcat Capital Insights, my Power BI report as a multi-page Streamlit app
MIS3060 Business Intelligence with AI | Villanova University | Megan Zuzarth

## 🔗 Live app: https://wildcat-insights-mezuzarth.streamlit.app

Public on Streamlit Community Cloud and tested in an InPrivate window. If it has been idle, it wakes up in under a minute.

> **"Give us one app where we can see how the firm, each advisor and each client is doing, and trust the numbers."** (Managing director)

The app rebuilds my Assignment 7 Power BI report (*Where did 2024 growth come from?*) on the Wildcat Capital Clean data, using the same Assignment 6 KPI definitions. It extends the report with advisor and client drill-downs, a CSV download and a tested metrics module. The design is in [`spec.md`](spec.md), and the Power BI → Streamlit map is in [`design/`](design/).

---

## Pages

| Page | Question it answers | Assignment 7 page it replaces or extends |
|---|---|---|
| **Growth Overview** | Where did AUM growth come from (markets or new money), and which tiers and regions drove it? KPI cards, a waterfall, an AUM trend, a split by tier and by region, and a "Segment detail" row | **Replaces** Page 1 "Growth Drivers". The segment row **replaces** Page 2 "Segment Detail" (pick one tier in the sidebar instead of a drill-through) |
| **Advisor Explorer** | How is each advisor doing? Scorecard with Ending AUM, clients, fees, fee rate, gap vs. firm and a flag; drill into one advisor (KPIs, trend, top 10 clients) | **Extends** Page 2: new (the managing director asked for "each advisor") |
| **Client Explorer** | Which clients match my filters, and is one client beating their benchmark? Risk profile, AUM range and suspect-return filters; CSV download; return vs. benchmark | **Extends** Page 2's top-10 table; takes over Page 1's risk-profile slicer |
| **About** | How is each KPI defined, what are the data limitations, and where does each number come from? Audited AI-assisted summary | New ("trust the numbers") |

**Shared sidebar filters** (Year, Client tier, Region) are stored with `key=` in `st.session_state` and apply to every page. Each page shows a caption with the active filters, and a selection with no data shows a warning instead of an error.

Screenshots of every page with the 2024 defaults are in [`screenshots/`](screenshots/).

---

## Project structure

```
hw08/
├── streamlit_app.py        # entry point: page config, cached data, shared sidebar, st.navigation
├── app_pages/              # growth_overview.py, advisor_explorer.py, client_explorer.py, about.py
├── wildcat/
│   ├── data.py             # load_tables(), build_monthly() (4,500 rows), client_snapshots()
│   ├── metrics.py          # KPI functions (no Streamlit code)
│   └── ui.py               # shared Streamlit helpers (selection, caption, empty state, chart style)
├── tests/test_metrics.py   # 11 pytest tests
├── conftest.py             # empty: lets pytest import wildcat/
├── check_data.py           # quick check of the data layer
├── data/wildcat/*.csv      # the six Wildcat Capital Clean CSVs
├── design/                 # Power BI screenshots, Power BI → Streamlit map, side-by-side image
├── screenshots/            # one screenshot per app page (2024 defaults)
├── .streamlit/config.toml  # theme (an identical copy is at the repo root for Community Cloud)
├── requirements.txt
├── spec.md
└── claude/                 # ai_use_log.md, claude_code_review.md
```

---

## How to run locally (Windows)

From the `hw08` folder:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt pytest
streamlit run streamlit_app.py
```

The app opens at http://localhost:8501. On a Mac, use `python3 -m venv .venv` and `source .venv/bin/activate`.

## How to test

```powershell
pytest -q
```

```
...........                                                              [100%]
11 passed in 0.73s
```

| # | Test | What it checks |
|---|---|---|
| 1 | `test_firm_kpis_2024` | 2024 Ending AUM $12.73B, Total Fees $48.7M, Net Flows $77.5M, Effective Fee Rate 45.5 bps |
| 2 | `test_growth_split_2024` | Ending AUM LY $10.64B, YoY 19.6%, Market Change $2.01B, Organic Growth 0.73%; flows + market = change |
| 3 | `test_segment_hnw_2024` | HNW: $2.55B, $13.9M, $25.2M, 65.0 bps |
| 4 | `test_segment_northeast_2024` | Northeast: $4.53B, 46.2 bps |
| 5 | `test_trap_ending_aum_is_not_sum_of_months` | **Trap:** Ending AUM ≠ the $135.5B sum of 12 monthly balances |
| 6 | `test_first_year_has_no_prior_year` | **First year:** 2020 Ending AUM LY, YoY, Market Change and Organic Growth are NaN, not 0 |
| 7 | `test_negative_market_change_2022_and_money_format` | 2022 Market Change < 0; `money()` gives `-$1.2M` and `n/a` |
| 8 | `test_weighted_alpha_2024` | Weighted alpha 1.45% (suspect returns excluded); signal thresholds ±2% |
| 9 | `test_ending_clients_2024` | 2,325 clients (a balance, not summed across months) |
| 10 | `test_empty_selection` | An empty selection returns 0 / NaN without crashing |
| 11 | `test_uhnw_segment_matches_power_bi_page2` | UHNW 2024 matches Power BI Page 2: 244 clients, $39.54M avg AUM, 36.1 bps fee yield, 1.41% "In line" |

---

## App check: reconciliation (2024, all tiers, all regions)

Three on-screen numbers compared with my Assignment 6 verified values and my Assignment 7 Power BI report, using the same filters.

| On-screen number (app) | Where in the app | Assignment 6 verified value | Assignment 7 Power BI (Page 1) | Match |
|---|---|---|---|---|
| Ending AUM **$12.73B** | Growth Overview, card 1 | $12.73B | $12.73bn | ✅ |
| Net Flows **$77.5M** | Growth Overview, card 2 | $77.5M ($77,513,055.26 in the Assignment 7 reconciliation) | $77.5M | ✅ |
| Market Change **$2.01B** | Growth Overview, card 3 | $2,007,087,286.60 (Assignment 7 reconciliation, `kpi_reconciliation.csv`) | $2.01bn | ✅ |

Extra checks:
- **Effective fee rate 45.5 bps** (Advisor Explorer title) = Assignment 6 / ICE 13 Checkpoint 2b.
- **Organic Growth 0.73%** = Power BI Page 1.
- **Power BI Page 2 (UHNW):** with Client tier = UHNW, the segment row shows 244 clients · $39.5M · 36.1 bps · +1.41% In line, the same as Power BI (also test 11).

The app's net flows and market change equal the Assignment 7 extract **to the cent**.

Side-by-side image (Power BI Page 1 vs. the Streamlit Growth Overview): [`design/side_by_side.png`](design/side_by_side.png)

---

## Claude Code review

I ran Claude Code on the whole `hw08/` folder (balances vs. flows, caching, empty states, deployment readiness), with no file changes. It ran the 11 tests and drove all 4 pages through 48 filter combinations with no tracebacks. Raw output: [`claude/claude_code_review.md`](claude/claude_code_review.md).

| # | Finding | Severity | Decision |
|---|---|---|---|
| 1 | The Growth Overview headline could say "Market gains drove 102% of the growth, new money only −2%" when net flows were negative (e.g. 2021, UHNW + Midwest) | bug | **Fixed.** The "share of growth" wording is used only when net flows ≥ 0; otherwise the title states market change vs. net flows |
| 2 | 516 deposit/withdrawal rows flagged `is_post_departure_txn = 1` are counted in net flows (~+$1.6M in 2023) | risk | **Won't fix in code; documented.** Assignment 6 and my Power BI report count them too, so filtering them out would break the reconciliation. Added to the About page's data limitations |
| 3 | `ending_aum` uses the last month *that has AUM*, not the last month of the selection | risk | **Won't fix; documented.** It is the Assignment 6 / ICE 13 rule, and every advisor-year ends in December. Clarified on the About page and in the docstring |
| 4 | `requirements.txt` has no upper version limits | risk | **Partly fixed.** The assignment asks for minimum versions, so I kept `>=` and added major-version caps (`streamlit<2`, `pandas<4`, `plotly<8`) |
| 5 | `@st.cache_data` returns a copy of the 129,547-row client table on each rerun | nit | **Won't fix.** Pages respond instantly at this data size, and the cached-wrapper design is what the assignment asks for |
| 6 | `aum_trend()` wrote a column to a filtered slice (SettingWithCopyWarning on pandas 2.x) | nit | **Fixed** with `.copy()` |
| 7 | With no tiers or regions selected, the caption read "Client tier: " with nothing after it | nit | **Fixed.** It shows "none" |
| 8 | An advisor with AUM but no fees would get a NaN gap but be labeled "In line" | nit | **Fixed.** It is labeled "n/a" |
| 9 | Snapshot and fee dates are not rounded to the month like transaction dates | nit | **Won't fix.** Every date is the 1st, and `check_data.py` shows 0 duplicate rows |
| 10 | Two copies of `.streamlit/config.toml` (hw08 and repo root) | nit | **Won't fix.** Community Cloud reads only the root copy; both copies are kept identical |

After the fixes, all 11 tests pass and every page runs without errors.

---

## Deployment notes
- Main file on Community Cloud: `hw08/streamlit_app.py`, with Python 3.12.
- **Theme:** Community Cloud reads `.streamlit/config.toml` only from the repo root, so `mis3060-bi-ai/.streamlit/config.toml` is a copy of `hw08/.streamlit/config.toml`.
- **Data:** the repo's root `.gitignore` ignores `*.csv`, so the first deployment failed with `FileNotFoundError`. The six CSVs were added with `git add -f data/wildcat/*.csv`.
- All file paths are relative to the code file (`Path(__file__).resolve().parent.parent / "data" / "wildcat"`), and `.gitignore` keeps `.venv/` out of the repo.

## Known limitations
- **Synthetic data:** Wildcat Capital is fictional.
- **Market Change is a residual:** it includes investment performance plus fees and other cash effects, so it is not a pure market return. It is n/a in 2020, the first year.
- **Suspect returns:** 3,875 snapshot rows (~3%) are flagged. They are excluded from weighted alpha (and optionally from the Client Explorer), but their AUM still counts.
- **Risk profile** is filtered only on the Client Explorer, because the monthly table (month × tier × advisor) has no risk profile.
- **Power BI drill-through** is replaced by choosing one client tier in the sidebar; there is no right-click drill.
- **Narrow windows:** below roughly 1,200 px wide, the four KPI cards shorten their values ("$1…"). The full value shows at normal laptop width.
- **Sleeping app:** Community Cloud puts idle apps to sleep; the first visit after a while takes a moment to wake.

## AI use
How I used Claude, what I changed, and the errors my tests and checks caught are in [`claude/ai_use_log.md`](claude/ai_use_log.md). The managing-director summary on the About page is labeled AI-assisted and audited, with an audit table linking each number to its metric function and test.
