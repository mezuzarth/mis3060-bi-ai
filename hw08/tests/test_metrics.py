"""Tests for wildcat/metrics.py against the verified Assignment 6 / ICE 13 values.

Run from the hw08 folder:  pytest -q

Expected values are the numbers shown on screen (e.g. $12.73B), so each
assert allows half a unit of the last shown digit (abs=...).
"""

import math

import pytest

from wildcat.data import load_tables, build_monthly
from wildcat import metrics as m


@pytest.fixture(scope="module")
def monthly():
    """The monthly table, built once for all tests."""
    return build_monthly(load_tables())


@pytest.fixture(scope="module")
def y2024(monthly):
    """2024, all tiers and all regions."""
    return monthly[monthly["year"] == 2024]


# 1. Firm-level 2024 KPIs (ICE 13 Checkpoint 2b = Assignment 6 verified values)
def test_firm_kpis_2024(y2024):
    assert m.ending_aum(y2024) == pytest.approx(12.73e9, abs=0.005e9)
    assert m.total_fees(y2024) == pytest.approx(48.7e6, abs=0.05e6)
    assert m.net_flows(y2024) == pytest.approx(77.5e6, abs=0.05e6)
    assert m.effective_fee_rate_bps(y2024) == pytest.approx(45.5, abs=0.05)


# 2. 2024 growth split: where did growth come from?
def test_growth_split_2024(monthly):
    g = m.growth_split(monthly, 2024)
    assert g["ending_aum_ly"] == pytest.approx(10.64e9, abs=0.005e9)
    assert g["aum_yoy_pct"] == pytest.approx(0.196, abs=0.0005)
    assert g["market_change"] == pytest.approx(2.01e9, abs=0.005e9)
    assert g["organic_growth"] == pytest.approx(0.0073, abs=0.00005)
    # The split must add up: flows + market = change in AUM
    assert g["net_flows"] + g["market_change"] == pytest.approx(
        g["ending_aum"] - g["ending_aum_ly"]
    )


# 3. One segment: HNW clients, 2024 (ICE 13 Checkpoint 5)
def test_segment_hnw_2024(y2024):
    hnw = y2024[y2024["client_tier"] == "HNW"]
    assert m.ending_aum(hnw) == pytest.approx(2.55e9, abs=0.005e9)
    assert m.total_fees(hnw) == pytest.approx(13.9e6, abs=0.05e6)
    assert m.net_flows(hnw) == pytest.approx(25.2e6, abs=0.05e6)
    assert m.effective_fee_rate_bps(hnw) == pytest.approx(65.0, abs=0.05)


# 4. Another segment: Northeast region, 2024 (ICE 13 Checkpoint 5)
def test_segment_northeast_2024(y2024):
    ne = y2024[y2024["region"] == "Northeast"]
    assert m.ending_aum(ne) == pytest.approx(4.53e9, abs=0.005e9)
    assert m.effective_fee_rate_bps(ne) == pytest.approx(46.2, abs=0.05)


# 5. TRAP: Ending AUM is a balance, NOT the sum of 12 monthly balances
def test_trap_ending_aum_is_not_sum_of_months(y2024):
    summed_wrongly = y2024["ending_aum"].sum()          # about $135.5B
    assert summed_wrongly == pytest.approx(135.5e9, abs=0.05e9)
    assert m.ending_aum(y2024) != pytest.approx(summed_wrongly)
    assert m.ending_aum(y2024) < summed_wrongly / 10


# 6. First year (2020) has no prior year: NaN, not zero
def test_first_year_has_no_prior_year(monthly):
    g = m.growth_split(monthly, 2020)
    assert g["ending_aum"] == pytest.approx(8.13e9, abs=0.005e9)
    assert math.isnan(g["ending_aum_ly"])
    assert math.isnan(g["aum_yoy_pct"])
    assert math.isnan(g["market_change"])
    assert math.isnan(g["organic_growth"])


# 7. Market Change can be negative (2022) and money() shows the sign first
def test_negative_market_change_2022_and_money_format(monthly):
    g = m.growth_split(monthly, 2022)
    assert g["market_change"] < 0
    assert m.money(g["market_change"]).startswith("-$")
    assert m.money(-1.2e6) == "-$1.2M"
    assert m.money(float("nan")) == "n/a"
    assert m.money(12.73e9) == "$12.73B"


# 8. Weighted alpha excludes suspect returns and is AUM-weighted at the last month
def test_weighted_alpha_2024(y2024):
    alpha = m.weighted_alpha(y2024)
    assert alpha == pytest.approx(0.0145, abs=0.00005)
    assert m.alpha_signal(alpha) == "In line"          # +/-2% thresholds, as in Power BI
    assert m.alpha_signal(0.025) == "Outperforming"
    assert m.alpha_signal(-0.025) == "Lagging"
    assert m.alpha_signal(float("nan")) == "n/a"


# 9. Ending clients is a balance too
def test_ending_clients_2024(y2024):
    assert m.ending_clients(y2024) == 2325
    assert m.ending_clients(y2024) < y2024["clients"].sum()


# 10. Empty selection: no crash, sensible values
def test_empty_selection(monthly):
    empty = monthly[monthly["year"] == 1999]
    assert m.ending_aum(empty) == 0
    assert math.isnan(m.effective_fee_rate_bps(empty))
    assert math.isnan(m.weighted_alpha(empty))


# 11. Power BI Page 2 (Segment Detail, UHNW 2024) reconciles to the metrics module
def test_uhnw_segment_matches_power_bi_page2(y2024):
    uhnw = y2024[y2024["client_tier"] == "UHNW"]
    assert m.ending_aum(uhnw) == pytest.approx(9.65e9, abs=0.005e9)
    assert m.ending_clients(uhnw) == 244
    assert m.avg_aum_per_client(uhnw) == pytest.approx(39.54e6, abs=0.005e6)
    assert m.fee_yield_bps(uhnw) == pytest.approx(36.1, abs=0.05)
    assert m.weighted_alpha(uhnw) == pytest.approx(0.0141, abs=0.00005)
    assert m.alpha_signal(m.weighted_alpha(uhnw)) == "In line"
