"""About: KPI definitions, data limitations and the audited AI-assisted summary."""

import pandas as pd
import streamlit as st

from wildcat.ui import filter_caption

st.title("About this app")
st.subheader("Every number in this app comes from one tested Python module, using the same "
             "definitions as the Assignment 6 measures and the Assignment 7 Power BI report")
filter_caption("(this page is static: the summary below is for 2024, all tiers and regions)")

# --- AI-assisted, audited summary ------------------------------------------
# Static text: no live API calls. Drafted by Claude from the verified 2024
# numbers, then edited and checked line by line (see the audit table).
SUMMARY = """
Wildcat Capital ended 2024 with **$12.73B** in AUM, up **19.6%** from $10.64B. But that growth
came mostly from the market, not from new clients: market change added **$2.01B**, while net
new money added just **$77.5M**, an organic growth rate of **0.73%**. UHNW clients make up
about three quarters of AUM and carried most of the market gain. Retail is small, but it is our
fastest-growing tier from new money. Fees reached **$48.7M** at an effective rate of **45.5 bps**,
and advisors price close to that firm rate. Portfolios also beat their benchmarks by **1.45%** (AUM-weighted, suspect returns excluded), which gives advisors a strong story to tell
prospects. My recommendation: set a firm-wide organic growth target for 2025 and build referral
and prospecting campaigns around that performance record, so next year's growth does not depend
on another strong market.
"""

st.markdown("### Summary for the managing director")
st.caption("🤖 **AI-assisted and audited:** drafted with Claude from the verified 2024 numbers, "
           "then edited and checked against the metrics module and tests (table below).")
with st.container(border=True):
    st.markdown(SUMMARY)

st.markdown("#### Audit: where each number comes from")
audit = pd.DataFrame([
    ["$12.73B", "Ending AUM 2024", "metrics.ending_aum", "test_firm_kpis_2024 · README reconciliation row 1"],
    ["19.6% / $10.64B", "AUM YoY % / Ending AUM LY", "metrics.growth_split", "test_growth_split_2024"],
    ["$2.01B", "Market Change 2024", "metrics.growth_split", "test_growth_split_2024 · README row 2"],
    ["$77.5M", "Net Flows 2024", "metrics.net_flows", "test_firm_kpis_2024"],
    ["0.73%", "Organic Growth 2024", "metrics.growth_split", "test_growth_split_2024"],
    ["$48.7M", "Total Fees 2024", "metrics.total_fees", "test_firm_kpis_2024"],
    ["45.5 bps", "Effective Fee Rate 2024", "metrics.effective_fee_rate_bps", "test_firm_kpis_2024 · README row 3"],
    ["1.45%", "Weighted alpha 2024", "metrics.weighted_alpha", "test_weighted_alpha_2024"],
    ["~3/4 of AUM (UHNW)", "UHNW Ending AUM ÷ firm ($9.65B ÷ $12.73B = 76%)", "metrics.ending_aum",
     "Growth Overview › By client tier table"],
], columns=["Number in summary", "Metric", "Function", "Test / reconciliation"])
st.dataframe(audit, hide_index=True, width="stretch")

# --- KPI definitions ----------------------------------------------------------
st.markdown("### KPI definitions")
definitions = pd.DataFrame([
    ["Ending AUM", "Balance", "Sum of client AUM in the last month of the selection that has AUM (same rule as Assignment 6). Never summed across months."],
    ["Ending clients", "Balance", "Number of clients in the last month of the selection."],
    ["Net Flows", "Flow", "Deposits − Withdrawals, summed (Buy, Sell, Dividend and Advisory Fee rows are ignored)."],
    ["Total Fees", "Flow", "Sum of fee amounts."],
    ["Effective Fee Rate", "Rate", "Fees × 12 × 10,000 ÷ fee basis (aum_basis), recomputed from sums."],
    ["Fee Yield", "Rate", "Fees × 12 × 10,000 ÷ sum of monthly AUM, recomputed from sums."],
    ["Market Change", "Derived", "(Ending AUM − Ending AUM last year) − Net Flows. n/a in 2020 (no prior year)."],
    ["Organic Growth", "Rate", "Net Flows ÷ Ending AUM last year. n/a in 2020."],
    ["Weighted alpha", "Rate", "Σ(AUM × active alpha YTD) ÷ Σ AUM at the last month, suspect returns excluded."],
    ["Avg AUM per client", "Derived", "Ending AUM ÷ Ending clients (both balances at the last month)."],
    ["Alpha signal", "Label", "≥ +2% Outperforming · ≤ −2% Lagging · otherwise In line (same thresholds as the Power BI measure)."],
    ["Fee gap flag", "Label", "Advisor fee rate − firm fee rate (same filters); flagged at 3+ bps either way."],
], columns=["KPI", "Type", "Definition"])
st.dataframe(definitions, hide_index=True, width="stretch")

# --- Data limitations -------------------------------------------------------
st.markdown("### Data limitations")
st.markdown("""
- **Synthetic data.** Wildcat Capital is a fictional firm; the data is generated for teaching and
  does not describe real clients or markets.
- **Market Change is a residual.** It is whatever AUM change net flows do not explain, so it also
  absorbs anything else (fees deducted, dividends, clients joining or leaving, data errors). It is
  not a pure investment return, and it has no value in 2020, the first year.
- **Suspect returns.** 3,875 snapshot rows (about 3%) have `is_return_suspect = 1`. They are
  excluded from weighted alpha and can be excluded on the Client Explorer; their AUM is still counted.
- **Monthly snapshots.** AUM is a month-start snapshot; the app cannot show movements within a month.
- **Post-departure transactions.** 516 deposit/withdrawal rows are flagged `is_post_departure_txn = 1`.
  They are counted in Net Flows, as in Assignment 6 and the Power BI report (about +$1.6M in 2023; no
  effect on the 2024 numbers).
- **Departed clients** appear until their last snapshot; balances on every page use the last month
  of the selection.
""")
