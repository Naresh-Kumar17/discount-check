"""Summaries keep the count behind each rate."""
from fractions import Fraction

from .calculations import LIMITS, METHODS, valid_price


def coverage(items):
    recorded = sum(item["days_recorded"] for item in items)
    expected = sum(item["expected_days"] for item in items)
    return dict(checks_recorded=recorded, checks_expected=expected,
                coverage_rate=Fraction(recorded, expected) if expected else None)


def always_on_sale(valid):
    if len(valid) < 14:
        return None
    flags = [r["discounted"] for r in valid]
    if 0 in flags:
        return 0
    return None if None in flags else 1


def listing_summary(listing, rows, name):
    valid = [r for r in rows if valid_price(r) is not None]
    latest = valid[-1] if valid else {}
    rises = [r["rise_before"] for r in rows if r["rise_before"] is not None]
    result = {k: listing[k] for k in ("listing_id", "store", "category", "url", "added_on")}
    result.update(name=name, latest_sale_price=latest.get("sale_price"),
                  latest_price_date=latest.get("date"), expected_days=len(rows),
                  days_recorded=sum(r["status"] in ("ok", "out_of_stock") for r in rows),
                  valid_price_days=len(valid), discounted_days=sum(r["discounted"] == 1 for r in rows),
                  always_on_sale=always_on_sale(valid), has_rise_before=max(rises, default=None))
    for prefix in METHODS:
        eligible = sum(r[prefix + "eligible"] for r in rows)
        result[prefix + "eligible_days"] = eligible
        for limit in LIMITS:
            count = sum(r[f"{prefix}overstated_{limit}"] == 1 for r in rows)
            result[f"{prefix}overstated_days_{limit}"] = count
            suffix = "" if limit == 10 else f"_{limit}"
            result[prefix + "is_overstated" + suffix] = (
                int(2 * count > eligible) if eligible >= 3 else None)
    return result


def category_summary(category, listings, last):
    items = [item for item in listings if item["category"] == category]
    result = dict(category=category, listings_total=len(items),
                  first_date=min((i["added_on"] for i in items), default=None),
                  last_date=last if items else None, **coverage(items))
    for field, label in (("always_on_sale", "always_on_sale"), ("has_rise_before", "rise_before")):
        known = [item[field] for item in items if item[field] is not None]
        result[label + "_count"] = sum(known)
        result[label + "_checked"] = len(known)
    for prefix in METHODS:
        eligible = [item for item in items if item[prefix + "eligible_days"] >= 3]
        result[prefix + "listings_eligible"] = len(eligible)
        for limit in LIMITS:
            suffix = "" if limit == 10 else f"_{limit}"
            count = sum(item[prefix + "is_overstated" + suffix] for item in eligible)
            result[prefix + "listings_overstated" + suffix] = count
            result[prefix + "overstated_rate" + suffix] = (
                Fraction(count, len(eligible)) if eligible else None)
    return result
