"""Advisor Explorer: scorecard for every advisor, then a drill into one advisor."""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat import metrics as m
from wildcat.ui import ACCENT, GREY, selection, filter_caption, stop_if_empty, style_fig, aum_trend

GAP_FLAG_BPS = 3   # fee rate 3+ bps away from the firm rate gets a flag

segment, year_df, year = selection()
stop_if_empty(year_df)

firm_rate = m.effective_fee_rate_bps(year_df)

# --- Scorecard: one row per advisor, every number from metrics.py ---------
rows = []
for (advisor_id, advisor, region), adv in year_df.groupby(["advisor_id", "advisor", "region"]):
    aum = m.ending_aum(adv)
    if aum == 0:
        continue
    rate = m.effective_fee_rate_bps(adv)
    gap = rate - firm_rate
    if math.isnan(gap):
        flag = "n/a"
    elif gap <= -GAP_FLAG_BPS:
        flag = "▼ Below firm"
    elif gap >= GAP_FLAG_BPS:
        flag = "▲ Above firm"
    else:
        flag = "● In line"
    rows.append({
        "advisor_id": advisor_id, "advisor": advisor, "region": region,
        "ending_aum": aum / 1e6, "clients": m.ending_clients(adv),
        "fees": m.total_fees(adv) / 1e6, "fee_rate": rate, "gap": gap, "flag": flag,
        "alpha": m.weighted_alpha(adv) * 100,
    })
scorecard = pd.DataFrame(rows).sort_values("ending_aum", ascending=False)

flagged = scorecard[scorecard["gap"].abs() >= GAP_FLAG_BPS]
leader = scorecard.iloc[0]

st.title("Advisor Explorer")
st.subheader(f"{len(flagged)} of {len(scorecard)} advisors price {GAP_FLAG_BPS}+ bps away from the firm rate "
             f"of {firm_rate:.1f} bps; {leader['advisor']} manages the most AUM "
             f"({m.money(leader['ending_aum'] * 1e6)})")
filter_caption()

left, right = st.columns([3, 2])
with left:
    st.markdown("**Advisor scorecard** (sorted by Ending AUM)")
    st.dataframe(
        scorecard.drop(columns="advisor_id"), hide_index=True, width="stretch", height=420,
        column_config={
            "advisor": st.column_config.TextColumn("Advisor"),
            "region": st.column_config.TextColumn("Region"),
            "ending_aum": st.column_config.NumberColumn("Ending AUM", format="$%.1fM"),
            "clients": st.column_config.NumberColumn("Clients", format="%d"),
            "fees": st.column_config.NumberColumn("Fees", format="$%.2fM"),
            "fee_rate": st.column_config.NumberColumn("Fee rate", format="%.1f bps"),
            "gap": st.column_config.NumberColumn("Gap vs firm", format="%+.1f bps",
                                                 help=f"Advisor fee rate − firm fee rate ({firm_rate:.1f} bps)"),
            "flag": st.column_config.TextColumn("Flag", help=f"Flag when the gap is {GAP_FLAG_BPS} bps or more"),
            "alpha": st.column_config.NumberColumn("Alpha (YTD)", format="%+.2f%%",
                                                   help="AUM-weighted active alpha, suspect returns excluded"),
        },
    )
with right:
    st.markdown(f"**Fee rate gap vs. firm (bps)**: advisors {GAP_FLAG_BPS}+ bps away highlighted")
    bars = scorecard.sort_values("gap")
    colors = [ACCENT if abs(gap) >= GAP_FLAG_BPS else GREY for gap in bars["gap"]]
    fig = go.Figure(go.Bar(
        x=bars["gap"], y=bars["advisor"], orientation="h", marker_color=colors,
        hovertemplate="%{y}: %{x:+.1f} bps vs firm<extra></extra>",
    ))
    fig.update_xaxes(ticksuffix=" bps", zeroline=True, zerolinecolor="#9CA3AF", title=None)
    fig.update_yaxes(title=None, showgrid=False)
    st.plotly_chart(style_fig(fig, height=420), width="stretch")

# --- Drill into one advisor ----------------------------------------------
st.divider()
names = scorecard["advisor"].tolist()
pick = st.selectbox("Drill into an advisor", names, key="advisor_pick")
row = scorecard[scorecard["advisor"] == pick].iloc[0]
adv_segment = segment[segment["advisor_id"] == row["advisor_id"]]
adv_year = adv_segment[adv_segment["year"] == year]
adv_split = m.growth_split(adv_segment, year)

st.subheader(f"{pick} ({row['region']}): {m.money(row['ending_aum'] * 1e6)} for "
             f"{row['clients']:,} clients, fee rate {row['flag'].split(' ', 1)[-1].lower()}")

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Ending AUM", m.money(adv_split["ending_aum"]),
          None if math.isnan(adv_split["aum_yoy_pct"]) else f"{adv_split['aum_yoy_pct']:+.1%} vs {year - 1}",
          border=True)
k2.metric("Clients", f"{row['clients']:,}", border=True)
k3.metric("Net flows", m.money(adv_split["net_flows"]), border=True)
k4.metric("Fee rate", f"{row['fee_rate']:.1f} bps", f"{row['gap']:+.1f} bps vs firm",
          delta_color="off", border=True)
alpha = m.weighted_alpha(adv_year)
k5.metric("Alpha (YTD)", "n/a" if math.isnan(alpha) else f"{alpha:+.2%}", m.alpha_signal(alpha),
          delta_color="off", border=True)

t_left, t_right = st.columns([2, 3])
with t_left:
    st.markdown(f"**{pick}: AUM trend, {year} highlighted**")
    st.plotly_chart(aum_trend(adv_segment, year), width="stretch")
with t_right:
    clients = st.session_state["clients"]
    last_month = adv_year.loc[adv_year["ending_aum"] > 0, "month"].max()
    top10 = clients[
        (clients["advisor_id"] == row["advisor_id"])
        & (clients["month"] == last_month)
        & (clients["client_tier"].isin(st.session_state["tiers"]))
    ].nlargest(10, "aum")
    st.markdown(f"**Top 10 clients by AUM ({last_month:%b %Y})**")
    st.dataframe(
        top10.assign(aum=top10["aum"] / 1e6, return_ytd=top10["return_ytd"] * 100,
                     active_alpha_ytd=top10["active_alpha_ytd"] * 100)[
            ["client", "client_tier", "risk_profile", "aum", "return_ytd", "active_alpha_ytd", "is_return_suspect"]
        ],
        hide_index=True, width="stretch",
        column_config={
            "client": "Client", "client_tier": "Tier", "risk_profile": "Risk profile",
            "aum": st.column_config.NumberColumn("AUM", format="$%.2fM"),
            "return_ytd": st.column_config.NumberColumn("Return YTD", format="%.2f%%"),
            "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="%+.2f%%"),
            "is_return_suspect": st.column_config.CheckboxColumn("Suspect return"),
        },
    )
