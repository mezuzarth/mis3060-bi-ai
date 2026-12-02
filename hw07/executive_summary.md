# Executive Summary — Where Did 2024 AUM Growth Come From?

**2024 growth came from markets, not new money.**

Wildcat Capital's AUM grew 19.6% in 2024, from $10.64bn to $12.73bn, a $2.08bn increase. Market Change supplied $2.01bn of it (96%); net new money added only $77.5M, an organic growth rate of 0.7%.

UHNW clients drove 76% of the growth ($1.58bn), almost entirely from Market Change, with net flows of just $8.1M. HNW added $418M (20%). Retail is the exception: its new money ($44.2M) exceeded its Market Change and was 57% of firm net flows.

By region, the Northeast led with 35% of growth ($735M) and the most new money ($32.2M), followed by the Mid-Atlantic (30%) and Southeast (24%); the West and Midwest together added 11%.

UHNW now holds $9.65bn across 244 clients (about $39.5M each), earns a 36.1 bps fee yield, and its AUM-weighted alpha of 1.41% is in line with benchmark.

**Limitation:** Market Change is a residual (AUM change minus net flows) that mixes investment performance with fees and other cash effects, so it is not a pure market return. With organic growth under 1%, the book depends on markets: in 2022, AUM fell 7.0% despite $75.6M of net inflows.

## Audit table
All values are 2024 unless noted. "Rec row" = the `measure | slice` row in `reports/kpi_reconciliation.csv` (all 28 rows match Power BI within tolerance). Derived shares are calculated from those rows.

| # | Number / claim in the summary | Measure | Reconciliation row (verified value) | Status |
|---|---|---|---|---|
| 1 | AUM grew 19.6% | AUM YoY % | AUM YoY % \| Year=2024 (0.19583) | Correct |
| 2 | from $10.64bn | Ending AUM LY | Ending AUM LY \| Year=2024 ($10,644,971,737.00) | Correct |
| 3 | to $12.73bn | Ending AUM | Ending AUM \| Year=2024 ($12,729,572,078.86) | Correct |
| 4 | a $2.08bn increase | Ending AUM − Ending AUM LY | Rows 2 and 3 ($2,084,600,341.86) | Correct |
| 5 | Market Change $2.01bn | Market Change | Market Change \| Year=2024 ($2,007,087,286.60) | Correct |
| 6 | 96% of the increase from markets | Market Change ÷ AUM change | Rows 4 and 5 (96.3%) | Correct (derived) |
| 7 | Net new money $77.5M | Net Flows | Net Flows \| Year=2024 ($77,513,055.26) | Correct |
| 8 | Organic growth rate 0.7% | Organic Growth Rate | Organic Growth Rate \| Year=2024 (0.00728) | Correct |
| 9 | UHNW drove 76% of growth ($1.58bn) | Net Flows + Market Change, UHNW | Net Flows and Market Change \| Tier=UHNW\|2024 ($8,101,601.39 + $1,572,474,887.34 = $1,580,576,488.73; 75.8% of row 4) | Correct (derived) |
| 10 | UHNW net flows $8.1M; growth almost entirely from Market Change | Net Flows, Market Change | Net Flows \| Tier=UHNW\|2024 ($8,101,601.39); Market Change is 99.5% of UHNW's change | Correct |
| 11 | HNW added $418M (20%) | Net Flows + Market Change, HNW | Tier=HNW\|2024 rows ($25,227,406.26 + $393,139,597.65 = $418,367,003.91; 20.1%) | Correct (derived) |
| 12 | Retail's new money ($44.2M) exceeded its Market Change | Net Flows, Market Change | Tier=Retail\|2024 rows ($44,184,047.61 > $41,472,801.61) | Correct |
| 13 | Retail brought in 57% of firm net flows | Net Flows | Net Flows \| Tier=Retail\|2024 ÷ Net Flows \| Year=2024 (57.0%) | Correct (derived) |
| 14 | Northeast led with 35% of growth ($735M) | Net Flows + Market Change, Northeast | Region=Northeast\|2024 rows ($32,200,393.44 + $703,081,496.10 = $735,281,889.54; 35.3%) | Correct (derived) |
| 15 | Northeast brought the most new money ($32.2M) | Net Flows | Net Flows \| Region=Northeast\|2024 ($32,200,393.44, highest of 5 regions) | Correct |
| 16 | Mid-Atlantic 30%, Southeast 24% | Net Flows + Market Change | Region=Mid-Atlantic\|2024 ($620,983,194.54; 29.8%); Region=Southeast\|2024 ($496,043,396.47; 23.8%) | Correct (derived) |
| 17 | West and Midwest together 11% | Net Flows + Market Change | Region=West\|2024 ($171,831,010.00) + Region=Midwest\|2024 ($60,460,851.31) = 11.1% | Correct (derived) |
| 18 | UHNW holds $9.65bn | Ending AUM | Ending AUM \| Tier=UHNW\|2024 ($9,647,598,426.64) | Correct |
| 19 | 244 clients | Ending Clients | Ending Clients \| Tier=UHNW\|2024 (244) | Correct |
| 20 | about $39.5M each | Avg AUM per Client | Avg AUM per Client \| Tier=UHNW\|2024 ($39,539,337.81) | Correct |
| 21 | 36.1 bps fee yield | Fee Yield (bps) | Fee Yield (bps) \| Tier=UHNW\|2024 (36.14) | Correct |
| 22 | AUM-weighted alpha 1.41%, in line | AUM-Weighted Alpha, Alpha Signal | AUM-Weighted Alpha \| Tier=UHNW\|2024 (0.01410); Alpha Signal \| Tier=UHNW\|2024 ("In line") | Correct |
| 23 | Market Change is a residual (AUM change − net flows) that includes fees and other cash effects | Market Change (definition) | Measure DAX: `(Ending AUM − Ending AUM LY) − Net Flows`; caveat on Page 1 | Correct |
| 24 | Claude's draft: "a weak market year would leave AUM close to flat" | Ending AUM, Market Change, Net Flows (2022) | Power BI DAX query by year (README, `00_make_extract.py` review #6): 2022 Market Change −$777,716,973.41, Net Flows $75,574,310.83, AUM $10.01bn → $9.31bn (−7.0%) | **Corrected** — a weak market year *shrinks* AUM; the summary now cites the 2022 decline (AUM fell 7.0% despite net inflows) |

**Word count:** 190 words (summary text from the bold headline line through the limitation, excluding the title and this table).
