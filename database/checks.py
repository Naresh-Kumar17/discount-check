"""Checks on individual attempts and selected daily records."""
from datetime import timedelta

VARIANT_ERRORS = {
    "size not confirmed",
    "size label or ID missing",
    "variant data missing or ambiguous",
    "invalid variant data",
    "expected a variant list",
    "variant mismatch",
}
CODES = ("missing_day", "price_zero_or_negative", "original_below_sale",
         "price_jump_over_60pct", "name_changed", "variant_missing")
DAY = timedelta(days=1)


def attempt_issues(row):
    sale, original = row["sale_price"], row["original_price"]
    if sale is not None and sale <= 0:
        yield "price_zero_or_negative", f"sale_price={sale}"
    if original is not None and sale is not None and original < sale:
        yield "original_below_sale", f"original_price={original}, sale_price={sale}"
    if row["status"] == "parse_error" and row["error"] in VARIANT_ERRORS:
        yield "variant_missing", row["error"]


def usable_price(row):
    if row and row["status"] in ("ok", "out_of_stock"):
        amount = row["sale_price"]
        if amount is not None and amount > 0:
            return amount
    return None


def history_issues(listings, daily, end):
    for key, listing in listings.items():
        start = listing["added_on"]
        last_name = None
        for offset in range((end - start).days + 1):
            day = start + DAY * offset
            current = daily.get((key, day))
            if current is None:
                if day > start:
                    yield day, key, "missing_day", "No raw attempt"
                continue

            name = current["name"]
            if name:
                if last_name and name != last_name:
                    yield day, key, "name_changed", f"{last_name} -> {name}"
                last_name = name

            before = usable_price(daily.get((key, day - DAY)))
            now = usable_price(current)
            # Compare without rounding percentages. Exactly 60% is allowed.
            if before and now and abs(now - before) * 100 > before * 60:
                yield day, key, "price_jump_over_60pct", f"{before} -> {now}"
