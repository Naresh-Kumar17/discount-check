# Data Contracts

All agents must follow these formats. Only the owner can approve a change.

General rules: UTF-8, comma-separated CSV with a header row, dates as YYYY-MM-DD (Asia/Karachi), prices in PKR as plain numbers, empty field means unknown.

## 1. data/listings.csv (owner creates, Collector reads)
| Column | Type | Required | Notes |
|---|---|---|---|
| listing_id | text | yes | Never reused. Example: SH001, CL001, HC001 |
| store | text | yes | Short store code |
| category | text | yes | shoes, clothes, home_care |
| url | text | yes | Product page |
| variant | text | no | Size or pack to track |
| pack_qty | number | no | For home_care |
| pack_unit | text | no | ml, g, piece |
| added_on | date | yes | |

## 2. data/raw/YYYY-MM-DD.csv (Collector writes)
One row per listing per run. A retry adds a new row and does not overwrite.

| Column | Type | Notes |
|---|---|---|
| listing_id | text | |
| checked_at | datetime | ISO 8601 with +05:00 |
| name | text | As shown |
| seller | text | |
| sale_price | number | Empty if not found |
| original_price | number | Empty if not shown |
| status | text | ok, out_of_stock, not_found, blocked, parse_error |
| error | text | Short reason |

## 3. data/discounts.db (Data agent writes, SQLite)
**listings:** same columns as listings.csv, primary key listing_id.

**prices:** listing_id, date, checked_at, name, seller, sale_price, original_price, status. Primary key (listing_id, date).

Which row wins for a day: the latest row with status ok. If none, the latest row.

**issues:** date, listing_id, issue, detail.

Issue codes: missing_day, price_zero_or_negative, original_below_sale, price_jump_over_60pct, name_changed, variant_missing. Flag these. Do not silently fix or delete them.

Exclude non-positive sale prices from calculations. Check the selected row itself. An issue from a different attempt must not exclude a valid selected price.

## 4. data/results (Analysis agent writes)
Read only data/discounts.db. Write four CSVs with the headers below. Follow prd.md section 7. Unprefixed method fields use fixed. The rolling_ fields use rolling. The main limit is 10 percentage points.

Use 1 for true, 0 for false and empty for unknown or inapplicable. Store percentages as fractions (0.25 means 25%). Leave rates empty for zero denominators. Use exact decimals or fractions for comparisons before writing any rounded output. Never classify from a rounded percentage.

### daily.csv
One row per listing per calendar day from added_on through last_date, including missing dates.

```csv
listing_id,date,status,sale_price,original_price,discounted,run_start,run_has_gap,normal_price,normal_days,advertised_pct,real_pct,eligible,overstated_5,overstated_10,overstated_20,rolling_normal_price,rolling_normal_days,rolling_real_pct,rolling_eligible,rolling_overstated_5,rolling_overstated_10,rolling_overstated_20,rise_before
```

- Copy status and prices from the selected row. Leave all three empty for a missing date. Use only ok rows with positive sale prices in medians.
- discounted follows the three states in prd.md section 7.1. An original below sale gives an empty flag even though the valid sale price still counts in medians.
- run_start and run_has_gap are empty outside a run. Keep run_start during unknown days. Set run_has_gap to 1 from the first unknown day through the rest of that run, otherwise 0. Do not change earlier rows.
- normal_days counts valid prices in the fixed window and stays constant during the run. Outside a run leave both fixed window fields empty. Leave normal_price empty if fewer than 10 prices qualified or from the eighth consecutive unknown day through the end of that run. Keep the original count.
- rolling_normal_days counts valid prices in the previous 14 calendar days. Leave rolling_normal_price empty below 10. The fixed gap rule does not apply to rolling.
- advertised_pct is empty unless discounted is 1. For each method, eligible is 1 only on discounted days with a known normal price. Otherwise use 0 and leave that method's real discount and overstated flags empty.
- rise_before is empty except on run starts with enough history.

### listing_summary.csv
One row per listing.

```csv
listing_id,category,store,name,url,latest_sale_price,latest_price_date,days_recorded,valid_price_days,expected_days,discounted_days,eligible_days,overstated_days_5,overstated_days_10,overstated_days_20,is_overstated_5,is_overstated,is_overstated_20,rolling_eligible_days,rolling_overstated_days_5,rolling_overstated_days_10,rolling_overstated_days_20,rolling_is_overstated_5,rolling_is_overstated,rolling_is_overstated_20,always_on_sale,has_rise_before
```

- Use the latest non-empty name. Take latest_sale_price and latest_price_date from the most recent valid price day. Leave both empty if none exists.
- days_recorded counts ok and out_of_stock days. expected_days counts calendar days from added_on through last_date inclusive. valid_price_days counts usable sale prices. discounted_days counts confirmed discounts.
- Count eligible and overstated days separately for each method. Keep the counts even below 3 eligible days, but leave all three listing verdicts for that method empty. Unsuffixed verdicts use 10 points.
- always_on_sale and has_rise_before follow section 7.4. Keep unknown results empty.

### category_summary.csv
One row for each of shoes, clothes and home_care, even with no eligible listings.

```csv
category,listings_total,listings_eligible,listings_overstated,overstated_rate,listings_overstated_5,overstated_rate_5,listings_overstated_20,overstated_rate_20,rolling_listings_eligible,rolling_listings_overstated,rolling_overstated_rate,rolling_listings_overstated_5,rolling_overstated_rate_5,rolling_listings_overstated_20,rolling_overstated_rate_20,always_on_sale_count,always_on_sale_checked,rise_before_count,rise_before_checked,checks_recorded,checks_expected,coverage_rate,first_date,last_date
```

- For each method count only listings with at least 3 eligible days in its denominator and numerator. Divide each overstated count by that method's eligible count. Unsuffixed rates and counts use 10 points. Store rates for positive denominators even below 30. The UI applies the display minimum.
- For always-on-sale and price-rise measures, count positive listings in count and all known yes/no listings in checked. Exclude unknowns from both.
- Use the category's earliest added_on and the overall last_date for its period. Leave dates empty for a category with no listings. Sum recorded and expected checks for that category.

### run_summary.csv
One row for the full dataset.

```csv
first_date,last_date,last_updated,checks_recorded,checks_expected,coverage_rate,is_test_data
```

- Use the earliest added_on, latest date in prices and latest checked_at in prices respectively. Keep the +05:00 timestamp. Rebuilding does not advance the data date.
- Sum days_recorded and expected_days across listings. In both summary files divide checks_recorded by checks_expected for coverage_rate.
- Determine is_test_data before writing results as described below.

## 5. Test data
tests/fixtures/ holds small made-up files in the same formats. Every name starts with TEST. Test data must never appear in real results.

Check every non-empty product name in prices across all dates, before selecting the latest name. Ignore null and blank names. Trim surrounding spaces for this check only. The prefix TEST is case-sensitive.

- All observed names start with TEST: set is_test_data to 1 and write only to a separate test results folder.
- No observed name starts with TEST and at least one name exists: set is_test_data to 0.
- Mixed prefixes: stop with a clear error before writing any result file.
- No usable names, including an empty database: stop and report that the data source cannot be identified. Do not guess or replace previous results.

The prefix is a project convention. It cannot identify a listing whose name was never recorded.

## 6. Price safety rules
- status ok requires a sale_price above 0. Otherwise use parse_error.
- Do not take instalment, delivery, voucher or "starting from" prices as the sale price.
- Read the price for the chosen variant. If it can't be confirmed, use parse_error.
- A price change of more than 60% in a day is flagged. The owner checks it before publishing.
