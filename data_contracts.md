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

Rows with price_zero_or_negative are left out of calculations.

## 4. data/results (Analysis agent writes)
**daily.csv:** listing_id, date, sale_price, original_price, normal_price, advertised_pct, real_pct, eligible, overstated_5, overstated_10, overstated_20, rise_before

**listing_summary.csv:** listing_id, category, store, name, url, days_recorded, eligible_days, overstated_days_10, is_overstated, always_on_sale, has_rise_before

**category_summary.csv:** category, listings_total, listings_eligible, listings_overstated, overstated_rate, always_on_sale_count, rise_before_count, rise_before_checked, first_date, last_date

Percentages are stored as fractions (0.25 means 25%). True/false values are 1 or 0. category_summary.csv uses the 10-point limit.

## 5. Test data
tests/fixtures/ holds small made-up files in the same formats. Every name starts with TEST. Test data must never appear in real results.

## 6. Price safety rules
- status ok requires a sale_price above 0. Otherwise use parse_error.
- Do not take instalment, delivery, voucher or "starting from" prices as the sale price.
- Read the price for the chosen variant. If it can't be confirmed, use parse_error.
- A price change of more than 60% in a day is flagged. The owner checks it before publishing.
