# Claude Code review: raw output (Part F.2)

Prompt: review the whole hw08/ folder for balances vs. flows, caching, empty states, deployment readiness and other risks; no file changes. My fix / won't-fix decisions are in ../README.md.

```text
I found one confirmed bug and nothing that breaks the core business rules. I didn't change any files.

What I checked: I read every file, profiled the six CSVs, ran your 11 tests (all pass), and drove all four pages through 48 filter combinations with Streamlit's test runner. That covered every year, each tier alone, no tiers, no regions, no risk profile, a narrow AUM range, and suspect returns on and off. I also looked at what happens to the drill-down pickers when the filters change. None of these produced a traceback. Every empty selection showed a warning and stopped the page, and a picker whose value disappears falls back quietly to the first option.

Your five checks:

Balances and flows: Correct. AUM and clients use the last month, fees and net flows are summed, rates are recomputed from sums, and net flows count only Deposit and Withdrawal rows. 2020 gives NaN, and alpha excludes suspect returns. The data is clean: no orphan keys, no NaN values, every snapshot and fee date is the 1st of a month, and no withdrawal amount is negative.
Caching: Each CSV is read once. No page changes the cached data in place.
Empty states: All handled.
Deployment: Paths are relative and there are no deprecated arguments. On Cloud, Streamlit uses your hw08/requirements.txt and the repo-root .streamlit/config.toml, which is identical to the one in hw08/.
Other: See the table.
#	Finding	File : line	Severity	Suggested fix
1	The headline can say over 100%. When AUM and market change are up but net flows are negative, the share is above 1. I found 4 cases, e.g. 2021, UHNW + Midwest reads "Market gains drove 102% of the growth, new money only -2%".	growth_overview.py:24-27	bug	Add and g["net_flows"] >= 0 to the condition, so negative-flow cases use the "Market change of X vs. net flows of Y" wording.
2	Net flows include 516 deposit/withdrawal rows flagged is_post_departure_txn = 1, adding about +$1.56M to 2023 net flows. That changes the 2023 Market Change and Organic Growth but not your 2024 numbers. The code never mentions the flag.	data.py:78-79	risk	Decide whether these count (Assignment 6 doesn't filter them either), then filter them out or add a line about them to the About page's "Data limitations".
3	_last_month picks the last month that has AUM, not the last month of the selection. A segment whose AUM dropped to zero mid-year would show an old balance instead of $0. Every advisor-year in this data ends in December, so no number changes today.	metrics.py:24-29	risk	Use df["month"].max() (matching Power BI's LASTDATE), or keep the rule and write it in the docstring and the About page.
4	requirements.txt has no upper version limits. It allows pandas 2.x, but you only tested on streamlit 1.68, pandas 3.1.2 and plotly 7.2.0. A breaking release could take the deployed app down on its next reboot.	requirements.txt:1-3	risk	Pin the tested versions (streamlit==1.68.0, pandas==3.1.2, plotly==7.2.0).
5	@st.cache_data hands back a fresh copy on every rerun, so the 129,547-row client table is copied on each click and kept again in every user's session. The cache also holds all six raw tables, which are only needed to build the two derived tables.	streamlit_app.py:20-40	nit	Build both tables inside one cached function that returns only monthly and clients, and have pages call the cached getters instead of reading st.session_state.
6	trend["aum_b"] = … writes to a filtered slice. Under pandas 2.x, which your requirements still allow, that raises a SettingWithCopyWarning.	ui.py:77-78	nit	Add .copy() after the filter, or pin pandas 3 as in #4.
7	With no tiers or regions selected, the filter caption on the About and Client Explorer pages reads "Client tier: " with nothing after it.	ui.py:32	nit	Return "none" when chosen is empty.
8	An advisor with AUM but no fees would get a NaN fee rate and a NaN gap, but still be labeled "● In line". This data has no such advisor.	advisor_explorer.py:25-32	nit	Check math.isnan(gap) first and label it "n/a".
9	Snapshot and fee dates are used as the month key as-is, while transaction dates are rounded to the month. Every date is the 1st today, but a mid-month date would create extra rows that don't line up.	data.py:57, data.py:71	nit	Use the same .dt.to_period("M").dt.to_timestamp() as line 81.
10	There are two copies of .streamlit/config.toml. Cloud uses the repo-root copy and your local run uses the hw08/ copy, so a theme edit in one won't show in the other.	.streamlit/config.toml	nit	Keep them identical, or note in spec.md that the root copy is the deployed one.
The test script I used is at C:/Users/megzu/AppData/Local/Temp/claude/5e6e26a0cb6faeb7/f85ba302-7b11-4078-a846-888c14c722ec/scratchpad/probe.py if you want to re-run it after making fixes.
```
