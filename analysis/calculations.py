"""Calendar windows and exact discount comparisons for a single listing."""
from datetime import date, timedelta
from fractions import Fraction
from statistics import median

METHODS = ("", "rolling_")
LIMITS = (5, 10, 20)


def valid_price(row):
    if row.get("status") == "ok" and (row.get("sale_price") or 0) > 0:
        return Fraction(str(row["sale_price"]))
    return None


def discount_status(sale, original):
    if sale is None or (original is not None and original < sale):
        return None
    return int(original is not None and original > sale)


def window(days, minimum):
    values = [value for value in days if value is not None]
    return (median(values) if len(values) >= minimum else None), len(values)


def rise(history):
    recent, _ = window(history[-7:], 5)
    earlier, _ = window(history[-21:-7], 10)
    if recent is None or earlier is None:
        return None
    return int(recent * 10 > earlier * 11)


def classify(row, sale, prefix):
    normal = row[prefix + "normal_price"]
    eligible = row["discounted"] == 1 and normal is not None
    row[prefix + "eligible"] = int(eligible)
    real = (normal - sale) / normal if eligible else None
    row[prefix + "real_pct"] = real
    for limit in LIMITS:
        flag = None
        if eligible:
            flag = int(row["advertised_pct"] - real > Fraction(limit, 100))
        row[f"{prefix}overstated_{limit}"] = flag


def daily_rows(key, first, last, prices):
    """Walk forward only. Each history slot represents one calendar day."""
    history = []
    start = fixed = count = None
    unknown_days = gap = 0
    current = date.fromisoformat(first)
    end = date.fromisoformat(last)
    while current <= end:
        day = current.isoformat()
        source = prices.get(day, {})
        sale = valid_price(source)
        original = source.get("original_price")
        if original is not None:
            original = Fraction(str(original))
        discounted = discount_status(sale, original)
        rolling, rolling_count = window(history[-14:], 10)
        rise_before = advertised = None

        if discounted == 1:
            if start is None:
                start = day
                fixed, count = rolling, rolling_count
                rise_before = rise(history)
            unknown_days = 0
            advertised = (original - sale) / original
        elif discounted == 0:
            start = fixed = count = None
            unknown_days = gap = 0
        elif start is not None:
            unknown_days += 1
            gap = 1
            if unknown_days >= 8:
                fixed = None  # Only a new run can set a new fixed price.

        row = dict(listing_id=key, date=day, status=source.get("status"),
                   sale_price=source.get("sale_price"), original_price=original,
                   discounted=discounted, run_start=start, run_has_gap=gap if start else None,
                   normal_price=fixed, normal_days=count, advertised_pct=advertised,
                   rolling_normal_price=rolling, rolling_normal_days=rolling_count,
                   rise_before=rise_before)
        for prefix in METHODS:
            classify(row, sale, prefix)
        yield row
        history.append(sale)
        current += timedelta(days=1)
