# HW7: Where Did 2024 Growth Come From? — Wildcat Capital Dashboard
MIS3060 Business Intelligence with AI | Villanova University | Megan Zuzarth

## Folder structure
| Path | Contents |
|---|---|
| `design_plan.md` | Audience, wireframes, visual choices, interaction plan, prototype comparison, formatting-measure section |
| `design/` · `design/prototypes/` | Wireframes · Claude visual prototypes |
| `scripts/00_make_extract.py` | Builds `data/growth_extract.csv` from the source CSVs |
| `data/growth_extract.csv` · `data/README.md` | 75-row extract (year × tier × region) · column definitions (balance vs. flow) |
| `dashboard/hw07.pbix` · `page1.png` · `page2.png` | Power BI report and screenshots |
| `scripts/01_reconcile_kpis.py` | Reconciles Power BI values to pandas; also runs the extract check |
| `powerbi/powerbi_export_query.dax` | DAX query that exports every reconciled value from Power BI |
| `reports/powerbi_values.csv` · `reports/kpi_reconciliation.csv` · `reports/extract_check.csv` | Values read from Power BI · reconciliation results · extract check |
| `claude/design_critique.md` · `before.png` · `after.png` | Claude design critique log and evidence |
| `executive_summary.md` | Audited executive summary |

## How to run
Source data: `hw06/` (the same Wildcat Capital Clean CSVs used in Assignment 6; the scripts accept the `(n)` download suffixes). From the `hw07` folder:

    python scripts/00_make_extract.py              # -> data/growth_extract.csv (75 rows)
    python scripts/01_reconcile_kpis.py --query    # -> powerbi/powerbi_export_query.dax
    # run that query in Power BI DAX query view, paste the grid into reports/powerbi_values.csv
    python scripts/01_reconcile_kpis.py            # -> reports/kpi_reconciliation.csv + extract_check.csv

**Result:** 28/28 KPI rows reconcile within tolerance (currency ±$0.01, ratios/bps ±0.0001).

## Claude Code review — `00_make_extract.py`
Claude Desktop drafted the script; Claude Code reviewed it against the requirements and the source CSVs. It found no correctness bugs and flagged these risks:

| # | What Claude Code flagged | What I changed / why not |
|---|---|---|
| 1 | The prior-year check could never fail: `ending_aum` was filled with 0, so a segment with no December snapshot would show $0 (DAX returns BLANK) and inflate the next year's market change. | **Accepted.** Only `net_flows` is filled with 0; a missing balance stays blank, and an added assert stops the script if any segment lacks a December balance. |
| 2 | A year with no December snapshot (e.g., a partial final year) would be dropped silently. | **Accepted.** Added an assert that the December-snapshot years equal the transaction years. |
| 3 | Two snapshot dates in one December would be summed. | **Accepted.** Added an assert of exactly one December snapshot date per year. |
| 4 | `isin(["Deposit","Withdrawal"])` is case-sensitive, but the DAX `=` comparison is not. | **Accepted.** `txn_type` is now trimmed and lower-cased before matching. |
| 5 | Fact `advisor_id` equals `dim_client[advisor_id]` on every row, so the data can't prove which join path is used. | **No code change.** The script joins on the fact row's `advisor_id`, matching the model's relationships. I note that both paths give the same result in this data. |
| 6 | The source folder isn't confirmed to match the model's data. | **Checked in Power BI:** a DAX query of Ending AUM, Ending AUM LY and Net Flows by year matches the extract's yearly totals to the cent for all five years, and Market Change matches for 2021–2024. 2020 Market Change was $8.08B in Power BI because the blank prior-year balance was treated as 0; I added an `ISBLANK` guard so it is blank, matching the extract. |
| 7 | Rounding happened after `market_change` was computed, so recomputing the identity from the CSV could be off by ~$0.02. | **Accepted.** The three inputs are rounded first, then `market_change` is computed from them, so the identity holds to the cent in the CSV. |
| 8 | (Found when running the reconcile script) The default source `hw04/data/clean` is an older copy of the CSVs without `is_return_suspect`; Assignment 6 and the Power BI model use the CSVs in `hw06/`. | **Changed:** both scripts now read `hw06/` (accepting the `(n)` download suffixes, like the HW6 script). The re-run extract is identical. |

## Claude Code review — `01_reconcile_kpis.py`
Extended from `hw06/scripts/01_reconcile_measures.py` (same tolerances, CSV format and blank handling). Claude Code reviewed it:

| # | What Claude Code flagged | What I changed / why not |
|---|---|---|
| 1 | **Bug (latent):** Market Change went blank in pandas when Net Flows or Ending AUM was blank, but DAX treats a blank inside the subtraction as 0, so any slice with no 2024 deposits/withdrawals would false-mismatch. | **Fixed.** Blank Net Flows / Ending AUM count as 0 inside the formula; only a blank Ending AUM LY blanks the result (matching the `ISBLANK` guard). |
| 2 | **Bug (latent):** `extract_check` called `to_number()` without the `try/except` that `compare()` has, so one value like `$1.2B` would crash the run before `extract_check.csv` was written. | **Fixed.** Unreadable values are flagged in a new `note` column instead of crashing. |
| 3 | `txn_type` is matched exactly (`== "Deposit"`), but DAX text comparison ignores case and the extract script normalizes it. | **Fixed.** Transaction types are lower-cased before matching, like DAX. 2024 only has "Deposit"/"Withdrawal", so results are unchanged. |
| 4 | The region join can't be proven by this data: every fact `advisor_id` equals `dim_client[advisor_id]`, so a model routing region through `dim_client` would also pass. | **No code change.** Noted here and in the `00_make_extract.py` review (#5): the 10 region rows passing shows the numbers agree, not which relationship path the model uses. I confirmed the path in Model view (fact `advisor_id` → `dim_advisor`). |
| 5 | The extract check compared the extract only to Power BI, so missing Power BI values would read as a mismatch with no reason given. | **Fixed.** The check now also compares to the pandas value, and a `note` column says "missing Power BI value" when that is the cause. |
| 6 | The tier/region lists come from the fact tables, but DAX uses `VALUES(dim_*)`; an empty tier/region would appear on one side only. | **No change.** The script already reports one-sided rows loudly, and every tier and region has 2024 data. |
| 7 | The DAX export query wasn't saved in `hw07/`, so the export couldn't be reproduced. | **Fixed.** Ran `--query` and committed `powerbi/powerbi_export_query.dax`. |
| 8 | Nit: the docstring said "+ Ending AUM LY, Market Change inputs", but Ending AUM LY is the only extra row. | **Fixed** the docstring. |

## Extract check
The 2024 rows of `data/growth_extract.csv`, summed to tier and to region, were compared with the matching rows of `kpi_reconciliation.csv` (Power BI) and of the pandas values by `01_reconcile_kpis.py` (output: `reports/extract_check.csv`).

| Slice (2024) | Net flows | Market change | Match |
|---|---:|---:|---|
| Tier = HNW | $25,227,406.26 | $393,139,597.65 | ✅ |
| Tier = Retail | $44,184,047.61 | $41,472,801.61 | ✅ |
| Tier = UHNW | $8,101,601.39 | $1,572,474,887.34 | ✅ |
| Region = Mid-Atlantic | $22,187,226.96 | $598,795,967.58 | ✅ |
| Region = Midwest | $1,799,229.70 | $58,661,621.61 | ✅ |
| Region = Northeast | $32,200,393.44 | $703,081,496.10 | ✅ |
| Region = Southeast | $16,770,096.18 | $479,273,300.29 | ✅ |
| Region = West | $4,556,108.98 | $167,274,901.02 | ✅ |

**Result: 16/16 values match within $0.01.** The tiers sum to the firm totals (net flows $77,513,055.26; market change $2,007,087,286.60), and so do the regions.

## Filter audit
### Page 1 — Growth Drivers
| Level | Filter / interaction | Effect on numbers |
|---|---|---|
| Report (all pages) | None | — |
| Page | None | — |
| Visual | Year slicer: `year` is not blank | Only hides the blank "--" option in the slicer list; filters no other visual. |
| Visual | Field "is (All)" entries on each visual | Power BI lists the fields a visual uses; "(All)" filters nothing. |
| Slicer | `dim_date[year]` = 2024 (saved) | Filters every visual on the page — intended and visible. |
| Slicer | `dim_client[risk_profile]`, nothing selected | No filter while empty; when used it filters every visual and is visible. |
| Edited interaction | Tier chart → 4 KPI cards: **None** | Clicking a tier does not change the cards, so they always show the firm total for the slicer selection. Labeled "Firm total" on each card so this is not silent. |
| Edited interaction | Tier chart → region chart and waterfall: **Filter** (instead of highlight) | Clicking a tier filters them to that tier; the selected bar stays highlighted, so it is visible. |
| Edited interaction | Region chart → 4 KPI cards: **None**; → tier chart and waterfall: **Filter** | Same as above. |

### Page 2 — Segment Detail
| Level | Filter / interaction | Effect on numbers |
|---|---|---|
| Drill-through | `dim_client[client_tier]`, **Keep all filters = On** | Filters the page to the tier drilled from, and carries over the year (2024) and risk-profile selections. The subtitle names the tier and year, so it is visible. |
| Visual | Top 10 table: `client_id` Top N = 10 by Ending AUM | Shows only the 10 largest clients; totals are turned off so the table total isn't mistaken for segment AUM. |
| Page / report | None | — |
| Edited interactions | None | — |

**Conclusion:** every filter is either intended and visible on the page (slicers, the drill-through subtitle, "Firm total" card labels) or changes nothing (the blank-year filter and the "is (All)" entries). No filter changes a number silently.

## Notes
- **Market Change guard:** the assignment formula gave $8.08B for 2020 because a blank `Ending AUM LY` counts as 0. The measure uses `IF(ISBLANK([Ending AUM LY]), BLANK(), …)`, so 2020 is blank, matching the extract.
- **Measures aligned with Assignment 6:** Fee Yield (bps) = annualized fees ÷ sum of monthly AUM; AUM-Weighted Alpha uses the last snapshot and excludes `is_return_suspect` rows; Alpha Signal uses ±2% thresholds (Outperforming / In line / Lagging).
- **CSV files:** the repo's `.gitignore` ignores `*.csv` below the top level of each `hw*` folder, so `data/` and `reports/` CSVs were added with `git add -f`.
