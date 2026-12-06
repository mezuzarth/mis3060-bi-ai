"""Growth Overview: rebuilds the Assignment 7 'Where did growth come from?' report."""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from wildcat import metrics as m
from wildcat.ui import ACCENT, GREY, selection, filter_caption, stop_if_empty, style_fig, aum_trend

segment, year_df, year = selection()
stop_if_empty(year_df)

g = m.growth_split(segment, year)
first_year = math.isnan(g["ending_aum_ly"])
prev = m.growth_split(segment, year - 1)   # for the Net Flows / Organic deltas

# --- Insight title --------------------------------------------------------
if first_year:
    title = f"{year}: Ending AUM of {m.money(g['ending_aum'])}. No prior year to compare"
else:
    change = g["ending_aum"] - g["ending_aum_ly"]
    if change > 0 and g["market_change"] > 0:
        share = g["market_change"] / change
        title = (f"{year}: AUM grew {g['aum_yoy_pct']:.1%} to {m.money(g['ending_aum'])}. "
                 f"Market gains drove {share:.0%} of the growth, new money only {1 - share:.0%}")
    else:
        title = (f"{year}: AUM changed {g['aum_yoy_pct']:+.1%} to {m.money(g['ending_aum'])}. "
                 f"Market change of {m.money(g['market_change'])} vs. net flows of {m.money(g['net_flows'])}")

st.title("Growth Overview")
st.subheader(title)
filter_caption()

# --- KPI cards ------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4)
c1.metric(
    "Ending AUM",
    m.money(g["ending_aum"]),
    None if first_year else f"{g['aum_yoy_pct']:+.1%} vs {year - 1}",
    help="AUM in the last month of the year (a balance: never summed across months).",
    border=True,
)
flows_delta = None
if not first_year and prev["net_flows"] != 0:
    flows_delta = f"{(g['net_flows'] - prev['net_flows']) / abs(prev['net_flows']):+.1%} vs {year - 1}"
c2.metric("Net Flows", m.money(g["net_flows"]), flows_delta,
          help="Deposits − Withdrawals, summed over the year.", border=True)
c3.metric("Market Change", m.money(g["market_change"]),
          help="(Ending AUM − Ending AUM last year) − Net Flows. n/a in the first year.",
          border=True)
organic_delta = None
if not first_year and not math.isnan(prev["organic_growth"]):
    organic_delta = f"{(g['organic_growth'] - prev['organic_growth']) * 100:+.2f} pp vs {year - 1}"
c4.metric("Organic Growth",
          "n/a" if first_year else f"{g['organic_growth']:.2%}",
          organic_delta,
          help="Net Flows ÷ Ending AUM last year.", border=True)

if first_year:
    st.info(f"{year} is the first year in the data, so there is no prior year to split growth into "
            "flows and market change. Choose a later year in the sidebar.")
else:
    # --- Flows vs. market: waterfall ------------------------------------
    left, right = st.columns([3, 2])
    with left:
        st.markdown(f"**From {m.money(g['ending_aum_ly'])} to {m.money(g['ending_aum'])}: "
                    f"net flows {m.money(g['net_flows'])}, market change {m.money(g['market_change'])}**")
        fig = go.Figure(go.Waterfall(
            x=[f"Ending AUM {year - 1}", "Net flows", "Market change", f"Ending AUM {year}"],
            measure=["absolute", "relative", "relative", "total"],
            y=[g["ending_aum_ly"] / 1e9, g["net_flows"] / 1e9, g["market_change"] / 1e9, 0],
            text=[m.money(g["ending_aum_ly"]), m.money(g["net_flows"]),
                  m.money(g["market_change"]), m.money(g["ending_aum"])],
            textposition="outside",
            connector=dict(line=dict(color=GREY, width=1)),
            increasing=dict(marker=dict(color=ACCENT)),
            decreasing=dict(marker=dict(color="#C0392B")),
            totals=dict(marker=dict(color=GREY)),
            hoverinfo="skip",
        ))
        fig.update_yaxes(rangemode="tozero", tickprefix="$", ticksuffix="B", title=None)
        fig.update_layout(showlegend=False)
        st.plotly_chart(style_fig(fig), width="stretch")
    with right:
        st.markdown(f"**AUM trend: {year} highlighted**")
        st.plotly_chart(aum_trend(segment, year), width="stretch")

    # --- The same split by client tier and by region ---------------------
    def split_by(column):
        """Growth split for every value of `column` (tier or region)."""
        rows = []
        for value, part in segment.groupby(column):
            s = m.growth_split(part, year)
            if s["ending_aum"] == 0:
                continue
            rows.append({column: value, **s})
        return pd.DataFrame(rows)

    def split_chart(table, column):
        """Horizontal stacked bars: net flows (grey) + market change (accent), sorted."""
        table = table.sort_values("ending_aum")
        fig = go.Figure()
        fig.add_bar(y=table[column], x=table["net_flows"] / 1e6, orientation="h",
                    name="Net flows", marker_color=GREY,
                    hovertemplate="%{y}: $%{x:,.1f}M net flows<extra></extra>")
        fig.add_bar(y=table[column], x=table["market_change"] / 1e6, orientation="h",
                    name="Market change", marker_color=ACCENT,
                    hovertemplate="%{y}: $%{x:,.1f}M market change<extra></extra>")
        fig.update_layout(barmode="relative")
        fig.update_xaxes(tickprefix="$", ticksuffix="M", title="Change in AUM ($M)",
                         zeroline=True, zerolinecolor="#9CA3AF")
        fig.update_yaxes(title=None, showgrid=False)
        return style_fig(fig, height=80 + 45 * len(table))

    def split_table(table, column, label):
        """Formatted table for the split (st.column_config, no pandas Styler)."""
        show = table.sort_values("ending_aum", ascending=False).assign(
            ending_aum=lambda d: d["ending_aum"] / 1e6,
            ending_aum_ly=lambda d: d["ending_aum_ly"] / 1e6,
            net_flows=lambda d: d["net_flows"] / 1e6,
            market_change=lambda d: d["market_change"] / 1e6,
            aum_yoy_pct=lambda d: d["aum_yoy_pct"] * 100,
            organic_growth=lambda d: d["organic_growth"] * 100,
        )[[column, "ending_aum", "aum_yoy_pct", "net_flows", "market_change", "organic_growth"]]
        st.dataframe(
            show, hide_index=True, width="stretch",
            column_config={
                column: st.column_config.TextColumn(label),
                "ending_aum": st.column_config.NumberColumn("Ending AUM", format="$%.1fM"),
                "aum_yoy_pct": st.column_config.NumberColumn("AUM YoY", format="%+.1f%%"),
                "net_flows": st.column_config.NumberColumn("Net flows", format="$%.1fM"),
                "market_change": st.column_config.NumberColumn("Market change", format="$%.1fM"),
                "organic_growth": st.column_config.NumberColumn("Organic growth", format="%.2f%%"),
            },
        )

    tier_split = split_by("client_tier")
    region_split = split_by("region")

    st.divider()
    tab_tier, tab_region = st.tabs(["By client tier", "By region"])
    with tab_tier:
        top = tier_split.sort_values("market_change", ascending=False).iloc[0]
        best_organic = tier_split.sort_values("organic_growth", ascending=False).iloc[0]
        st.markdown(f"**{top['client_tier']} added the most market value ({m.money(top['market_change'])}); "
                    f"{best_organic['client_tier']} grew fastest from new money "
                    f"({best_organic['organic_growth']:.1%} organic)**")
        st.plotly_chart(split_chart(tier_split, "client_tier"), width="stretch")
        split_table(tier_split, "client_tier", "Client tier")
    with tab_region:
        top = region_split.sort_values("market_change", ascending=False).iloc[0]
        st.markdown(f"**{top['region']} led on both market change ({m.money(top['market_change'])}) "
                    f"and AUM ({m.money(top['ending_aum'])})**"
                    if top["ending_aum"] == region_split["ending_aum"].max()
                    else f"**{top['region']} added the most market value ({m.money(top['market_change'])})**")
        st.plotly_chart(split_chart(region_split, "region"), width="stretch")
        split_table(region_split, "region", "Region")
