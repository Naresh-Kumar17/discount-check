# UI Specification

Tool: Streamlit. Charts: Plotly. Language: simple English. Desktop first, readable on a phone.

## Layout
Sidebar filters: category, store, date range (price chart and daily views only) and price range. Use latest_sale_price from listing_summary.csv. Groups are under Rs 1,000, Rs 1,000 through Rs 3,000 inclusive, above Rs 3,000 and unknown price.

Every page shows first_date, last_date and last_updated from run_summary.csv. Use the time of the latest check, even after a rebuild.

Read only the four result CSVs. Use fixed at 10 percentage points on pages 1–3. No method selector. Show both methods on page 4.

Summaries cover the full tracked period. Use category_summary.csv for unfiltered category results. For filtered groups count the existing listing verdicts in listing_summary.csv. Count 1 as positive and both 0 and 1 as eligible. Exclude blanks. Never recompute normal prices or verdicts. Compare rates using exact counts before display rounding.

## Page 1: Overview
1. Title: Are these discounts real?
2. One sentence with the main answer, built from the data. Example format: "[Category] had the highest share of overstated discounts: X of Y listings."
3. Three cards showing total, eligible and always-on-sale counts. For qualifying categories show the fixed rate and "X of Y eligible listings".
4. Bar chart of overstated rate by category, axis from 0 to 100%.
5. Short note: "Covers only the listings and dates tracked."

If categories tie, say so. A listing needs 3 eligible days for the method. With fewer than 30 eligible listings in a category after filtering, show counts and "Not enough data". Omit its rate, bar and rank. With no qualifying categories, show no winner. With only one, show its result without claiming it beats other categories.

## Page 2: Listings
Table: name (link to store), category, store, latest valid price and its date, days recorded, eligible days, overstated days, fixed verdict and always on sale. Show "Unknown" for empty verdicts. Keep day counts visible even below 3 eligible days.
Sort by any column. Search by name. Download as CSV.

## Page 3: Price history
Pick one listing. Plot valid sale prices, available original prices and the fixed normal price during runs. Mark fixed overstated days. Break lines at missing or unusable prices and between runs for the fixed line. Keep a valid sale price visible when original is below sale, mark the discount unknown and explain any run gap. Never draw an unknown fixed price.

## Page 4: Method and limits
- Explain prd.md section 7 with the genuine 20-day TEST sale. Explain the 10-of-14 history rule, the eighth consecutive unknown day and the 3-day listing minimum.
- Compare fixed (main) and rolling side by side at 5, 10 and 20 points. Show each method's own eligible and overstated listing counts. Apply the 30-listing display minimum separately. Explain that different listings may qualify.
- How listings were chosen.
- Show overall coverage from run_summary.csv with recorded and expected counts. Explain that out-of-stock checks count for coverage but cannot supply a valid price.
- Limits: short period, few stores, delivery and vouchers ignored, no claim about intent.

## States
| Case | Message |
|---|---|
| No result files | "No results yet. Run the analysis first." |
| Filter gives nothing | "No listings match these filters." |
| No confirmed discounts in the selection | "No confirmed discounts yet." |
| Discounts observed but no fixed eligible days | "No usable pre-sale price history for these discounts." |
| Discounts observed but no rolling eligible days (Method page) | "Not enough rolling price history for these discounts." |
| Listing has fewer than 3 eligible days for a method | "Unknown. At least 3 eligible days are needed." |
| run_summary.csv has is_test_data = 1 | Red banner on every page: "TEST DATA. Not real prices." |
| last_updated over 2 days old | "Data may be out of date." |

## Style
- One main color, plus red only for overstated items.
- Do not rely on color alone; add a text label or marker.
- Prices as "Rs 2,500". Percentages with no decimals.
- Use "overstated". Never "scam", "fake" or "cheating".

## Acceptance
- Main answer visible without scrolling on a laptop.
- Every percentage has its count.
- All four pages work with test data and with empty data.
