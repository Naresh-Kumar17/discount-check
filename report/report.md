# Discount Check trial in Pakistan

**24–26 December 2026 · Last observation 26 December 2026 at 09:30:18 PKT**

## Question

Which category has the highest share of listings with overstated discounts?

**The question is not answered yet.** None of the five tracked listings qualified for a verdict. The share of overstated listings is unknown.

## Method

For each listing, we compare the discount shown by the crossed-out price with the price drop measured against earlier sale prices. The main method takes the median price before the sale began and keeps it fixed during that sale. The comparison method moves the history window forward each day.

A day can be judged only when the discount and its reference price are known. A listing needs enough eligible days, and the gap must exceed the chosen limit on more than half of them to count as overstated. Each category rate divides flagged listings by eligible listings for that method. The [calculation rules](../prd.md#7-calculation-rules) give the exact windows, limits and minimum sample sizes.

## Results

| Date | Recorded checks | Observations |
|---|---:|---|
| 24 December 2026 | 5 of 5 | All five shoes already showed a discount. |
| 25 December 2026 | 0 of 5 | The entire day was missed. Prices are unknown. |
| 26 December 2026 | 5 of 5 | Each shoe had the same sale and crossed-out prices as on 24 December. |

Coverage was **67% (10 of 15 expected checks)**, rounded to the nearest whole percent. Neither the fixed nor the rolling method had an eligible listing. No category can be ranked.

For example, SH001 showed Rs. 11,450 against a crossed-out Rs. 22,900 on both observed dates. That tells us what the store advertised. We have no earlier observation showing what a shopper would have paid before this sale.

## Limits

- The trial covered five shoes at one store, Al-Fatah. There were no clothes or home and personal care listings to compare.
- All sales were active when tracking began. More days in the same sale cannot supply the missing pre-sale history for the fixed method.
- The missed day leaves a gap. Matching prices before and after it do not tell us what happened that day.
- Permission for automated collection remains unclear. See the [store checks](../collector/STORE_CHECKS.md). The findings describe displayed prices and say nothing about seller intent.

## Next steps

- Clarify store permission before collecting more data. Track all categories across more stores and observe prices before new sales begin.
- Check a sample against the original records and verify the calculations by hand.
- When categories qualify, show a **Wilson 95% confidence interval** beside each category rate, using overstated and eligible listing counts. This proposed range would show uncertainty from sample size. It cannot correct for a narrow sample or shared pricing decisions within a store.

## Data used

The findings use only the real files in `data/results/`. Dates and coverage come from `run_summary.csv`, category counts from `category_summary.csv`, the sample from `listing_summary.csv` and prices and gaps from `daily.csv`. The TEST dashboard is excluded.
