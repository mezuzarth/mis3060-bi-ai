# Power BI → Streamlit map

Full details, with what was added or changed and why, are in `../spec.md` (section 2).

| Assignment 7 Power BI | Assignment 8 Streamlit |
|---|---|
| Report page 1, "Growth Drivers" (`powerbi_page1_growth_drivers.png`) | **Growth Overview** page |
| 4 KPI cards (Ending AUM + vs. 2023, Net Flows, Market Change, Organic Growth) | 4 `st.metric` cards with deltas |
| Waterfall (net flows vs. market change) | Plotly `go.Waterfall`, Ending AUM 2023 → 2024 |
| Stacked bars by client tier and by region | Plotly sorted stacked bars + `st.dataframe` (`st.column_config`), in two tabs |
| Market Change caveat text box | `st.caption` under the waterfall + About page |
| Year slicer | Sidebar `selectbox` (`key="year"`), shared by every page |
| Risk profile slicer | Client Explorer page filter (`multiselect`) |
| Edited interactions (tier ↔ region) | Sidebar Client tier and Region filters (`key=`) |
| Dynamic DAX titles | f-string insight titles |
| Report page 2, "Segment Detail" drill-through (`powerbi_page2_segment_detail.png`) | Growth Overview **segment row** (pick one tier in the sidebar) |
| 5 segment KPI cards | `st.metric`: Ending clients, Avg AUM per client, Fee yield, AUM-weighted alpha + signal |
| Segment AUM line chart | Growth Overview AUM trend (follows the sidebar tier) |
| Top 10 clients table | Advisor Explorer top 10 + Client Explorer list (with CSV download) |
| — (new) | **Advisor Explorer**: scorecard, gap vs. firm, drill-down |
| — (new) | **Client Explorer**: filters, download, return vs. benchmark |
| — (new) | **About**: definitions, limitations, audited summary |

Side-by-side: `side_by_side.png` (Power BI page 1 vs. the Streamlit Growth Overview, both 2024, all tiers and regions).
