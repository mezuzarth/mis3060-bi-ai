"""Wildcat Capital Insights: entry point.

Run from the hw08 folder:  streamlit run streamlit_app.py

This file sets up the page, loads the data once (cached), draws the shared
sidebar filters and hands over to the selected page via st.navigation.
"""

import streamlit as st

from wildcat.data import load_tables, build_monthly, client_snapshots

st.set_page_config(page_title="Wildcat Capital Insights", page_icon="📈", layout="wide")


# ---------------------------------------------------------------------------
# Data: read the CSVs once and keep the results in Streamlit's cache, so
# switching pages or filters never re-reads the raw fact tables.
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading Wildcat data…")
def get_tables():
    """Raw tables from the six CSVs (cached)."""
    return load_tables()


@st.cache_data
def get_monthly():
    """Month x client tier x advisor table, 4,500 rows (cached)."""
    return build_monthly(get_tables())


@st.cache_data
def get_client_snapshots():
    """Client-month table for the Client Explorer (cached)."""
    return client_snapshots(get_tables())


monthly = get_monthly()
st.session_state["monthly"] = monthly
st.session_state["clients"] = get_client_snapshots()

YEARS = sorted(monthly["year"].unique().tolist())
TIERS = ["Retail", "HNW", "UHNW"]
REGIONS = sorted(monthly["region"].unique().tolist())

# Defaults, set once per session. Because the widgets below use key=, their
# values live in st.session_state and stay the same on every page.
st.session_state.setdefault("year", max(YEARS))
st.session_state.setdefault("tiers", TIERS)
st.session_state.setdefault("regions", REGIONS)


def reset_filters():
    """Put the shared filters back to 2024, all tiers, all regions."""
    st.session_state["year"] = max(YEARS)
    st.session_state["tiers"] = TIERS
    st.session_state["regions"] = REGIONS


# ---------------------------------------------------------------------------
# Shared sidebar (drawn here, so it appears on every page)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### Wildcat Capital Insights")
    st.caption("Filters apply to every page.")
    st.selectbox("Year", YEARS, key="year")
    st.multiselect("Client tier", TIERS, key="tiers")
    st.multiselect("Region", REGIONS, key="regions")
    st.button("Reset filters", on_click=reset_filters, width="stretch")

# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
pages = st.navigation([
    st.Page("app_pages/growth_overview.py", title="Growth Overview", icon="📊", default=True),
    st.Page("app_pages/advisor_explorer.py", title="Advisor Explorer", icon="🧑‍💼"),
    st.Page("app_pages/client_explorer.py", title="Client Explorer", icon="👥"),
    st.Page("app_pages/about.py", title="About", icon="ℹ️"),
])
pages.run()
