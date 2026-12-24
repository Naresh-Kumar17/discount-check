# UI Specification

Tool: Streamlit. Charts: Plotly. Language: simple English. Desktop first, readable on a phone.

## Layout
Sidebar with page links and filters: category, store, date range (for the price chart and daily views only), price range (Under Rs 1,000; Rs 1,000 to 3,000; Above Rs 3,000, using the latest sale price).

Every page shows the data period and "last updated" at the top.

Category and price range totals on screen are counted from listing_summary.csv. Summaries cover the whole tracked period.

## Page 1: Overview
1. Title: Are these discounts real?
2. One sentence with the main answer, built from the data. Example format: "[Category] had the highest share of overstated discounts: X of Y listings."
3. Three cards, one per category: rate, "X of Y listings".
4. Bar chart of overstated rate by category, axis from 0 to 100%.
5. Short note: "Covers only the listings and dates tracked."

If two categories tie, say so. If a category has under 30 eligible listings, show "Not enough data" and leave it out of the ranking.

## Page 2: Listings
Table: name (link to store), category, store, days recorded, eligible days, overstated days, always on sale.
Sort by any column. Search by name. Download as CSV.

## Page 3: Price history
Pick one listing. Line chart of sale price, original price and normal price. Mark overstated days. Show gaps for missing days; do not connect them.

## Page 4: Method and limits
- The rules from prd.md section 7 in plain words, with one example.
- How listings were chosen.
- Data coverage: percent of checks recorded.
- Limits: short period, few stores, delivery and vouchers ignored, no claim about intent.

## States
| Case | Message |
|---|---|
| No result files | "No results yet. Run the analysis first." |
| Filter gives nothing | "No listings match these filters." |
| Under 14 days of data | "Still collecting history. Discounts can't be judged yet." |
| Test data | Red banner: "TEST DATA. Not real prices." |
| Latest data over 2 days old | "Data may be out of date." |

## Style
- One main color, plus red only for overstated items.
- Do not rely on color alone; add a text label or marker.
- Prices as "Rs 2,500". Percentages with no decimals.
- Use "overstated". Never "scam", "fake" or "cheating".

## Acceptance
- Main answer visible without scrolling on a laptop.
- Every percentage has its count.
- All four pages work with test data and with empty data.
