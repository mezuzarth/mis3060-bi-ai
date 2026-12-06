"""Shared Streamlit helpers used by every page: the current selection, the
filter caption, empty states and chart styling.

(Streamlit code lives here and in the pages, never in metrics.py.)
"""

import plotly.graph_objects as go
import streamlit as st

ACCENT = "#00205B"   # Villanova navy: the one accent color
GREY = "#B8BFCA"     # everything that is not the point of the chart
DARK_GREY = "#6B7280"


def selection():
    """Return (segment, year_df, year) for the shared sidebar filters.

    segment = all years for the selected tiers and regions (needed for
    "last year" comparisons and trends); year_df = the selected year only.
    """
    monthly = st.session_state["monthly"]
    year = st.session_state["year"]
    segment = monthly[
        monthly["client_tier"].isin(st.session_state["tiers"])
        & monthly["region"].isin(st.session_state["regions"])
    ]
    return segment, segment[segment["year"] == year], year


def _describe(chosen, all_values):
    """'All' when every value is chosen, otherwise the chosen values."""
    if not chosen:
        return "none"
    return "All" if set(chosen) == set(all_values) else ", ".join(chosen)


def filter_caption(extra=""):
    """Caption stating the active sidebar filters (plus any page filters)."""
    monthly = st.session_state["monthly"]
    text = (
        f"**Filters:** Year {st.session_state['year']} · "
        f"Client tier: {_describe(st.session_state['tiers'], monthly['client_tier'].unique())} · "
        f"Region: {_describe(st.session_state['regions'], monthly['region'].unique())}"
    )
    if extra:
        text += f" · {extra}"
    st.caption(text)


def stop_if_empty(df, what="this selection"):
    """Show a warning and stop the page when df has no data."""
    no_aum = "ending_aum" in df.columns and df["ending_aum"].sum() == 0
    if df.empty or no_aum:
        st.warning(
            f"No data for {what}. Widen the filters in the sidebar "
            "(select at least one client tier and one region)."
        )
        st.stop()


def style_fig(fig, height=380):
    """Apply the shared chart style: white background, light grid, no clutter."""
    fig.update_layout(
        template="simple_white",
        height=height,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(size=13),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title=None),
        hoverlabel=dict(bgcolor="white"),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=True, gridcolor="#EEF0F4")
    return fig


def aum_trend(segment, year, label="AUM"):
    """Monthly AUM line (summed within each month only) with the selected year highlighted."""
    trend = segment.groupby("month", as_index=False)["ending_aum"].sum()
    trend = trend[trend["ending_aum"] > 0].copy()
    trend["aum_b"] = trend["ending_aum"] / 1e9
    in_year = trend[trend["month"].dt.year == year]

    fig = go.Figure()
    fig.add_scatter(x=trend["month"], y=trend["aum_b"], mode="lines",
                    line=dict(color=GREY, width=2), name="All years",
                    hovertemplate="%{x|%b %Y}: $%{y:.2f}B<extra></extra>")
    fig.add_scatter(x=in_year["month"], y=in_year["aum_b"], mode="lines+markers",
                    line=dict(color=ACCENT, width=3), name=str(year),
                    hovertemplate="%{x|%b %Y}: $%{y:.2f}B<extra></extra>")
    fig.update_yaxes(rangemode="tozero", tickprefix="$", ticksuffix="B", title=label)
    fig.update_xaxes(title=None)
    return style_fig(fig, height=340)
