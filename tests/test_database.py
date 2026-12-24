"""Offline tests. Production data is never used here."""
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest

from database.build import build


@pytest.fixture
def folder(tmp_path):
    source = Path(__file__).parent / "fixtures"
    shutil.copyfile(source / "TEST_listings.csv", tmp_path / "listings.csv")
    raw = tmp_path / "raw"
    raw.mkdir()
    for path in source.glob("TEST_raw_*.csv"):
        shutil.copyfile(path, raw / path.name.removeprefix("TEST_raw_"))
    return tmp_path


def query(path, sql):
    with closing(sqlite3.connect(path)) as db:
        return db.execute(sql).fetchall()


def append(folder, day, row):
    with (folder / "raw" / f"2026-01-{day}.csv").open("a", encoding="utf-8") as stream:
        stream.write(row + "\n")


def test_latest_ok_and_latest_failure(folder, capsys):
    path = build(folder)
    assert query(path, "SELECT checked_at, sale_price, status FROM prices "
                       "WHERE listing_id='TEST1' AND date='2026-01-01'") == [
        ("2026-01-01T10:00:00+05:00", 100, "ok")]
    assert query(path, "SELECT status FROM prices WHERE listing_id='TEST2' "
                       "AND date='2026-01-02'") == [("out_of_stock",)]
    output = capsys.readouterr().out
    assert "Raw rows read: 11" in output
    assert "Daily rows stored: 6" in output
    assert "Attempts not selected: 5" in output
    assert "ok=3, out_of_stock=2, not_found=0, blocked=0, parse_error=1" in output
    assert "Unique issues: 9" in output


def test_tie_uses_last_line_and_preserves_ok_priority(folder):
    for price, status in [(111, "ok"), (112, "ok"), ("", "blocked")]:
        append(folder, "01", f"TEST1,2026-01-01T10:00:00+05:00,TEST A,,{price},,{status},")
    assert query(build(folder), "SELECT sale_price FROM prices WHERE listing_id='TEST1' "
                                "AND date='2026-01-01'") == [(112,)]


def test_missing_days_exclude_added_on_and_failed_attempts(folder):
    assert query(build(folder), "SELECT date, listing_id FROM issues WHERE issue='missing_day' "
                                "ORDER BY date, listing_id") == [
        ("2026-01-03", "TEST1"), ("2026-01-03", "TEST2"), ("2026-01-04", "TEST2")]


def test_identical_retry_issues_once(folder):
    path = build(folder)
    assert query(path, "SELECT * FROM issues WHERE issue='variant_missing'") == [
        ("2026-01-02", "TEST2", "variant_missing", "size not confirmed")]


def test_variant_messages_and_network_errors(folder):
    messages = ["size not confirmed", "size label or ID missing",
                "variant data missing or ambiguous", "invalid variant data",
                "expected a variant list", "variant mismatch"]
    for reason in messages + ["ReadTimeout", "ConnectionError", "cannot confirm size price",
                              "stock not confirmed", "ConnectTimeout"]:
        append(folder, "02", f"TEST2,2026-01-02T07:00:00+05:00,,,,,parse_error,{reason}")
    assert query(build(folder), "SELECT detail FROM issues WHERE issue='variant_missing' "
                                "ORDER BY detail") == [(m,) for m in sorted(messages)]


def test_bad_prices_on_losing_and_winning_attempts(folder):
    append(folder, "04", "TEST3,2026-01-04T10:00:00+05:00,TEST C,,-1,,parse_error,TEST bad")
    path = build(folder)
    assert query(path, "SELECT listing_id, detail FROM issues WHERE issue='price_zero_or_negative' "
                       "ORDER BY listing_id") == [("TEST1", "sale_price=0"), ("TEST3", "sale_price=-1")]
    assert query(path, "SELECT sale_price FROM prices WHERE listing_id='TEST3'") == [(-1,)]


def test_multiple_issues_and_name_change(folder):
    assert query(build(folder), "SELECT issue FROM issues WHERE listing_id='TEST1' "
                                "AND date='2026-01-02' ORDER BY issue") == [
        ("name_changed",), ("original_below_sale",), ("price_jump_over_60pct",)]


def test_name_skips_unknown_and_remembers_previous(folder):
    (folder / "raw" / "2026-01-03.csv").write_text(
        "listing_id,checked_at,name,seller,sale_price,original_price,status,error\n"
        "TEST1,2026-01-03T08:00:00+05:00,,,,,blocked,HTTP 403\n", encoding="utf-8")
    append(folder, "04", "TEST1,2026-01-04T11:00:00+05:00,TEST NEW,,10,,ok,")
    assert query(build(folder), "SELECT detail FROM issues WHERE issue='name_changed' "
                                "ORDER BY date") == [("TEST A -> TEST A2",), ("TEST A2 -> TEST NEW",)]


def test_jump_in_both_directions_and_no_jump_over_gap(folder):
    assert query(build(folder), "SELECT listing_id, date, detail FROM issues "
                                "WHERE issue='price_jump_over_60pct' ORDER BY listing_id") == [
        ("TEST1", "2026-01-02", "100 -> 161"), ("TEST2", "2026-01-02", "100 -> 39")]


@pytest.mark.parametrize("before,after", [
    ("100,,ok", "160,,ok"), ("100,,ok", "40,,ok"),
    ("100,,ok", "161,,out_of_stock"), ("100,,out_of_stock", "39,,ok"),
    ("100,,blocked", "200,,ok"), ("100,,ok", "10,,parse_error"),
    ("0,,out_of_stock", "100,,ok"), ("100,,ok", "-1,,out_of_stock"),
    (",,out_of_stock", "200,,ok"), ("100,,ok", ",,out_of_stock"),
])
def test_jump_eligibility(folder, before, after):
    for day, entry in [("01", before), ("02", after)]:
        path = folder / "raw" / f"2026-01-{day}.csv"
        header = path.read_text().splitlines()[0]
        path.write_text(f"{header}\nTEST1,2026-01-{day}T12:00:00+05:00,TEST A,,{entry},\n")
    jumps = query(build(folder), "SELECT date FROM issues WHERE issue='price_jump_over_60pct'")
    expected = after in ("161,,out_of_stock", "39,,ok")
    assert jumps == ([("2026-01-02",)] if expected else [])


@pytest.mark.parametrize("bad", [
    "TESTunknown,2026-01-04T11:00:00+05:00,,,,,blocked,HTTP 403",
    "TEST1,2026-01-04T11:00:00+05:00,TEST A,,bad,,ok,",
    "TEST1,2026-01-05T11:00:00+05:00,TEST A,,100,,ok,",
    "TEST1,invalid,TEST A,,100,,ok,",
    "TEST1,2026-01-04T11:00:00+05:00,TEST A,,,,ok,",
])
def test_invalid_input_keeps_previous_database(folder, bad):
    path = build(folder)
    previous = path.read_bytes()
    append(folder, "04", bad)
    with pytest.raises(ValueError, match=r"2026-01-04\.csv:5:"):
        build(folder)
    assert path.read_bytes() == previous


def test_repeatable_build_no_duplicate_days_and_no_input_changes(folder):
    originals = {p: p.read_bytes() for p in folder.rglob("*.csv")}
    path = build(folder)
    first = path.read_bytes()
    assert build(folder).read_bytes() == first
    assert originals == {p: p.read_bytes() for p in folder.rglob("*.csv")}
    assert not query(path, "SELECT listing_id,date FROM prices GROUP BY listing_id,date "
                           "HAVING count(*) > 1")
    assert query(path, "SELECT count(*) FROM listings") == [(3,)]
    assert not query(path, "SELECT * FROM listings WHERE listing_id NOT LIKE 'TEST%'")
