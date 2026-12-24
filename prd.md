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
- **Discounted day:** original price is higher than sale price.

## 7. Calculation rules
**Normal price** = median sale price over the 14 calendar days before today. Today is not included. At least 10 of those days must have a price.

**Advertised discount** = (original - sale) / original

**Real discount** = (normal - sale) / normal. It can be zero or negative.

**Overstated day:** advertised discount minus real discount is more than 10 percentage points. The 10-point limit is a chosen setting, not a standard. Report results at 5, 10 and 20 too.

**Eligible day:** a discounted day that has a normal price.

**Overstated listing:** more than half of its eligible days are overstated.

**Category rate** = overstated listings / listings with at least one eligible day.

**Always on sale:** discounted on every recorded day, with at least 14 days recorded. These stay in the category rate and are also counted separately.

**Price rise before discount:** for the first day of a discount run, the median price of the 7 days before it is more than 10% above the median of the 14 days before those. This needs 21 days of history (at least 5 recorded days in the first window and 10 in the second).

### Worked examples
| Normal | Original | Sale | Advertised | Real | Overstated |
|---|---|---|---|---|---|
| 2,000 | 3,000 | 1,800 | 40% | 10% | Yes |
| 2,500 | 2,500 | 2,000 | 20% | 20% | No |
| 1,500 | 2,000 | 1,500 | 25% | 0% | Yes |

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
| R8 | Calculate the measures in section 7 | Must |
| R9 | Show sample size beside every percentage | Must |
| R10 | Dashboard as described in ui.md | Must |
| R11 | Automatic daily run | Should |
| R12 | Public online demo | Could |

## 9. Timeline (starts 28 December 2026)
| Week | Target |
|---|---|
| 1 | Store checks done. 30 shoe listings collecting. All three categories started |
| 2 | 300 listings. Database and checks working |
| 3 | First results for the earliest listings |
| 4 | Dashboard draft |
| 5 | Hand checks and fixes |
| 6 | Report, code and demo published |

This is a proposal. Adjust it to your free time.

## 10. Success
- At least 28 days of data.
- At least 95% of daily checks recorded.
- At least 30 eligible listings per category. Below that, show "Not enough data".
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
| Claims against sellers | Describe prices only. Never claim intent or fraud |
| Listings chosen by hand are biased | Write down the selection rule before choosing |

## 12. Listing selection rule
For each category, take listings in the store's default or best-selling order. Skip duplicates and items out of stock on day one. Record the date and the page you took them from.

## 13. Open decisions
- Which stores?
- Are the four agents AI tools or people?
- What is the application deadline?
