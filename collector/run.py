"""Run from the project root with python -m collector.run --limit 5."""
import argparse
import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
import time

import requests

from .alfatah import failure, parse

KARACHI = timezone(timedelta(hours=5))
FIELDS = "listing_id checked_at name seller sale_price original_price status error".split()


def save(row, checked):
    path = Path("data/raw") / f"{checked.date()}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        if stream.tell() == 0:
            writer.writeheader()
        writer.writerow(row)


def temporary(exc):
    if exc.response is not None:
        return False
    if isinstance(exc, requests.Timeout):
        return True
    if type(exc) is not requests.ConnectionError:
        return False
    # Requests can wrap a socket reset in another network exception.
    cause = exc
    while cause is not None:
        if isinstance(cause, (ConnectionResetError, TimeoutError)):
            return True
        cause = cause.__cause__ or cause.__context__
    return False


def collect(item):
    """Save every attempt and return the final result for this listing."""
    for attempt in range(3):
        time.sleep(5)
        retry = False
        try:
            response = requests.get(
                item["url"], timeout=30, allow_redirects=False,
                headers={"User-Agent": "DiscountCheck/1.0 (student shoe price research)"})
        except requests.RequestException as exc:
            # Retry only known temporary failures without an HTTP response.
            retry = temporary(exc)
            result = failure(type(exc).__name__)
            if exc.response is not None and exc.response.status_code in (401, 403, 429):
                result = failure(f"HTTP {exc.response.status_code}", "blocked")
        else:
            result = parse(response.content, item["variant"], response.status_code)
        checked = datetime.now(KARACHI).replace(microsecond=0)
        save(dict(result, listing_id=item["listing_id"], checked_at=checked.isoformat()), checked)
        if not retry or attempt == 2:
            return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    with open("data/listings.csv", encoding="utf-8-sig", newline="") as stream:
        listings = list(csv.DictReader(stream))[:args.limit]

    total = ok = 0
    for item in listings:
        url = item["url"]
        if item["store"] != "alfatah" or not re.fullmatch(
                r"https://alfatah\.pk/products/[a-zA-Z0-9_-]+", url):
            raise ValueError("Unsupported store or URL for " + item["listing_id"])
        result = collect(item)
        total += 1
        ok += result["status"] == "ok"
        print(item["listing_id"], result["status"], result.get("error", ""), flush=True)
        if result["status"] == "blocked":
            break
    print(f"total={total} ok={ok} failed={total - ok}")


if __name__ == "__main__":
    main()
