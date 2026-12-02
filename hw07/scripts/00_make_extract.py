"""
HW7 - Build data/growth_extract.csv from the Wildcat Capital source CSVs (not from Power BI).

Grain: one row per year x client_tier x region  (5 years x 3 tiers x 5 regions = 75 rows)

Columns
  ending_aum     BALANCE  - sum of fact_portfolio_snapshot[aum] on the December snapshot of the year
  ending_aum_ly  BALANCE  - the same balance one year earlier (blank for the first year)
  net_flows      FLOW     - Deposits minus Withdrawals in fact_transactions, summed over the calendar year
                            (same definition as the Net Flows DAX measure: [Deposit] - [Withdraws])
  market_change  FLOW     - ending_aum - ending_aum_ly - net_flows (blank for the first year)

Region = dim_advisor[region], joined on the fact table's advisor_id, exactly like the Power BI model
(fact_portfolio_snapshot[advisor_id] -> dim_advisor and fact_transactions[advisor_id] -> dim_advisor).
Tier = dim_client[client_tier], joined on client_id.

Run from the hw07 folder:   python scripts/00_make_extract.py
"""
from pathlib import Path
import sys

import pandas as pd

# Same source files as Assignment 6 (hw06/scripts/01_reconcile_measures.py reads the CSVs in hw06/).
# Override with a folder argument:  python scripts/00_make_extract.py "C:\path\to\csvs"
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "hw06"
OUT = Path(__file__).resolve().parent.parent / "data" / "growth_extract.csv"


def find_csv(stem: str) -> Path:
    """'<stem>.csv' or a single '<stem> (n).csv' download copy - same rule as the HW6 script."""
    exact = SRC / f"{stem}.csv"
    if exact.exists():
        return exact
    hits = list(SRC.glob(f"{stem} (*).csv"))
    if len(hits) != 1:
        sys.exit(f"Expected one {stem}.csv in {SRC}, found {[h.name for h in hits]}")
    return hits[0]


# ---------- load ----------
snap = pd.read_csv(find_csv("fact_portfolio_snapshot"), parse_dates=["snapshot_date"])
txn = pd.read_csv(find_csv("fact_transactions"), parse_dates=["txn_date"])
client = pd.read_csv(find_csv("dim_client"), usecols=["client_id", "client_tier"])
advisor = pd.read_csv(find_csv("dim_advisor"), usecols=["advisor_id", "region"])
print(f"Source: {SRC}")

KEYS = ["year", "client_tier", "region"]


def add_dims(df: pd.DataFrame) -> pd.DataFrame:
    """Attach tier (via client_id) and region (via the fact row's advisor_id), like the PBI model."""
    out = df.merge(client, on="client_id", how="left", validate="many_to_one")
    out = out.merge(advisor, on="advisor_id", how="left", validate="many_to_one")
    missing = out[["client_tier", "region"]].isna().sum()
    if missing.any():
        raise ValueError(f"Rows with no tier/region match:\n{missing}")
    return out


# ---------- balances: December snapshot of each year ----------
dec = snap[snap["snapshot_date"].dt.month == 12].copy()
dec["year"] = dec["snapshot_date"].dt.year
# Review fix 3: exactly one December snapshot date per year, so balances are never summed across dates
assert dec.groupby("year")["snapshot_date"].nunique().eq(1).all(), "more than one December snapshot in a year"
bal = (
    add_dims(dec)
    .groupby(KEYS, as_index=False)["aum"].sum()
    .rename(columns={"aum": "ending_aum"})
)

# ---------- flows: Deposits - Withdrawals over the calendar year ----------
# Review fix 4: DAX text comparison is case-insensitive, so normalise case/whitespace before matching
txn["txn_type_norm"] = txn["txn_type"].str.strip().str.lower()
fl = txn[txn["txn_type_norm"].isin(["deposit", "withdrawal"])].copy()
fl["year"] = fl["txn_date"].dt.year
# Withdrawal amounts are stored as positive numbers, so subtract them (matches [Deposit] - [Withdraws])
fl["signed_amount"] = fl["amount"].where(fl["txn_type_norm"] == "deposit", -fl["amount"])
flows = (
    add_dims(fl)
    .groupby(KEYS, as_index=False)["signed_amount"].sum()
    .rename(columns={"signed_amount": "net_flows"})
)

# ---------- full grid so every year x tier x region appears ----------
years = sorted(bal["year"].unique())
# Review fix 2: every year with flows must have a December snapshot, or that year would be dropped silently
assert set(years) == set(flows["year"].unique()), (
    f"December-snapshot years {years} != transaction years {sorted(flows['year'].unique())}"
)
grid = pd.MultiIndex.from_product(
    [years, sorted(client["client_tier"].unique()), sorted(advisor["region"].unique())],
    names=KEYS,
).to_frame(index=False)

ext = grid.merge(bal, on=KEYS, how="left").merge(flows, on=KEYS, how="left")
# Review fix 1: only a missing FLOW means zero; a missing BALANCE stays blank (DAX [Ending AUM] returns BLANK)
ext["net_flows"] = ext["net_flows"].fillna(0.0)

# prior-year balance: shift each segment's balance forward one year
ly = ext[KEYS + ["ending_aum"]].copy()
ly["year"] = ly["year"] + 1
ly = ly.rename(columns={"ending_aum": "ending_aum_ly"})
ext = ext.merge(ly, on=KEYS, how="left")  # first year has no match -> NaN (blank in CSV)

# Review fix 7: round the inputs first so the identity holds exactly in the saved CSV
ext[["ending_aum", "ending_aum_ly", "net_flows"]] = ext[["ending_aum", "ending_aum_ly", "net_flows"]].round(2)
ext["market_change"] = (ext["ending_aum"] - ext["ending_aum_ly"] - ext["net_flows"]).round(2)

# ---------- checks ----------
assert len(ext) == len(years) * client["client_tier"].nunique() * advisor["region"].nunique()
assert not ext.duplicated(KEYS).any(), "duplicate grain rows"
first = ext["year"] == years[0]
assert ext.loc[first, ["ending_aum_ly", "market_change"]].isna().all().all()
assert ext.loc[~first, "ending_aum_ly"].notna().all(), "a segment is missing a prior-year balance"
assert ext["ending_aum"].notna().all(), "a segment has no December balance"

ext = ext[KEYS + ["ending_aum", "ending_aum_ly", "net_flows", "market_change"]]
OUT.parent.mkdir(parents=True, exist_ok=True)
ext.to_csv(OUT, index=False)
print(f"Wrote {len(ext)} rows to {OUT}")
print(ext[ext["year"] == years[-1]].groupby("client_tier")[["net_flows", "market_change"]].sum())
