# Part E — Design Critique with Claude

**How:** I gave Claude Desktop screenshots of both pages (`dashboard/page1.png`, `dashboard/page2.png`), the audience (Wildcat Capital's managing director) and the business question, and asked for a critique against the Week 11 checklist plus its top three changes.

**Claude's top three:** (1) rebuild Page 2 around the question (tier title, insight title, tier waterfall, 2024 time frame); (2) make net flows visible and use one color code across both pages; (3) make the titles dynamic or remove the slicers, and move the KPI cards into a top row.

## Suggestions and decisions
| # | Claude's suggestion | Decision | Reason |
|---|---|---|---|
| 1 | Use **one color code** for the whole report: Net Flows is blue in the waterfall, gray in the tier chart and light blue in the region chart. | **Accept** | Correct. One series in different colors breaks the one-accent rule and makes the reader re-learn the legend. Both bar charts now use gray for Net Flows and the same blue (#2563EB) for Market Change. The waterfall colors by increase/decrease/total (Power BI can't color it by category), so I note that in the legend rather than change the chart type. |
| 2 | Move the **KPI cards into a top row** of equal size, with charts below in reading order; shrink the waterfall. | **Accept** | The cards were mid-page under the slicers, so the reader's eye hit the waterfall before the headline numbers. Cards are now one equal-sized row across the top, then the waterfall (left) and the tier/region charts (right). This is the before/after change below. |
| 3 | **Make net flows visible:** Market Change dwarfs Net Flows, so "the most new money came from Retail / Northeast" has no visual evidence. | **Adapt** | Fair point, but adding two more charts would crowd the page. I kept the stacked bars and turned on data labels for the Net Flows segment, and the tooltips show Organic Growth Rate, so the new-money figures can be read without extra visuals. |
| 4 | **Standardize number formats:** "$2,007.1M" on the waterfall vs. "$2.01bn" on the card; add the missing Midwest label. | **Adapt** | I kept $M on the charts on purpose: in $bn, net flows would read "$0.08bn" and the alt text would no longer match the labels. I did fix the missing Midwest label by turning on total labels, so every bar shows its value. |
| 5 | Make the **hard-coded titles dynamic** or remove the slicers, because clicking 2022 would make every title wrong. | **Reject** | The titles are already dynamic DAX measures (`Title Growth`, `Title Tier`, `Title Region`) applied with Format → Title → fx. Choosing 2022 changes them (e.g., "2022: AUM fell 7.0%…"). The risk-profile slicer stays because the assignment requires a second slicer. **This is the claim Claude got wrong (see below).** |
| 6 | **Rebuild Page 2** around the question with a tier-level waterfall and a region split. | **Reject** | The assignment fixes Page 2's content (five cards, AUM trend, top 10 with conditional formatting, dynamic subtitle). Page 1 already shows each tier's flows-vs-market split, and the tier/region bars can be cross-filtered. A second waterfall would repeat Page 1. |
| 7 | **Clean up the Page 2 table:** rename snake_case headers, merge first/last name, drop `client_id`. | **Adapt** | I renamed the headers (Client ID, First name, Last name, Ending AUM) but kept `client_id`: the Top N filter is on it so two clients with the same name aren't merged, and it lets the director look a client up. |
| 8 | **Split the Alpha card:** "1.41% In line" puts two metrics in one card. | **Reject** | The assignment asks for "AUM-Weighted Alpha with Alpha Signal" — the signal is a label for the alpha value, not a separate metric. The column headers name both. |
| 9 | Small cleanups: remove gridlines where bars have data labels; drop the unused "Decrease" legend item; make the page title an answer, not a question. | **Adapt** | Removed gridlines on the two bar charts (labels carry the values). Kept the "Decrease" legend item because 2022 has negative market change and the legend must cover it. Kept the question as the page heading: the dynamic waterfall title directly under it gives the answer. |

## One claim Claude got wrong
Claude said the chart titles are **hard-coded** ("The titles say '2024', '96%' and '76%', but the slicers can change the numbers underneath them… If someone clicks 2022, every title becomes wrong"). That is false: all three titles are DAX measures attached with **Format → Title → fx → Field value**. Selecting 2022 changes the waterfall title to "2022: AUM fell 7.0%…" and the tier/region titles recompute too. Claude only saw a static screenshot, so it couldn't tell a dynamic title from typed text.

It also said Page 2 doesn't name the tier and has no visible back button, but the page has a dynamic subtitle ("UHNW clients – 2024 segment detail", `Subtitle Segment` measure) and the drill-through back button. And it quoted UHNW growth as "$1.59bn, 99% from markets"; the actual figure is $8.1M + $1,572.5M = **$1.58bn** (99.5% from markets).

## Before / after (accepted changes #1 and #2)
**Before:** KPI cards in the middle of the page under the slicers; Net Flows in a different color on each chart.

![before](before.png)

**After:** one row of equal KPI cards across the top; Net Flows gray and Market Change blue in both bar charts.

![after](after.png)
