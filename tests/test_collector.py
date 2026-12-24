import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import requests

from collector import run
from collector.alfatah import parse


def html(display="Rs.1,200.00", available=True, sale=False):
    variant = dict(id=7, title="42", available=available, price=120000,
                   compare_at_price=150000 if sale else None)
    original = '<span id="variant-compare-price">Rs.1,500.00</span>' if sale else ""
    return f"""
    <h2 class="detail-title">TEST Shoe</h2>
    <button data-type="Size" data-value="42" data-variant="7">42</button>
    <span id="variant-price">{display}</span>{original}
    <script>var data = {{variants_info: {json.dumps([variant])}}};</script>"""


def test_normal_price():
    row = parse(html(), "42")
    assert (row["status"], row["sale_price"], row["original_price"]) == ("ok", "1200.00", "")


def test_sale_price():
    row = parse(html(sale=True), "42")
    assert (row["sale_price"], row["original_price"]) == ("1200.00", "1500.00")


def test_out_of_stock():
    assert parse(html(available=False), "42")["status"] == "out_of_stock"


def test_missing_price():
    assert parse(html(""), "42")["status"] == "parse_error"


def test_instalment():
    assert parse(html("Rs.1,200.00 per month"), "42")["status"] == "parse_error"


def test_wrong_size():
    assert parse(html(), "43")["status"] == "parse_error"


def test_mismatched_price():
    assert parse(html("Rs.900.00"), "42")["status"] == "parse_error"


def test_blocked_page():
    assert parse("<title>CAPTCHA</title>", "42")["status"] == "blocked"
    assert parse("", "42", 403)["status"] == "blocked"


def test_stop_on_block(monkeypatch):
    from io import StringIO
    listings = "listing_id,store,url,variant\n" + "".join(
        f"TEST{i},alfatah,https://alfatah.pk/products/test{i},42\n" for i in range(2))
    monkeypatch.setattr(run, "open", lambda *a, **kw: StringIO(listings), raising=False)
    monkeypatch.setattr("sys.argv", ["collector.run"])
    monkeypatch.setattr(run.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(run.requests, "get", lambda *a, **kw:
                        SimpleNamespace(content=b"<h1>CAPTCHA</h1>", status_code=200))
    rows = []
    monkeypatch.setattr(run, "save", lambda row, checked: rows.append(row))
    run.main()
    assert [row["status"] for row in rows] == ["blocked"]


def simulate(monkeypatch, outcomes):
    events, rows = [], []
    get = Mock(side_effect=outcomes)

    def request(*args, **kwargs):
        events.append("request")
        return get(*args, **kwargs)

    monkeypatch.setattr(run.time, "sleep", events.append)
    monkeypatch.setattr(run.requests, "get", request)
    monkeypatch.setattr(run, "save", lambda row, checked: rows.append(row))
    result = run.collect(dict(listing_id="TEST1", url="https://example.invalid", variant="42"))
    assert events == [5, "request"] * len(rows)
    assert result["status"] == rows[-1]["status"]
    return rows


def test_recover_after_two_errors(monkeypatch):
    reset = requests.ConnectionError()
    reset.__cause__ = ConnectionResetError()
    rows = simulate(monkeypatch, [requests.ConnectTimeout(), reset,
                                  SimpleNamespace(content=html(), status_code=200)])
    assert [row["status"] for row in rows] == ["parse_error", "parse_error", "ok"]
    assert [row["error"] for row in rows[:2]] == ["ConnectTimeout", "ConnectionError"]


def test_retry_limit(monkeypatch):
    rows = simulate(monkeypatch, [requests.ReadTimeout() for _ in range(3)])
    assert [row["error"] for row in rows] == ["ReadTimeout"] * 3


@pytest.mark.parametrize("code,body,status", [
    (403, "", "blocked"), (429, "", "blocked"), (200, "CAPTCHA", "blocked"),
    (503, "CAPTCHA", "blocked"), (404, "", "not_found"),
    (200, html(""), "parse_error"), (200, html(available=False), "out_of_stock"),
])
def test_no_retry_after_response(monkeypatch, code, body, status):
    rows = simulate(monkeypatch, [requests.Timeout(), SimpleNamespace(content=body, status_code=code)])
    assert [row["status"] for row in rows] == ["parse_error", status]


def test_no_retry_for_certificate_error(monkeypatch):
    rows = simulate(monkeypatch, [requests.exceptions.SSLError()])
    assert [row["error"] for row in rows] == ["SSLError"]
