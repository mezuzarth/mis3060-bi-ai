"""
HW7 Part D - Reconcile the 2024 dashboard KPIs to an independent pandas calculation.
Extends hw06/scripts/01_reconcile_measures.py (same tolerances, same CSV formats).

Run from the hw07 folder:
    python scripts/01_reconcile_kpis.py              # reconcile (needs reports/powerbi_values.csv)
    python scripts/01_reconcile_kpis.py --query      # (re)write powerbi/powerbi_export_query.dax

Inputs
  - Wildcat Capital Clean CSVs (WILDCAT_DATA_DIR or ../hw06, the same files Assignment 6 reads;
    file names may carry a download suffix such as "fact_fees (3).csv")
  - reports/powerbi_values.csv   columns: measure, slice, value   (pasted from DAX query view)
  - data/growth_extract.csv      (for the extract check)

Outputs
  - reports/pandas_values.csv        every pandas value (always written)
  - reports/kpi_reconciliation.csv   measure, slice, powerbi_value, pandas_value, abs_diff, match
  - reports/extract_check.csv        2024 extract rows summed to tier / region vs. kpi_reconciliation

Rows reconciled (all for 2024)
  - Year=2024              every Page 1 card at firm level (+ Ending AUM LY)
  - Tier=<tier>|2024       Net Flows and Market Change for each client tier
  - Region=<region>|2024   Net Flows and Market Change for each advisor region
  - Tier=UHNW|2024         the Page 2 cards for one tier (UHNW)

The pandas side NEVER reads anything from Power BI: every value is recomputed from the CSVs,
mirroring the filter context each DAX measure sees.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HW_DIR = Path(__file__).resolve().parents[1]
REPORTS = HW_DIR / "reports"
YEAR = 2024
PAGE2_TIER = "UHNW"

# ----------------------------------------------------------------------------- tolerances (same as HW6)
CURRENCY = {"Ending AUM", "Ending AUM LY", "Net Flows", "Market Change", "Avg AUM per Client", "Total Fees"}
COUNT = {"Ending Clients"}
TEXT = {"Alpha Signal"}
TOL_CURRENCY = 0.01
TOL_RATIO = 0.0001   # %, ratios and bps

# ----------------------------------------------------------------------------- which measure on which slice
FIRM_MEASURES = ["Ending AUM", "Ending AUM LY", "AUM YoY %", "Net Flows", "Market Change", "Organic Growth Rate"]
SPLIT_MEASURES = ["Net Flows", "Market Change"]
PAGE2_MEASURES = ["Ending AUM", "Ending Clients", "Avg AUM per Client", "Fee Yield (bps)",
                  "AUM-Weighted Alpha", "Alpha Signal"]


# ----------------------------------------------------------------------------- load data
def find_csv(stem: str) -> Path:
    """Find '<stem>.csv' or '<stem> (n).csv' in the usual places."""
    folders = [Path(os.environ["WILDCAT_DATA_DIR"])] if "WILDCAT_DATA_DIR" in os.environ else []
    folders += [HW_DIR.parent / "hw06", HW_DIR / "data"]   # hw06 = the CSVs Assignment 6 and the model use
    for folder in folders:
        if not folder.exists():
            continue
        exact = folder / f"{stem}.csv"
        if exact.exists():
            print(f"  using {exact}")
            return exact
        hits = list(folder.glob(f"{stem} (*).csv"))
        if len(hits) > 1:
            sys.exit(f"Several candidates for {stem}.csv in {folder}: {[h.name for h in hits]} - keep one")
        if hits:
            print(f"  using {hits[0]}")
            return hits[0]
    sys.exit(f"Could not find {stem}.csv - set WILDCAT_DATA_DIR to the Wildcat Capital Clean folder")


def load():
    snap = pd.read_csv(find_csv("fact_portfolio_snapshot"), parse_dates=["snapshot_date"])
    fees = pd.read_csv(find_csv("fact_fees"), parse_dates=["fee_date"])
    txns = pd.read_csv(find_csv("fact_transactions"), parse_dates=["txn_date"])
    clients = pd.read_csv(find_csv("dim_client"), usecols=["client_id", "client_tier"])
    advisors = pd.read_csv(find_csv("dim_advisor"), usecols=["advisor_id", "region"])
    dates = pd.read_csv(find_csv("dim_date"), parse_dates=["date"])

    d0, d1 = dates["date"].min(), dates["date"].max()
    for df, col in ((snap, "snapshot_date"), (fees, "fee_date"), (txns, "txn_date")):
        assert df[col].between(d0, d1).all(), f"{col} has dates outside dim_date"

    # Attach the attributes the slices filter on, through the same relationships as the model:
    # tier via client_id -> dim_client, region via the fact row's advisor_id -> dim_advisor
    tier = clients.set_index("client_id")["client_tier"]
    region = advisors.set_index("advisor_id")["region"]
    for df in (snap, fees, txns):
        df["client_tier"] = df["client_id"].map(tier)
        df["region"] = df["advisor_id"].map(region)
        assert df[["client_tier", "region"]].notna().all().all(), "fact rows with no tier/region match"
    return snap, fees, txns, dates


# ----------------------------------------------------------------------------- filter context
class Context:
    """A filter context: a date window from dim_date plus optional tier / region filters."""

    def __init__(self, start, end, tier=None, region=None):
        self.start, self.end = pd.Timestamp(start), pd.Timestamp(end)
        self.tier, self.region = tier, region

    def shifted(self, years=0):
        off = pd.DateOffset(years=years)           # SAMEPERIODLASTYEAR shifts dates; other filters stay
        return Context(self.start + off, self.end + off, self.tier, self.region)

    def apply(self, df, date_col):
        out = df[(df[date_col] >= self.start) & (df[date_col] <= self.end)]
        if self.tier is not None:
            out = out[out["client_tier"] == self.tier]
        if self.region is not None:
            out = out[out["region"] == self.region]
        return out


def last_snapshot(snap, ctx):
    """Rows at the LASTNONBLANK snapshot date inside the context (empty if none)."""
    rows = ctx.apply(snap, "snapshot_date")
    return rows if rows.empty else rows[rows["snapshot_date"] == rows["snapshot_date"].max()]


def div(a, b):
    """DIVIDE(): blank (NaN) when either side is blank or the denominator is zero."""
    if b is None or pd.isna(b) or b == 0 or a is None or pd.isna(a):
        return np.nan
    return a / b


# ----------------------------------------------------------------------------- measures
def measures(snap, fees, txns, ctx):
    s = ctx.apply(snap, "snapshot_date")
    f = ctx.apply(fees, "fee_date")
    t = ctx.apply(txns, "txn_date")

    last = last_snapshot(snap, ctx)
    ending_aum = last["aum"].sum() if not last.empty else np.nan
    ending_clients = last["client_id"].nunique() if not last.empty else np.nan
    ly = last_snapshot(snap, ctx.shifted(years=-1))
    ending_aum_ly = ly["aum"].sum() if not ly.empty else np.nan

    total_fees = f["amount"].sum() if not f.empty else np.nan
    # Review fix (risk 3): DAX text comparison ignores case, so compare lower-cased types
    ttype = t["txn_type"].str.lower()
    dep = t.loc[ttype == "deposit", "amount"]
    wd = t.loc[ttype == "withdrawal", "amount"]
    net_flows = np.nan if (dep.empty and wd.empty) else dep.sum() - wd.sum()
    sum_aum = s["aum"].sum() if not s.empty else np.nan

    # Market Change = (Ending AUM - Ending AUM LY) - Net Flows, BLANK when there is no prior year
    # (matches the IF(ISBLANK([Ending AUM LY]), BLANK(), ...) guard in the DAX measure)
    # Review fix (bug 1): inside the subtraction DAX treats a BLANK Net Flows / Ending AUM as 0;
    # only a blank Ending AUM LY blanks the whole result (the ISBLANK guard)
    nz = lambda v: 0.0 if pd.isna(v) else v
    market_change = np.nan if pd.isna(ending_aum_ly) else (nz(ending_aum) - ending_aum_ly) - nz(net_flows)

    clean = last[last["is_return_suspect"] == 0]
    alpha = div((clean["aum"] * clean["active_alpha_ytd"]).sum(), clean["aum"].sum())
    if pd.isna(alpha):
        signal = ""
    elif alpha >= 0.02:
        signal = "Outperforming"
    elif alpha <= -0.02:
        signal = "Lagging"
    else:
        signal = "In line"

    return {
        "Ending AUM": ending_aum,
        "Ending AUM LY": ending_aum_ly,
        "AUM YoY %": div(ending_aum - ending_aum_ly, ending_aum_ly),
        "Net Flows": net_flows,
        "Market Change": market_change,
        "Organic Growth Rate": div(net_flows, ending_aum_ly),
        "Ending Clients": ending_clients,
        "Avg AUM per Client": div(ending_aum, ending_clients),
        "Fee Yield (bps)": div(total_fees * 12 * 10000, sum_aum),
        "AUM-Weighted Alpha": alpha,
        "Alpha Signal": signal,
    }


def slices(snap, advisors_regions):
    """(slice label, Context, measure list) for every row reconciled."""
    y0, y1 = f"{YEAR}-01-01", f"{YEAR}-12-31"
    out = [(f"Year={YEAR}", Context(y0, y1), FIRM_MEASURES)]
    for tier in sorted(snap["client_tier"].unique()):
        names = list(SPLIT_MEASURES)
        if tier == PAGE2_TIER:
            names += [m for m in PAGE2_MEASURES if m not in names]
        out.append((f"Tier={tier}|{YEAR}", Context(y0, y1, tier=tier), names))
    for region in advisors_regions:
        out.append((f"Region={region}|{YEAR}", Context(y0, y1, region=region), SPLIT_MEASURES))
    return out


def pandas_values(snap, fees, txns):
    rows = []
    for label, ctx, names in slices(snap, sorted(snap["region"].unique())):
        m = measures(snap, fees, txns, ctx)
        rows.extend({"measure": n, "slice": label, "pandas_value": m[n]} for n in names)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- DAX export query
def write_query(snap):
    def val(m):
        if m in TEXT:
            return f"[{m}]"
        return f'VAR v = [{m}] RETURN IF ( ISBLANK ( v ), BLANK (), FORMAT ( v, "0.0000000000" ) )'

    parts = []
    for m in FIRM_MEASURES:
        parts.append(f'    CALCULATETABLE ( ROW ( "measure", "{m}", "slice", "Year={YEAR}", "value", {val(m)} ), '
                     f'dim_date[year] = {YEAR} )')
    for m in SPLIT_MEASURES:
        parts.append(f'    CALCULATETABLE ( SELECTCOLUMNS ( VALUES ( dim_client[client_tier] ), "measure", "{m}", '
                     f'"slice", "Tier=" & dim_client[client_tier] & "|{YEAR}", "value", {val(m)} ), dim_date[year] = {YEAR} )')
        parts.append(f'    CALCULATETABLE ( SELECTCOLUMNS ( VALUES ( dim_advisor[region] ), "measure", "{m}", '
                     f'"slice", "Region=" & dim_advisor[region] & "|{YEAR}", "value", {val(m)} ), dim_date[year] = {YEAR} )')
    for m in PAGE2_MEASURES:
        if m in SPLIT_MEASURES:
            continue
        parts.append(f'    CALCULATETABLE ( ROW ( "measure", "{m}", "slice", "Tier={PAGE2_TIER}|{YEAR}", "value", {val(m)} ), '
                     f'dim_date[year] = {YEAR}, dim_client[client_tier] = "{PAGE2_TIER}" )')
    query = ("// HW7 - export every reconciliation value in one go (DAX query view -> paste -> Run)\n"
             "// Then: Copy the result grid (with headers) and paste it into reports/powerbi_values.csv\n"
             "EVALUATE\nUNION (\n" + ",\n".join(parts) + "\n)\nORDER BY [slice], [measure]\n")
    target = HW_DIR / "powerbi" / "powerbi_export_query.dax"
    target.parent.mkdir(exist_ok=True)
    target.write_text(query, encoding="utf-8")
    print(f"{len(parts)} blocks -> {target}")


# ----------------------------------------------------------------------------- compare (same as HW6)
class Unparseable(Exception):
    """A Power BI value that isn't a plain number (e.g. '$12.73B' or a decimal comma)."""


def to_number(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return np.nan
    text = str(x).strip().replace("−", "-").replace("$", "")
    if text == "" or text.lower() in {"nan", "(blank)", "blank"}:
        return np.nan
    if text.startswith("(") and text.endswith(")"):
        text = "-" + text[1:-1]
    if "," in text and "." not in text:
        raise Unparseable(x)
    text = text.replace(",", "")
    pct = text.endswith("%")
    try:
        val = float(text.rstrip("%"))
    except ValueError:
        raise Unparseable(x) from None
    return val / 100 if pct else val


def compare(row):
    m, pbi, pd_val = row["measure"], row["powerbi_value"], row["pandas_value"]
    if m in TEXT:
        a = "" if pd.isna(pbi) else str(pbi).strip()
        b = "" if pd.isna(pd_val) else str(pd_val).strip()
        return pd.Series({"abs_diff": np.nan, "match": a == b})
    try:
        a, b = to_number(pbi), to_number(pd_val)
    except Unparseable as bad:
        print(f"  could not read value {bad} for {m} / {row['slice']} - marked as mismatch")
        return pd.Series({"abs_diff": np.nan, "match": False})
    if np.isnan(a) and np.isnan(b):
        return pd.Series({"abs_diff": 0.0, "match": True})
    if np.isnan(a) or np.isnan(b):
        return pd.Series({"abs_diff": np.nan, "match": False})
    tol = TOL_CURRENCY if (m in CURRENCY or m in COUNT) else TOL_RATIO
    diff = abs(a - b)
    return pd.Series({"abs_diff": diff, "match": diff <= tol})


# ----------------------------------------------------------------------------- extract check (Part D3)
def extract_check(rec, pv):
    path = HW_DIR / "data" / "growth_extract.csv"
    if not path.exists():
        print("data/growth_extract.csv not found - run scripts/00_make_extract.py first")
        return
    ext = pd.read_csv(path)
    ext = ext[ext["year"] == YEAR]
    rows = []
    for dim, prefix in (("client_tier", "Tier"), ("region", "Region")):
        sums = ext.groupby(dim)[["net_flows", "market_change"]].sum()
        for key, r in sums.iterrows():
            for col, measure in (("net_flows", "Net Flows"), ("market_change", "Market Change")):
                label = f"{prefix}={key}|{YEAR}"
                hit = rec[(rec["measure"] == measure) & (rec["slice"] == label)]
                pnd = pv[(pv["measure"] == measure) & (pv["slice"] == label)]["pandas_value"]
                pnd = float(pnd.iloc[0]) if not pnd.empty else np.nan
                # Review fix (bug 2): an unreadable Power BI value is flagged, not a crash
                note = ""
                try:
                    pbi = to_number(hit["powerbi_value"].iloc[0]) if not hit.empty else np.nan
                except Unparseable:
                    pbi, note = np.nan, "unreadable Power BI value"
                if np.isnan(pbi) and not note:
                    note = "missing Power BI value"
                diff = abs(r[col] - pbi) if not np.isnan(pbi) else np.nan
                ok_pbi = bool(diff <= TOL_CURRENCY) if not np.isnan(diff) else False
                ok_pd = bool(abs(r[col] - pnd) <= TOL_CURRENCY) if not np.isnan(pnd) else False
                rows.append({"slice": label, "measure": measure, "extract_value": round(r[col], 2),
                             "powerbi_value": pbi, "pandas_value": pnd, "abs_diff": diff,
                             "match": ok_pbi and ok_pd, "note": note})
    out = pd.DataFrame(rows)
    out.to_csv(REPORTS / "extract_check.csv", index=False)
    print(f"extract check: {int(out['match'].sum())}/{len(out)} rows match -> reports/extract_check.csv")


def main():
    REPORTS.mkdir(exist_ok=True)
    snap, fees, txns, _dates = load()
    if "--query" in sys.argv:
        write_query(snap)
        return
    pv = pandas_values(snap, fees, txns)
    pv.to_csv(REPORTS / "pandas_values.csv", index=False)
    print(f"pandas: {len(pv)} values -> reports/pandas_values.csv")

    pbi_path = REPORTS / "powerbi_values.csv"
    if not pbi_path.exists():
        print("reports/powerbi_values.csv not found yet - run with --query, export from DAX query view, then rerun.")
        return

    pbi = pd.read_csv(pbi_path, sep=None, engine="python", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    pbi.columns = [c.strip().strip("[]").lower() for c in pbi.columns]
    pbi = pbi.rename(columns={"value": "powerbi_value"})
    pbi["measure"] = pbi["measure"].str.strip()
    pbi["slice"] = pbi["slice"].str.strip()
    dupes = pbi[pbi.duplicated(["measure", "slice"], keep=False)]
    if not dupes.empty:
        sys.exit("powerbi_values.csv has duplicate measure/slice rows - remove them:\n" + dupes.to_string(index=False))

    rec = pv.merge(pbi[["measure", "slice", "powerbi_value"]], on=["measure", "slice"], how="outer", indicator=True)
    missing = rec[rec["_merge"] != "both"]
    rec = rec.drop(columns="_merge")
    rec[["abs_diff", "match"]] = rec.apply(compare, axis=1)
    rec.loc[missing.index, "match"] = False
    rec = rec[["measure", "slice", "powerbi_value", "pandas_value", "abs_diff", "match"]]
    rec.to_csv(REPORTS / "kpi_reconciliation.csv", index=False)

    print(f"reconciliation: {int(rec['match'].sum())}/{len(rec)} rows match -> reports/kpi_reconciliation.csv")
    if not missing.empty:
        print("\nRows present on only one side (check measure/slice spelling):")
        print(missing[["measure", "slice", "_merge"]].to_string(index=False))
    bad = rec[~rec["match"]]
    if not bad.empty:
        print("\nMismatches:")
        print(bad.to_string(index=False))

    extract_check(rec, pv)


if __name__ == "__main__":
    main()
