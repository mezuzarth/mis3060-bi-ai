"""Client Explorer: filter clients, download the list, and look at one client's return vs. benchmark."""

import math

import plotly.graph_objects as go
import streamlit as st

from wildcat import metrics as m
from wildcat.ui import ACCENT, GREY, filter_caption, style_fig

clients = st.session_state["clients"]
year = st.session_state["year"]

# Shared sidebar filters (tier + region + year)
in_scope = clients[
    (clients["year"] == year)
    & clients["client_tier"].isin(st.session_state["tiers"])
    & clients["region"].isin(st.session_state["regions"])
]
if in_scope.empty:
    st.title("Client Explorer")
    filter_caption()
    st.warning("No clients for this selection. Select at least one client tier and one region in the sidebar.")
    st.stop()

# Clients are a balance: use each client's position in the LAST month of the selection
last_month = in_scope["month"].max()
book = in_scope[in_scope["month"] == last_month]

# --- Page-specific filters -------------------------------------------------
RISK = sorted(clients["risk_profile"].dropna().unique().tolist())
AUM_MAX_M = math.ceil(clients["aum"].max() / 1e6)

st.title("Client Explorer")
f1, f2, f3 = st.columns([3, 3, 2])
risk = f1.multiselect("Risk profile", RISK, default=RISK, key="risk")
aum_range = f2.slider("AUM range ($M)", 0, AUM_MAX_M, (0, AUM_MAX_M), key="aum_range")
exclude_suspect = f3.checkbox("Exclude suspect returns", value=True, key="exclude_suspect",
                              help="Drop clients whose return for this month is flagged as suspect.")

view = book[
    book["risk_profile"].isin(risk)
    & book["aum"].between(aum_range[0] * 1e6, aum_range[1] * 1e6)
]
if exclude_suspect:
    view = view[view["is_return_suspect"] == 0]

filter_caption(
    f"Risk: {'All' if set(risk) == set(RISK) else ', '.join(risk) or 'none'} · "
    f"AUM ${aum_range[0]}M–${aum_range[1]}M · Suspect returns {'excluded' if exclude_suspect else 'included'} · "
    f"Balances as of {last_month:%b %Y}"
)

if view.empty:
    st.warning("No clients match these filters. Widen the risk profile or AUM range.")
    st.stop()

view = view.sort_values("aum", ascending=False)
outperform = (view["active_alpha_ytd"] > 0).mean()
st.subheader(f"{len(view):,} clients with {m.money(view['aum'].sum())} in AUM: "
             f"{outperform:.0%} are beating their benchmark YTD")

# --- Client list + download -----------------------------------------------
list_cols = ["client_id", "client", "client_tier", "risk_profile", "advisor", "region", "benchmark",
             "aum", "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"]
st.dataframe(
    view[list_cols].assign(
        aum=view["aum"] / 1e6,
        return_ytd=view["return_ytd"] * 100,
        benchmark_return_ytd=view["benchmark_return_ytd"] * 100,
        active_alpha_ytd=view["active_alpha_ytd"] * 100,
    ),
    hide_index=True, width="stretch", height=360,
    column_config={
        "client_id": st.column_config.NumberColumn("ID", format="%d"),
        "client": "Client", "client_tier": "Tier", "risk_profile": "Risk profile",
        "advisor": "Advisor", "region": "Region", "benchmark": "Benchmark",
        "aum": st.column_config.NumberColumn("AUM", format="$%.2fM"),
        "return_ytd": st.column_config.NumberColumn("Return YTD", format="%.2f%%"),
        "benchmark_return_ytd": st.column_config.NumberColumn("Benchmark YTD", format="%.2f%%"),
        "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="%+.2f%%"),
        "is_return_suspect": st.column_config.CheckboxColumn("Suspect return"),
    },
)
st.download_button(
    "Download client list (CSV)",
    data=view[list_cols].to_csv(index=False).encode("utf-8"),
    file_name=f"wildcat_clients_{last_month:%Y_%m}.csv",
    mime="text/csv",
)

# --- Detail view: one client ----------------------------------------------
st.divider()
labels = {f"{r.client} (#{r.client_id}) · {m.money(r.aum)}": r.client_id
          for r in view[["client", "client_id", "aum"]].itertuples()}
pick = st.selectbox("Look at one client", list(labels), key="client_pick")
client_id = labels[pick]
history = in_scope[in_scope["client_id"] == client_id].sort_values("month")
latest = history.iloc[-1]

alpha = latest["active_alpha_ytd"]
verdict = "ahead of" if alpha > 0 else "behind"
st.subheader(f"{latest['client']} is {abs(alpha):.2%} {verdict} the {latest['benchmark']} YTD")
st.caption(f"{latest['client_tier']} · {latest['risk_profile']} · Advisor: {latest['advisor']} "
           f"({latest['region']}) · Benchmark: {latest['benchmark']}")

d1, d2, d3, d4 = st.columns(4)
d1.metric("AUM", m.money(latest["aum"]), border=True)
d2.metric("Return YTD", f"{latest['return_ytd']:.2%}", border=True)
d3.metric("Benchmark YTD", f"{latest['benchmark_return_ytd']:.2%}", border=True)
d4.metric("Alpha YTD", f"{alpha:+.2%}", m.alpha_signal(alpha), delta_color="off", border=True)

fig = go.Figure()
fig.add_scatter(x=history["month"], y=history["benchmark_return_ytd"] * 100, mode="lines",
                name=latest["benchmark"], line=dict(color=GREY, width=2, dash="dash"),
                hovertemplate="%{x|%b %Y}: %{y:.2f}%<extra></extra>")
fig.add_scatter(x=history["month"], y=history["return_ytd"] * 100, mode="lines+markers",
                name="Client return", line=dict(color=ACCENT, width=3),
                hovertemplate="%{x|%b %Y}: %{y:.2f}%<extra></extra>")
suspect = history[history["is_return_suspect"] == 1]
if not suspect.empty:
    fig.add_scatter(x=suspect["month"], y=suspect["return_ytd"] * 100, mode="markers",
                    name="Suspect return", marker=dict(color="#C0392B", size=11, symbol="x"))
fig.update_yaxes(ticksuffix="%", title="Return YTD", zeroline=True, zerolinecolor="#9CA3AF")
fig.update_xaxes(title=None)
st.plotly_chart(style_fig(fig, height=360), width="stretch")
if not suspect.empty:
    st.caption("✖ marks months whose return is flagged as suspect; treat those values with caution.")
