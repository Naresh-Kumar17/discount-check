"""Read one Al-Fatah size from public product HTML."""
import json
import re
from decimal import Decimal

from bs4 import BeautifulSoup


def failure(reason, status="parse_error"):
    return {"status": status, "error": reason}


def price(tag, amount):
    # The page displays rupees. Its embedded variant uses hundredths.
    if not tag or type(amount) is not int or amount <= 0:
        return ""
    match = re.fullmatch(r"Rs\.\s*(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d{2}))?",
                         tag.get_text(" ", strip=True))
    if not match:
        return ""
    displayed = Decimal(match[1].replace(",", "") + "." + (match[2] or "00"))
    return format(displayed, "f") if displayed * 100 == amount else ""


def parse(html, size, code=200):
    page = BeautifulSoup(html, "html.parser")
    message = page.get_text(" ", strip=True).lower()
    if (code in (401, 403, 429) or 300 <= code < 400
            or page.select_one('iframe[src*="captcha"], #challenge-form, .g-recaptcha')
            or any(t in message for t in ("captcha", "access denied", "just a moment",
                                          "verify you are human", "request blocked"))):
        return failure(f"HTTP {code} or access challenge", "blocked")
    if code == 404:
        return failure("HTTP 404", "not_found")
    if code != 200:
        return failure(f"HTTP {code}")

    buttons = page.find_all("button", attrs={"data-type": "Size", "data-value": size})
    if not size or size == "Default Title" or len(buttons) != 1:
        return failure("size not confirmed")
    button = buttons[0]
    if not button.get("data-variant") or button.get_text(strip=True) != size:
        return failure("size label or ID missing")

    # Read only the JSON array. Never execute page scripts.
    scripts = page.find_all("script", string=re.compile(r"\bvariants_info\s*:"))
    if len(scripts) != 1:
        return failure("variant data missing or ambiguous")
    data = re.split(r"\bvariants_info\s*:\s*", scripts[0].string, maxsplit=1)[1]
    try:
        variants, _ = json.JSONDecoder().raw_decode(data)
    except json.JSONDecodeError:
        return failure("invalid variant data")
    if not isinstance(variants, list):
        return failure("expected a variant list")
    matches = [v for v in variants if isinstance(v, dict)
               and str(v.get("id")) == button["data-variant"] and v.get("title") == size]
    if len(matches) != 1:
        return failure("variant mismatch")
    variant = matches[0]
    title = page.select_one(".detail-title")
    if not title or not title.get_text(strip=True):
        return failure("missing product name")
    result = {"name": title.get_text(" ", strip=True)}
    if variant.get("available") is False:
        return dict(result, status="out_of_stock")
    if variant.get("available") is not True or button.has_attr("disabled"):
        return failure("stock not confirmed")
    sale = price(page.select_one("#variant-price"), variant.get("price"))
    if not sale:
        return failure("cannot confirm size price")
    original = price(page.select_one("#variant-compare-price"), variant.get("compare_at_price"))
    return dict(result, sale_price=sale, original_price=original, status="ok")
