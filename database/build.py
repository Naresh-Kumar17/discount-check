"""Rebuild from the project root with python -m database.build."""
import csv
import math
import re
import sqlite3
from collections import Counter
from contextlib import closing
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile

from .checks import CODES, attempt_issues, history_issues

LISTINGS = "listing_id store category url variant pack_qty pack_unit added_on".split()
RAW = "listing_id checked_at name seller sale_price original_price status error".split()
STATUSES = ("ok", "out_of_stock", "not_found", "blocked", "parse_error")
SCHEMA = """
CREATE TABLE listings (
    listing_id TEXT PRIMARY KEY, store TEXT, category TEXT, url TEXT,
    variant TEXT, pack_qty NUMERIC, pack_unit TEXT, added_on TEXT
);
CREATE TABLE prices (
    listing_id TEXT REFERENCES listings, date TEXT, checked_at TEXT,
    name TEXT, seller TEXT, sale_price NUMERIC, original_price NUMERIC,
    status TEXT, PRIMARY KEY (listing_id, date)
);
CREATE TABLE issues (
    date TEXT, listing_id TEXT REFERENCES listings, issue TEXT, detail TEXT,
    UNIQUE(date, listing_id, issue, detail)
);
"""


def rows(path, header):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        try:
            if next(reader, None) != header:
                raise ValueError(f"{path}:1: unexpected CSV header")
            for values in reader:
                if len(values) != len(header):
                    raise ValueError(f"{path}:{reader.line_num}: wrong number of columns")
                yield reader.line_num, dict(zip(header, values))
        except csv.Error as exc:
            raise ValueError(f"{path}:{reader.line_num}: {exc}") from exc


def number(value):
    if value == "":
        return None
    if not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", value) or not math.isfinite(float(value)):
        raise ValueError(f"invalid number {value!r}")
    return Decimal(value)


def calendar_date(value):
    day = date.fromisoformat(value)
    if day.isoformat() != value:
        raise ValueError(f"expected YYYY-MM-DD, got {value!r}")
    return day


def read_listings(path):
    listings = {}
    for line, row in rows(path, LISTINGS):
        try:
            key = row["listing_id"]
            if not all(row[k].strip() for k in ("listing_id", "store", "url")):
                raise ValueError("missing listing ID, store or URL")
            if key in listings:
                raise ValueError(f"duplicate listing {key}")
            if row["category"] not in ("shoes", "clothes", "home_care"):
                raise ValueError("unknown category")
            row["added_on"] = calendar_date(row["added_on"])
            row["pack_qty"] = number(row["pack_qty"])
            listings[key] = row
        except ValueError as exc:
            raise ValueError(f"{path}:{line}: {exc}") from exc
    return listings


def validate_attempt(row, listings, day):
    key = row["listing_id"]
    if key not in listings:
        raise ValueError(f"unknown listing {key}")
    if day < listings[key]["added_on"]:
        raise ValueError(f"{key} predates added_on")
    stamp = datetime.fromisoformat(row["checked_at"])
    if stamp.utcoffset() != timedelta(hours=5) or stamp.date() != day:
        raise ValueError("checked_at must match filename date and +05:00")
    if row["status"] not in STATUSES:
        raise ValueError(f"unknown status {row['status']!r}")
    for field in ("sale_price", "original_price"):
        row[field] = number(row[field])
    if row["status"] == "ok" and row["sale_price"] is None:
        raise ValueError("ok row has no sale_price")
    return stamp


def select_daily(files, listings):
    daily, ranks, issues = {}, {}, set()
    count = 0
    for path in files:
        try:
            day = calendar_date(path.stem)
        except ValueError as exc:
            raise ValueError(f"{path}: invalid raw filename") from exc
        for line, row in rows(path, RAW):
            try:
                stamp = validate_attempt(row, listings, day)
            except ValueError as exc:
                raise ValueError(f"{path}:{line}: {exc}") from exc
            count += 1
            key = row["listing_id"]
            for code, detail in attempt_issues(row):
                issues.add((day, key, code, detail))
            # Prefer ok, then the latest time, then the last line in the CSV.
            rank = (row["status"] == "ok", stamp, line)
            pair = (key, day)
            if pair not in ranks or rank > ranks[pair]:
                daily[pair] = row
                ranks[pair] = rank
    if files:
        issues.update(history_issues(listings, daily, calendar_date(files[-1].stem)))
    return daily, issues, count


def sql_values(values):
    # SQLite NUMERIC columns accept decimal text. Empty CSV fields mean unknown.
    return tuple(None if v is None or v == "" else str(v) for v in values)


def write_database(target, listings, daily, issues):
    # Build beside the target so a failed build leaves the previous file intact.
    with NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) as temp:
        path = Path(temp.name)
    try:
        with closing(sqlite3.connect(path)) as db:
            db.execute("PRAGMA foreign_keys=ON")
            db.executescript(SCHEMA)
            for key in sorted(listings):
                db.execute("INSERT INTO listings VALUES (?,?,?,?,?,?,?,?)",
                           sql_values(listings[key][k] for k in LISTINGS))
            for (key, day), row in sorted(daily.items()):
                values = (key, day, row["checked_at"], row["name"], row["seller"],
                          row["sale_price"], row["original_price"], row["status"])
                db.execute("INSERT INTO prices VALUES (?,?,?,?,?,?,?,?)", sql_values(values))
            db.executemany("INSERT INTO issues VALUES (?,?,?,?)",
                           (sql_values(issue) for issue in sorted(issues)))
            db.commit()
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("SQLite integrity check failed")
        path.replace(target)
    finally:
        path.unlink(missing_ok=True)


def build(folder=Path("data")):
    listings = read_listings(folder / "listings.csv")
    raw = folder / "raw"
    if not raw.is_dir():
        raise FileNotFoundError(raw)
    daily, issues, count = select_daily(sorted(raw.glob("*.csv")), listings)
    target = folder / "discounts.db"
    write_database(target, listings, daily, issues)
    statuses = Counter(row["status"] for row in daily.values())
    codes = Counter(issue[2] for issue in issues)
    affected = {(key, day) for day, key, _, _ in issues}
    print(f"Listings: {len(listings)}")
    print(f"Raw rows read: {count}")
    print(f"Daily rows stored: {len(daily)}")
    print(f"Attempts not selected: {count - len(daily)}")
    print("Daily rows by status:", ", ".join(f"{s}={statuses[s]}" for s in STATUSES))
    print(f"Flagged listing-days with a row: {len(affected.intersection(daily))}")
    print(f"Missing listing-days: {codes['missing_day']}")
    print(f"Unique issues: {len(issues)}")
    for code in CODES:
        print(f"  {code}={codes[code]}")
    return target


if __name__ == "__main__":
    build()
