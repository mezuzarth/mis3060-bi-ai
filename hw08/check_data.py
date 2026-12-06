"""Quick check of the HW8 data layer. Run from hw08/:  python check_data.py"""

from wildcat.data import load_tables, build_monthly, client_snapshots

tables = load_tables()
print("Tables loaded:", ", ".join(tables))

monthly = build_monthly(tables)
print(f"\nbuild_monthly: {monthly.shape[0]:,} rows x {monthly.shape[1]} columns")
print("Columns:", ", ".join(monthly.columns))
print(f"Months: {monthly['month'].min():%Y-%m-%d} to {monthly['month'].max():%Y-%m-%d}")
dups = monthly.duplicated(subset=["month", "client_tier", "advisor_id"]).sum()
print(f"Duplicate month/tier/advisor rows: {dups}   Missing values: {monthly.isna().sum().sum()}")

dec_2024 = monthly[monthly["month"] == "2024-12-01"]
print(f"\nDec 2024 Ending AUM: ${dec_2024['ending_aum'].sum() / 1e9:.2f}B")
print(f"Dec 2024 weighted alpha (suspect excluded): "
      f"{dec_2024['alpha_num'].sum() / dec_2024['alpha_den'].sum():.2%}")

snaps = client_snapshots(tables)
print(f"\nclient_snapshots: {snaps.shape[0]:,} rows x {snaps.shape[1]} columns")
print(f"Missing benchmark names: {snaps['benchmark'].isna().sum()}")
print(snaps.head(3).to_string())
