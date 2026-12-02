# HW7 Design Plan — Where Did 2024 Growth Come From?

## 1. Audience and question
- **Audience:** Wildcat Capital's managing director, a senior, time-pressed reader who knows AUM but not the data model.
- **Question:** Where did 2024 AUM growth come from (markets or new money), and which client segments and regions drove it?
- **10-second takeaway:** 2024 AUM grew 19.6% to $12.73B, and almost all of the $2.08B increase came from market change ($2.01B) rather than net new money ($77.5M). UHNW clients in the Northeast and Mid-Atlantic account for most of it, while Retail is the only tier where new money drove about half of its growth.

## 2. Wireframes
Images: `design/wireframe_page1.png`, `design/wireframe_page2.png` (every visual is numbered and labeled with its fields and question, as below)

**Page 1 — Growth Drivers**
| # | Visual | Fields / measures | Question it answers |
|---|---|---|---|
| 1 | KPI card | Ending AUM, comparison = AUM YoY % | How big is the book, and how much did it grow? |
| 2 | KPI card | Net Flows | How much new money came in? |
| 3 | KPI card | Market Change | How much came from markets and other effects? |
| 4 | KPI card | Organic Growth Rate | How fast is the book growing from new money alone? |
| 5 | Waterfall | Category = `Growth Component[Component]`, Y = `Growth Split` (total bar = 2024 AUM change) | How did the 2024 change split into net flows vs. market change? |
| 6 | Stacked bar (horizontal) | Axis = `dim_client[client_tier]`, values = Net Flows, Market Change | Which tiers drove growth, and from which source? |
| 7 | Stacked bar (horizontal) | Axis = `dim_advisor[region]`, values = Net Flows, Market Change | Which regions drove growth, and from which source? |
| 8 | Text box | Market Change caveat | What does "Market Change" include? |
| 9 | Slicers | `dim_date[year]` (2024), `dim_client[risk_profile]` | Which year and which risk profile am I looking at? |

**Page 2 — Segment Detail (drill-through)**
| # | Visual | Fields / measures | Question it answers |
|---|---|---|---|
| 1 | Dynamic subtitle | `Subtitle Segment` (SELECTEDVALUE tier + year) | Which segment and year is this? |
| 2 | 5 KPI cards | Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha + Alpha Signal | How big, how many clients, how profitable and how well is the segment performing? |
| 3 | Line chart | Axis = `dim_date[date]` (month), Y = Ending AUM | How did the segment's AUM move during the year? |
| 4 | Table | `dim_client` name, Ending AUM (Top N 10, data bars) | Which clients hold the segment's assets? |
| 5 | Back button | — | Return to Page 1 |

## 3. Visual choices (Week 11 framework)
| Visual | Data types | # of measures | Analysis type | Why this visual |
|---|---|---|---|---|
| KPI cards | Numeric | 1 each (+1 comparison on Ending AUM) | Single value / status | Headline numbers the reader must see first |
| Waterfall | 1 categorical (component: Net Flows, Market Change) | 1 (`Growth Split`) | Composition of a change | Shows how parts add up to the total change, including negatives |
| Stacked bars (tier, region) | 1 categorical, ≤5 categories | 2 (Net Flows, Market Change) | Comparison + composition | Compares segments in dollars while showing the source mix; horizontal bars keep labels readable; sorted by total, starting at zero |
| Line chart (Page 2) | Date (continuous) | 1 | Trend over time | Time on the x-axis is a continuous trend |
| Top 10 table | Categorical (client) + numeric | 1 | Ranking / detail | Exact names and values; a table beats a chart for lookup |

**Measure note:** the assignment's `Market Change` formula returned $8.08B for 2020, because a blank `Ending AUM LY` is treated as 0. I wrapped it in `IF(ISBLANK([Ending AUM LY]), BLANK(), …)` so 2020 is blank, matching the extract.

Design rules applied: one accent color (blue = Market Change, gray-orange = Net Flows), colorblind-safe palette, bars start at zero, sorted descending, insight titles instead of label titles, no 3D or pie charts.

## 4. Interaction plan
- **Slicers:** `dim_date[year]` (saved at 2024) and `dim_client[risk_profile]`. Both filter every visual.
- **Edited interactions:** the tier and region bar charts **filter** each other (instead of the default highlight, which is hard to read on stacked bars). They do **not** filter the KPI cards, so the cards always show the firm total for the slicer selection; the cards are labeled "Firm total" so this is visible, and it is listed in the filter audit.
- **Drill-through:** right-click a tier bar (or waterfall segment) → Drill through → Segment Detail. Drill-through field `dim_client[client_tier]`, **Keep all filters on** so the year and risk-profile selections carry over. Back button on Page 2.
- **Tooltip:** the tier and region bars show Organic Growth Rate and Market Change ÷ Ending AUM LY as tooltips, so the reader can see growth *rates* without a separate chart (idea taken from prototype option 4).

## 5. Prototype with Claude
`scripts/00_make_extract.py` builds `data/growth_extract.csv` (75 rows); column types are labeled in `data/README.md`. I uploaded both to Claude Desktop and asked for at least three Power BI–available visual options for the flows-vs-market split. Images are in `design/prototypes/`.

| Option | Week 11 assessment | Verdict |
|---|---|---|
| 1. Waterfall (net flows by tier → market change by tier → total) | Composition of a change; one measure split by two categoricals. Shows that the $2.08B total is almost all market change at a glance, and handles negative values in years like 2022. Weakness: six bars mix two dimensions, and it doesn't show region. | **Adapt**: build the firm-level waterfall (Net Flows → Market Change → Total) without the tier breakdown. In Power BI the waterfall's Breakdown field shows the change *between* categories, so it can't reproduce Claude's six-bar version correctly; the tier split goes in visual 6. |
| 2. Stacked bar, small multiples by tier × region | Comparison + composition in dollars, 2 measures, 2 categoricals. Honest scale. Weakness: with a shared $0–600M axis, Retail's bars are almost invisible, and 15 bars are a lot for a 10-second read. | **Adapt**: build separate tier and region stacked bars instead of small multiples |
| 3. 100% stacked bar by tier and region | Part-to-whole only. Makes Retail's 52% new-money share obvious, but hides scale: Retail's $86M change looks as big as UHNW's $1.58B. It also breaks when Market Change is negative (2022, when AUM fell 7%). | **Reject** |
| 4. Scatter: organic growth % vs. market change % (bubble = 2023 AUM) | Relationship between two rate measures across 15 segments. Good insight (Retail grows from new money, UHNW from markets), but it answers "how fast," not "where did the dollars come from," and it's too complex for a 10-second read. | **Reject as main visual; adapt** its rates into tooltips |

**Choice:** a firm-level waterfall for the split plus sorted stacked bars for tier and region. The question is about *where the dollars came from*, so the split must be shown in dollars on a zero-based axis. The waterfall answers "markets or new money" and the bars answer "which segments and regions."

**What Claude got wrong**
- **Option 4 labels Market Change ÷ AUM as "market return."** Market Change also includes fees and other cash effects, so calling it a market return contradicts the required caveat.
- **Option 3's subtitle says every region is "~96–97% market-driven,"** but the Northeast is 95.6%. The region bars are also not sorted correctly: Midwest (3.0% new money) is placed below West (2.7%).
- **Option 2's HNW panel is not sorted.** It reuses the UHNW region order, so Mid-Atlantic ($100M) sits above Southeast ($114M).
- **Option 3 would fail for a year with negative market change.** Claude did not mention this.

All dollar figures in the four charts (e.g., $2,084.6M total change, $1,572.5M UHNW market change, $44.2M Retail net flows) match the extract. Claude did not add balances across years.
- **Option 1 can't be built as drawn in Power BI.** Claude said the six-bar waterfall was available in Power BI Desktop, but Power BI's waterfall Breakdown field shows the change between categories (meant for time series), so it would not produce those bars.

## 6. Claude-assisted formatting measure
I asked Claude for a dynamic insight title for the waterfall that states the year, the growth rate and whether growth came from markets or new money. It is applied with Format → General → Title → fx → Field value.

**Claude's draft**
```DAX
Title Growth =
SELECTEDVALUE(dim_date[year]) & " AUM grew " & FORMAT([AUM YoY %], "0.0%") &
    IF([Market Change] > [Net Flows], " - mostly from markets", " - mostly from new money")
```

**My final DAX**
```DAX
Title Growth =
VAR yr = SELECTEDVALUE ( dim_date[year] )
VAR chg = [Net Flows] + [Market Change]
VAR mktShare = DIVIDE ( [Market Change], chg )
RETURN
    IF (
        ISBLANK ( yr ) || ISBLANK ( [Market Change] ),
        "Select one year (2021-2024) to see where AUM growth came from",
        yr & ": AUM " & IF ( chg >= 0, "grew ", "fell " ) & FORMAT ( ABS ( [AUM YoY %] ), "0.0%" )
            & " - " & FORMAT ( ABS ( mktShare ), "0%" ) & " of the change came from "
            & IF ( ABS ( [Market Change] ) >= ABS ( [Net Flows] ), "markets, not new money", "new money, not markets" )
    )
```
For 2024 it reads: "2024: AUM grew 19.6% - 96% of the change came from markets, not new money."

**What I changed and why**
- **Blank / multi-year guard:** with no single year selected (or 2020, which has no prior year) the draft showed a broken title like " AUM grew %". Mine shows a prompt instead.
- **Negative years:** in 2022 AUM fell 7.0%, and the draft would have said "grew -7.0%". Mine says "fell" and uses absolute values.
- **Comparison:** the draft compared signed values (`[Market Change] > [Net Flows]`), which picks the wrong driver when market change is a large negative number. I compare absolute sizes.
- **Added the share** (96% from markets) so the title states the insight with a number, not just a direction.

The same approach is used for the tier and region chart titles (`Title Tier`, `Title Region`) and for the dynamic alt text measures (`Alt …`) on every chart and card.
