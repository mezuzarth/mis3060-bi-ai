# AI Use Log: HW8 Wildcat Capital Insights
MIS3060 | Megan Zuzarth

Tools: **Claude** (chat, for drafting code and text) and **Claude Code** in VS Code (for the review in Part F.2).
My professor allowed Claude on every step. My job was to describe what I needed, run everything, check
the numbers against my Assignment 6 values and my Assignment 7 Power BI report, and decide what to keep.

---

## Prompt 1: Split the ICE 13 data layer into `wildcat/data.py`

**Prompt (summary):** I uploaded the HW8 instructions and my ICE 13 project (`wildcat_data.py`, `check_data.py`,
the CSVs) and asked Claude to walk me through the assignment step by step, starting with the data layer: split
`wildcat_data.py` into `wildcat/data.py`, read `dim_benchmark` too, add `alpha_num` / `alpha_den` (suspect
returns excluded) to `build_monthly()`, and add `client_snapshots()`.

**What I used:** `wildcat/data.py` and an updated `check_data.py`.

**What I checked / changed:** I ran `python check_data.py`: 4,500 rows × 13 columns, months 2020-01 to 2024-12,
0 duplicates, 0 missing values, Dec 2024 Ending AUM **$12.73B** (= ICE 13 Checkpoint 2b), weighted alpha
1.45%, `client_snapshots` 129,547 rows. The data path had to go up one folder (`.parent.parent`), because
`data.py` now sits in `wildcat/`. The ICE 13 path would have raised `FileNotFoundError`.

---

## Prompt 2: KPI module and tests (`wildcat/metrics.py`, `tests/test_metrics.py`)

**Prompt (summary):** Move the KPI functions into `metrics.py` with no Streamlit code; add `ending_clients`,
`fee_yield_bps`, `growth_split`, `weighted_alpha`, `alpha_signal`; extend `money()` for negatives (`-$1.2M`)
and NaN (`n/a`); write pytest tests against my verified values, including a trap test and a first-year test.

**What I used:** both files. 10 tests at first, 11 after Prompt 5.

**What I checked / changed:** `pytest -q`: all pass. The expected values are my Assignment 6 / ICE 13 checkpoint
numbers: 2024 $12.73B, $48.7M, $77.5M, 45.5 bps; HNW $2.55B / 65.0 bps; Northeast $4.53B / 46.2 bps. The trap
test checks that Ending AUM is not the $135.5B sum of 12 monthly balances. I then compared Market Change
($2.01B) and Organic Growth (0.73%) with my Power BI report: same values.

---

## Prompt 3: The multi-page app (`streamlit_app.py`, `app_pages/`, `wildcat/ui.py`)

**Prompt (summary):** Build the entry point (cached data, shared sidebar with `key=` filters, `st.navigation`)
and the Growth Overview, Advisor Explorer, Client Explorer and About pages, following the required content and
the Week 11 design rules.

**What I used:** all page files. I ran the app locally and checked every page with the 2024 defaults: the cards
match the tests, and Jeffery Wagner's $3.18M / 42.1 bps match ICE 13 Checkpoint 6. I also checked that removing
all tiers shows a warning, that 2020 shows n/a, and that 2022 shows −$777.7M.

**Errors Claude made and fixed in this step:**
- The first advisor flag marked advisors 5+ bps **below** the firm rate, but every 2024 gap is between −3.4 and
  +8.2 bps, so it flagged nobody. It was changed to 3+ bps in either direction (6 advisors flagged).
- The headline read "AUM grew **+**19.6%" (double sign). Fixed to "grew 19.6%".

---

## Prompt 4: Screenshot check → number formats

**Prompt (summary):** I sent my screenshots and asked whether each one was good enough for Part D.

**Error caught by my check:** in the Growth Overview tier table, Claude had formatted Ending AUM in $M without
thousands separators, so UHNW showed **"$9647.6M"** and the chart axis "$1000M". That breaks the Week 11
readable-format rule. **Fix:** Ending AUM is shown in $B ($9.65B), the $M columns have commas (1,572.5), and
the axis reads $1,000M.

---

## Prompt 5: Rebuild my Assignment 7 report (`spec.md`, `design/`) ⭐ main error caught

**Prompt (summary):** I uploaded my Assignment 7 folder (README, design plan, both Power BI page screenshots)
and asked Claude to write `spec.md` and map every Power BI page and visual to Streamlit.

**What I used:** `spec.md`, `design/powerbi_to_streamlit_map.md` and `design/side_by_side.png`. The Power BI
Page 2 KPI cards were added to the Growth Overview as a "Segment detail" row.

**Error Claude made that my reconciliation caught:** Claude's `alpha_signal()` used **±0.5%** thresholds and the
label "Underperforming". My Assignment 6/7 Alpha Signal measure uses **±2%** and "Lagging". Comparing the app with
my Power BI Page 2 (UHNW, 2024) showed the mismatch: Power BI said **1.41% "In line"** and the app said
"Outperforming". **Fix:** thresholds and labels now match the DAX measure, the About page definition was
updated, and I added `test_uhnw_segment_matches_power_bi_page2` (244 clients, $39.54M avg AUM, 36.1 bps fee
yield, 1.41% alpha, "In line") so this can't drift again.

---

## Prompt 6: Audited summary for the managing director (About page, Part F.3)

**Prompt (summary):** I gave Claude my verified 2024 numbers ($12.73B, +19.6%, $10.64B, $2.01B, $77.5M, 0.73%,
$48.7M, 45.5 bps, 1.45%) and asked for a 120–150-word summary for the managing director.

**What I changed:** I directed the edits: add a recommendation the managing director can act on (an organic
growth target and referral/prospecting campaigns that use the 1.45% performance record); write it in a firm
insider's voice ("not from new clients", "our fastest-growing tier"); cut the deposits-minus-withdrawals
definition (it is in the KPI table) and the generic "takeaway" sentence. Final version: 138 words.

**My audit:** every number in the summary is listed in the audit table on the About page with its metric
function and the test that verifies it. I checked that no number was added beyond that table.

---

## Prompt 7: Deployment error

**What happened:** the first deployment failed with `FileNotFoundError` in `load_tables()`. Claude had assumed
the CSVs were already on GitHub because an earlier push was only 3 KB (it said Git had "reused" identical files).
That assumption was wrong. `git check-ignore -v` showed my repo's root `.gitignore` (line 30: `*.csv`) was
excluding them. **Fix:** `git add -f data/wildcat/*.csv` (the 10.4 MB push), then a reboot of the app.

---

## Prompt 8: Claude Code review of `hw08/` (Part F.2)

**Prompt:** in Claude Code, I asked for a review of the whole folder with no file changes: balances vs. flows,
caching, empty states, deployment readiness and other risks, as a numbered table. The findings and my decisions
are in `README.md` (section "Claude Code review"). It ran my 11 tests and 48 filter combinations, found 1 bug
(a headline that could say ">100% of growth… new money −2%" when net flows are negative), 3 risks and 6 nits.
I fixed 6 and documented or declined 4, with reasons.
