"""Read SQLite without modifying it. Export the four approved result files."""
import csv
import sqlite3
from collections import defaultdict
from contextlib import closing
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

from .calculations import daily_rows
from .summaries import category_summary, coverage, listing_summary

HEADERS = {
    "daily": (
        "listing_id,date,status,sale_price,original_price,discounted,run_start,"
        "run_has_gap,normal_price,normal_days,advertised_pct,real_pct,eligible,"
        "overstated_5,overstated_10,overstated_20,rolling_normal_price,"
        "rolling_normal_days,rolling_real_pct,rolling_eligible,rolling_overstated_5,"
        "rolling_overstated_10,rolling_overstated_20,rise_before"
    ).split(","),
    "listing_summary": (
        "listing_id,category,store,name,url,latest_sale_price,latest_price_date,"
        "days_recorded,valid_price_days,expected_days,discounted_days,eligible_days,"
        "overstated_days_5,overstated_days_10,overstated_days_20,is_overstated_5,"
        "is_overstated,is_overstated_20,rolling_eligible_days,rolling_overstated_days_5,"
        "rolling_overstated_days_10,rolling_overstated_days_20,rolling_is_overstated_5,"
        "rolling_is_overstated,rolling_is_overstated_20,always_on_sale,has_rise_before"
    ).split(","),
    "category_summary": (
        "category,listings_total,listings_eligible,listings_overstated,overstated_rate,"
        "listings_overstated_5,overstated_rate_5,listings_overstated_20,"
        "overstated_rate_20,rolling_listings_eligible,rolling_listings_overstated,"
        "rolling_overstated_rate,rolling_listings_overstated_5,rolling_overstated_rate_5,"
        "rolling_listings_overstated_20,rolling_overstated_rate_20,always_on_sale_count,"
        "always_on_sale_checked,rise_before_count,rise_before_checked,checks_recorded,"
        "checks_expected,coverage_rate,first_date,last_date"
    ).split(","),
    "run_summary": (
        "first_date,last_date,last_updated,checks_recorded,checks_expected,coverage_rate,"
        "is_test_data"
    ).split(","),
}


def detect_test(rows):
    flags = {name.strip().startswith("TEST") for row in rows
             if (name := row["name"]) and name.strip()}
    if not flags:
        raise ValueError("No usable product names. Cannot identify data source.")
    if len(flags) > 1:
        raise ValueError("Mixed TEST and real product names. No results written.")
    return int(flags.pop())


def exported(value):
    # Convert to decimal text only after all decisions have been made.
    if isinstance(value, Fraction):
        return format(Decimal(value.numerator) / Decimal(value.denominator), "f")
    return value


def write(folder, filename, records):
    fields = HEADERS[filename]
    with (folder / (filename + ".csv")).open("w", encoding="utf-8", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(fields)
        for row in records:
            writer.writerow([exported(row[k]) for k in fields])


def run(database=Path("data/discounts.db"), real=Path("data/results"),
        test=Path("analysis/TEST_results")):
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        listings = db.execute("SELECT * FROM listings ORDER BY listing_id").fetchall()
        prices = [dict(row) for row in db.execute("SELECT * FROM prices ORDER BY date, listing_id")]

    is_test = detect_test(prices)
    if test.resolve() == real.resolve():
        raise ValueError("Test and production results need separate folders.")
    folder = test if is_test else real
    last = prices[-1]["date"]
    by_listing = defaultdict(dict)
    names = {}
    for row in prices:
        key = row["listing_id"]
        by_listing[key][row["date"]] = row
        if (row["name"] or "").strip():
            names[key] = row["name"]

    daily, summaries = [], []
    for listing in listings:
        key = listing["listing_id"]
        rows = list(daily_rows(key, listing["added_on"], last, by_listing[key]))
        daily.extend(rows)
        summaries.append(listing_summary(listing, rows, names.get(key)))
    categories = [category_summary(c, summaries, last) for c in ("shoes", "clothes", "home_care")]
    overall = dict(first_date=min(item["added_on"] for item in listings), last_date=last,
                   last_updated=max(r["checked_at"] for r in prices),
                   is_test_data=is_test, **coverage(summaries))

    folder.mkdir(parents=True, exist_ok=True)
    for filename, records in (("daily", daily), ("listing_summary", summaries),
                              ("category_summary", categories), ("run_summary", [overall])):
        write(folder, filename, records)
        print(f"{folder / filename}.csv: {len(records)} rows")
    print(f"Recorded checks: {overall['checks_recorded']} of {overall['checks_expected']}")
    print(f"is_test_data={is_test}")


if __name__ == "__main__":
    run()
