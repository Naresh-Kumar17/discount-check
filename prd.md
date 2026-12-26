# Discount Check: Product Requirements

Version 1.0 | 24 December 2026

## 1. Problem
Online stores show a "was" price next to a sale price. A shopper can't easily tell if the "was" price was ever really charged.

## 2. Goal
Measure how often advertised discounts are larger than the real price drop, for three daily-use categories in Pakistan.

**Main question:** which category has the highest share of overstated discounts?

**Second questions:**
- Do prices rise shortly before a discount?
- How many listings are always "on sale"?
- Does the result differ by store or price range?

## 3. Why this project
It is an internship portfolio project. It shows data collection, cleaning, SQL, analysis, a dashboard and honest reporting. Price trackers already exist, so tracking alone is not the value.

## 4. Users
| User | Needs |
|---|---|
| Recruiter | Understand the question, result and your work in 2 minutes |
| Shopper | See which category to be careful with |
| You (owner) | Know each day if collection worked |

## 5. Scope
| Category | Listings |
|---|---|
| Shoes | 100 |
| Clothes | 100 |
| Home and personal care | 100 |

**In scope:** 1 or 2 stores, one check per day, database, dashboard, report.

**Out of scope:** user accounts, mobile app, price alerts, machine learning, fake product detection, delivery fees, vouchers, bank card offers.

## 6. Words used
- **Listing:** one product page plus one chosen size or pack.
- **Sale price:** the price shown to any buyer today, before delivery and vouchers.
- **Original price:** the crossed-out "was" price. It may be empty.
- **Valid price day:** the selected daily row has status `ok` and a positive sale price.
- **Discounted day:** a valid price day with an original price above the sale price.
- **Discount run:** discounted days for one listing with no confirmed non-discounted day between them.
- **Unknown:** insufficient evidence to decide. Keep this separate from zero and false.

## 7. Calculation rules
### 7.1 Days and runs
Use the selected daily row for each listing and Karachi calendar date. Never fill gaps or use future observations.

| Observation | Discount status | Effect on a run |
|---|---|---|
| Valid price, original above sale | Yes | Start a run if none is active, otherwise continue it |
| Valid price, original empty or equal to sale | No | End the run before this day |
| Valid price, original below sale | Unknown | Keep the run open. The sale price still counts in medians |
| Missing row, out of stock, failed check, missing or non-positive sale price | Unknown | Keep the run open. Exclude the price from medians |

Unknown days never start a run. The first observed discounted day is the run start, even when tracking begins during a sale. Changes in either price alone do not restart a continuing discount.

Count consecutive unknown calendar days inside the run. A discounted day resets the count. After 1–7 unknown days the same fixed price can still be used. From the eighth consecutive unknown day, the fixed price and fixed result are unknown for the rest of that run. Keep earlier results unchanged. Only a confirmed end followed by a new run allows a new fixed price. This gap rule does not disable rolling calculations.

### 7.2 Normal prices
Use the median of valid sale prices in the specified 14 calendar days. Require at least 10 valid days. Include valid prices from earlier sales. For an even count, average the two middle prices. Never extend the window to replace missing prices.

- **Fixed (main):** use the 14 days immediately before the run start. Keep that median throughout the run, subject to the gap rule. If unavailable at the start, it stays unknown for the entire run.
- **Rolling (comparison):** use the 14 days immediately before each day. Recalculate each day.

Both windows exclude their reference day. Calculate each method independently.

### 7.3 Discounts and classifications
Use exact decimal or fraction arithmetic for all comparisons. Compare before rounding, including when division would give a repeating decimal.

**Advertised discount** = (original - sale) / original

**Real discount** = (normal - sale) / normal. It can be zero or negative.

Calculate advertised discount only on discounted days. Calculate real discount only on eligible days for that method.

**Eligible day:** a discounted day with a known normal price for that method.

**Overstated day:** advertised minus real discount is strictly greater than the selected limit. Use 10 percentage points as the main setting and also report 5 and 20. These are project choices. An ineligible day has no verdict.

**Eligible listing:** at least 3 eligible days for that method across all runs. With fewer days, leave the listing unclassified and exclude it from both parts of the rate.

**Overstated listing:** more than half of an eligible listing's eligible days are overstated. Exactly half does not qualify.

**Category rate** = overstated listings / eligible listings for the same method and limit. A zero denominator gives an unknown rate. Report both counts. Use fixed at 10 points for the main answer. Compare rolling separately. Each method needs 30 eligible listings per category to display a rate or rank it.

### 7.4 Other measures
**Always on sale:** require at least 14 valid price days. Below that, the result is unknown. Otherwise a confirmed non-discounted day means no. If every valid price day is discounted, the answer is yes. If any valid day has unknown discount status and none confirms a non-discounted day, the answer is unknown. Count this separately. The 3-day eligibility rule still applies to category rates.

**Price rise before discount:** check only the first observed day of each run. Compare the median of the preceding 7 calendar days with the median of the 14 calendar days immediately before those. Require at least 5 and 10 valid prices respectively. Otherwise the check is unknown. A rise means the recent median is strictly more than 10% above the earlier median. A listing counts once if any checked run shows a rise. If none show a rise, report no if at least one was checked, otherwise unknown.

**Coverage** = recorded checks / expected checks. Expect one check per listing per day from added_on through the latest date in prices, inclusive. Count one selected ok or out_of_stock row as recorded. Failed and missing checks do not count. Show both counts. Coverage measures checks, not usable prices.

### Worked examples
Each row is one eligible day at the 10-point limit. A single day cannot classify a listing.

| Normal | Original | Sale | Advertised | Real | Overstated |
|---|---|---|---|---|---|
| 2,000 | 3,000 | 1,800 | 40% | 10% | Yes |
| 2,500 | 2,500 | 2,000 | 20% | 20% | No |
| 1,500 | 2,000 | 1,500 | 25% | 0% | Yes |

**TEST genuine 20-day sale:** 14 valid days at Rs. 1,000, then 20 days at Rs. 800 with Rs. 1,000 crossed out. The fixed median stays at Rs. 1,000. The rolling median is Rs. 1,000 on sale days 1–7, Rs. 900 on day 8 and Rs. 800 on days 9–20. At 10 points, fixed flags 0 of 20 days and rolling flags 12 of 20. Only rolling classifies this listing as overstated. At 20 points both flag 0 of 20 because equality does not count.

**TEST gap:** two eligible fixed days, eight missing days, then another discounted day. The run continues but only the first two days are fixed-eligible. With no other eligible days this listing has no fixed classification. With only seven missing days, the returning discounted day would be the third eligible day.

## 8. Requirements
| ID | Requirement | Priority |
|---|---|---|
| R1 | Check each store's terms and robots.txt before collecting | Must |
| R2 | Collect all listings once a day | Must |
| R3 | Wait at least 5 seconds between requests to one store | Must |
| R4 | Never bypass logins, CAPTCHAs or blocks | Must |
| R5 | Record failures and out-of-stock items. Never delete records | Must |
| R6 | Keep raw files unchanged | Must |
| R7 | Rebuild the database from raw files with one command | Must |
| R8 | Calculate both methods in section 7. Use fixed for the main findings | Must |
| R9 | Show sample size beside every percentage | Must |
| R10 | Dashboard as described in ui.md | Must |
| R11 | Automatic daily run | Should |
| R12 | Public online demo | Could |

## 9. Timeline (starts 28 December 2026)
| Week | Target |
|---|---|
| 1 | Store checks done. 30 shoe listings collecting. All three categories started |
| 2 | 300 listings. Database and checks working |
| 3 | Check whether the earliest listings have enough eligible days |
| 4 | Dashboard draft |
| 5 | Hand checks and fixes |
| 6 | Report, code and demo published |

This is a proposal. Adjust it to your free time.

## 10. Success
- At least 28 days of data.
- At least 95% of daily checks recorded.
- At least 30 fixed-eligible listings per category for the main answer. Apply the same minimum separately to rolling. Below it, show "Not enough data".
- 20 randomly chosen results match a hand calculation.
- Another person can run the project using setup.md.

## 11. Risks
| Risk | Response |
|---|---|
| Store forbids or blocks collection | Choose another store, or record a small sample by hand |
| Page design changes | Daily failure report, then fix the parser |
| Computer is off | Mark the day as missed. Never invent prices |
| Few discounts happen | Report that. Do not lower the rules to get a result |
| Short history | State that findings cover only the tracked period |
| A sale was already running when tracking began | Show how many listings lack enough eligible days for each method |
| A sale might end and restart during a gap | Mark the gap and apply the eighth-day rule |
| Claims against sellers | Describe prices only. Never claim intent or fraud |
| Listings chosen by hand are biased | Write down the selection rule before choosing |

## 12. Listing selection rule
For each category, take listings in the store's default or best-selling order. Skip duplicates and items out of stock on day one. Record the date and the page you took them from.

## 13. Open decisions
- Which stores?
- Are the four agents AI tools or people?
- What is the application deadline?
