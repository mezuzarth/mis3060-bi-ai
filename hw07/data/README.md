# data/growth_extract.csv

Built by `scripts/00_make_extract.py` with pandas from the Wildcat Capital source CSVs (`fact_portfolio_snapshot`, `fact_transactions`, `dim_client`, `dim_advisor`), not from Power BI.

**Grain:** one row per `year` × `client_tier` × `region` → 5 years (2020–2024) × 3 tiers (HNW, Retail, UHNW) × 5 regions = **75 rows**.

**Region** is `dim_advisor[region]`, joined on each fact row's `advisor_id`, the same relationship as the Power BI model.

| Column | Type | Definition |
|---|---|---|
| `year` | key | Calendar year |
| `client_tier` | key | `dim_client[client_tier]` |
| `region` | key | `dim_advisor[region]` |
| `ending_aum` | **balance** | Sum of `aum` on the December snapshot of the year. It is a point-in-time value: **do not add it across years.** |
| `ending_aum_ly` | **balance** | The same balance one year earlier. Blank for 2020 (no prior year in the data). Do not add it across years. |
| `net_flows` | **flow** | Deposits − Withdrawals from `fact_transactions`, summed over the calendar year. This matches `Net Flows = [Deposit] - [Withdraws]`. |
| `market_change` | **flow** | `ending_aum − ending_aum_ly − net_flows`. Blank for 2020. It includes investment performance **plus fees and other cash effects**, so it is not pure market return. |

Balances and flows can both be summed across tiers or regions **within one year**. Only flows can be summed across years.
