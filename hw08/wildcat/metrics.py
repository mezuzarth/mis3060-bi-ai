"""KPI functions for Wildcat Capital Insights (same definitions as the Assignment 6 measures).

Every function takes an already-filtered monthly table from
wildcat.data.build_monthly() and returns one number (or a small dict).
No Streamlit code in this file, so the tests can call it directly.

Business rules:
- AUM and clients are BALANCES: take the last month in the selection, never sum across months.
- Fees and net flows are FLOWS: sum them over the selection.
- Rates are recomputed from sums, never averaged.
- Net flows = Deposits - Withdrawals only.
"""

import math

NAN = float("nan")

# Alpha signal thresholds (AUM-weighted active alpha, YTD): the same +/-2%
# thresholds as the Assignment 6 / Assignment 7 Alpha Signal measure.
ALPHA_OUTPERFORM = 0.02    # +2% or more  -> "Outperforming"
ALPHA_LAG = -0.02          # -2% or less  -> "Lagging"


def _last_month(df):
    """Last month in df that has AUM above 0 (the Assignment 6 rule), or None if there is none."""
    with_aum = df[df["ending_aum"] > 0]
    if with_aum.empty:
        return None
    return with_aum["month"].max()


def ending_aum(df):
    """Ending AUM = sum of AUM in the last month of df that has AUM (a balance, never summed across months)."""
    last = _last_month(df)
    if last is None:
        return 0.0
    return float(df.loc[df["month"] == last, "ending_aum"].sum())


def ending_clients(df):
    """Ending clients = number of clients in the last month of df that has AUM (a balance)."""
    last = _last_month(df)
    if last is None:
        return 0
    return int(df.loc[df["month"] == last, "clients"].sum())


def avg_aum_per_client(df):
    """Average AUM per client = Ending AUM / Ending clients (both balances); NaN if no clients."""
    clients = ending_clients(df)
    if clients == 0:
        return NAN
    return ending_aum(df) / clients


def total_fees(df):
    """Total fees = sum of fee amounts in df (a flow)."""
    return float(df["fees"].sum())


def net_flows(df):
    """Net flows = Deposits - Withdrawals summed over df (a flow)."""
    return float(df["net_flows"].sum())


def effective_fee_rate_bps(df):
    """Effective fee rate (bps) = sum of fees x 12 x 10,000 / sum of fee basis; NaN if no basis."""
    basis = df["fee_basis"].sum()
    if basis == 0:
        return NAN
    return float(df["fees"].sum() * 12 * 10_000 / basis)


def fee_yield_bps(df):
    """Fee yield (bps) = sum of fees x 12 x 10,000 / sum of monthly AUM; NaN if no AUM."""
    aum_months = df["ending_aum"].sum()
    if aum_months == 0:
        return NAN
    return float(df["fees"].sum() * 12 * 10_000 / aum_months)


def growth_split(df, year):
    """Split AUM growth in `year` into net flows and market change (NaN when there is no prior year)."""
    this_year = df[df["year"] == year]
    last_year = df[df["year"] == year - 1]

    end_aum = ending_aum(this_year)
    flows = net_flows(this_year)

    if _last_month(last_year) is None:   # first year (2020): no prior year
        end_aum_ly = NAN
    else:
        end_aum_ly = ending_aum(last_year)

    if math.isnan(end_aum_ly) or end_aum_ly == 0:
        yoy = market = organic = NAN
    else:
        yoy = (end_aum - end_aum_ly) / end_aum_ly
        market = (end_aum - end_aum_ly) - flows
        organic = flows / end_aum_ly

    return {
        "ending_aum": end_aum,
        "ending_aum_ly": end_aum_ly,
        "aum_yoy_pct": yoy,
        "net_flows": flows,
        "market_change": market,
        "organic_growth": organic,
    }


def weighted_alpha(df):
    """AUM-weighted active alpha at the last month = alpha_num / alpha_den (suspect returns excluded); NaN if none."""
    last = _last_month(df)
    if last is None:
        return NAN
    rows = df[df["month"] == last]
    den = rows["alpha_den"].sum()
    if den == 0:
        return NAN
    return float(rows["alpha_num"].sum() / den)


def alpha_signal(alpha):
    """Label an alpha like the Power BI Alpha Signal: >= +2% Outperforming, <= -2% Lagging, else In line."""
    if alpha is None or math.isnan(alpha):
        return "n/a"
    if alpha >= ALPHA_OUTPERFORM:
        return "Outperforming"
    if alpha <= ALPHA_LAG:
        return "Lagging"
    return "In line"


def money(x):
    """Format dollars as $12.73B, $48.7M or $512K; negatives as -$1.2M; missing as n/a."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e9:
        return f"{sign}${x / 1e9:.2f}B"
    if x >= 1e6:
        return f"{sign}${x / 1e6:.1f}M"
    return f"{sign}${x / 1e3:.0f}K"
