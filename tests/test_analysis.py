"""Hand-worked TEST cases. No production database or result files are used."""
import csv
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path

import pytest

from analysis.calculations import daily_rows
from analysis.summaries import listing_summary, category_summary
from analysis.run import run


def day(n):
    return (date(2026, 1, 1) + timedelta(days=n)).isoformat()


def price(sale, original=None, status="ok"):
    return dict(sale_price=sale, original_price=original, status=status, name="TEST Shoe")


def history(items):
    prices = {day(i): p for i, p in enumerate(items) if p}
    return list(daily_rows("TEST1", day(0), day(len(items) - 1), prices))


REGULAR = price(1000)
SALE = price(800, 1000)
LISTING = dict(listing_id="TEST1", category="shoes", added_on=day(0),
               store="TESTshop", url="https://example.invalid/TEST1")


def summary(rows):
    return listing_summary(LISTING, rows, "TEST Shoe")


@pytest.mark.parametrize("normal,original,sale,ad,real,flag", [
    (2000, 3000, 1800, 40, 10, 1),
    (2500, 2500, 2000, 20, 20, 0),
    (1500, 2000, 1500, 25, 0, 1),
])
def test_prd_examples(normal, original, sale, ad, real, flag):
    row = history([price(normal)] * 14 + [price(sale, original)])[-1]
    assert row["advertised_pct"] == F(ad, 100)
    for prefix in ("", "rolling_"):
        assert row[prefix + "real_pct"] == F(real, 100)
        assert row[prefix + "overstated_10"] == flag


def test_genuine_twenty_day_sale():
    rows = history([REGULAR] * 14 + [SALE] * 20)
    assert [r["normal_price"] for r in rows[14:]] == [1000] * 20
    assert [r["rolling_normal_price"] for r in rows[14:]] == [1000]*7 + [900] + [800]*12
    result = summary(rows)
    assert result["eligible_days"] == result["rolling_eligible_days"] == 20
    assert result["overstated_days_10"] == 0
    assert result["rolling_overstated_days_10"] == 12
    assert result["rolling_overstated_days_5"] == 13
    assert result["overstated_days_20"] == result["rolling_overstated_days_20"] == 0
    assert result["is_overstated"] == 0 and result["rolling_is_overstated"] == 1


@pytest.mark.parametrize("gap,count,verdict", [(7, 3, 0), (8, 2, None)])
def test_prd_gap(gap, count, verdict):
    rows = history([REGULAR]*14 + [SALE]*2 + [None]*gap + [SALE])
    assert rows[-1]["run_start"] == day(14)
    assert rows[-1]["run_has_gap"] == 1 and rows[15]["run_has_gap"] == 0
    assert summary(rows)["eligible_days"] == count
    assert summary(rows)["is_overstated"] == verdict
    assert rows[-1]["normal_price"] == (1000 if gap == 7 else None)


def test_unknown_original_still_in_median_and_new_run():
    rows = history([REGULAR]*14 + [SALE] + [price(900, 700)]*8 + [SALE, REGULAR, SALE])
    assert rows[15]["discounted"] is None and rows[15]["run_start"] == day(14)
    assert rows[22]["normal_price"] is None and rows[23]["eligible"] == 0
    assert rows[23]["rolling_normal_price"] == 900
    assert rows[24]["discounted"] == 0 and rows[24]["run_start"] is None
    assert rows[25]["run_start"] == day(25) and rows[25]["normal_price"] == 900


def test_separate_short_gaps_and_price_changes():
    rows = history([REGULAR]*14 + [SALE] + [None]*5 + [price(700, 1200)]
                   + [price(100, status="out_of_stock")]*5 + [SALE, price(800, 800)])
    assert rows[-2]["normal_price"] == 1000 and rows[-2]["run_start"] == day(14)
    assert rows[-1]["run_start"] is None


@pytest.mark.parametrize("count", [9, 10, 14])
def test_calendar_window_no_future_leak(count):
    rows = history([price(10)]*10 + [REGULAR]*count + [None]*(14-count) + [SALE]*20)
    assert rows[-1]["normal_days"] == count
    assert rows[-1]["normal_price"] == (1000 if count >= 10 else None)
    assert rows[-20]["rolling_normal_days"] == count


@pytest.mark.parametrize("limit", [5, 10, 20])
def test_exact_threshold(limit):
    row = history([price(100)]*10 + [price(100, F(10000, 100-limit))])[-1]
    assert row[f"overstated_{limit}"] == 0


def test_negative_real_and_half_not_majority():
    rows = history([REGULAR]*14 + [price(1100, 1500)]*2 + [SALE]*2)
    assert rows[-4]["real_pct"] == F(-1, 10)
    assert summary(rows)["is_overstated"] == 0


@pytest.mark.parametrize("recent,expected", [(1100, 0), (1101, 1)])
def test_rise_windows(recent, expected):
    rows = history([REGULAR]*10 + [None]*4 + [price(recent)]*5 + [None]*2 + [SALE]*2)
    assert rows[-2]["rise_before"] == expected
    assert rows[-1]["rise_before"] is None
    assert summary(rows)["has_rise_before"] == expected


def test_always_on_sale_and_independent_denominators():
    items = [summary(history([SALE]*20)), summary(history([REGULAR]*14 + [SALE]*2))]
    assert items[0]["always_on_sale"] == 1
    assert items[0]["eligible_days"] == 0 and items[0]["rolling_eligible_days"] == 10
    cat = category_summary("shoes", items, day(19))
    assert cat["listings_eligible"] == 0 and cat["overstated_rate"] is None
    assert cat["rolling_listings_eligible"] == 1 and cat["rolling_overstated_rate"] == 1
    assert cat["rise_before_checked"] == 0


def test_latest_coverage_and_unknowns():
    rows = history([SALE, None, price(0), price(12, status="out_of_stock"),
                    price(None, status="parse_error")])
    result = summary(rows)
    assert result["latest_sale_price"] == 800 and result["latest_price_date"] == day(0)
    assert result["valid_price_days"] == 1 and result["always_on_sale"] is None
    assert result["days_recorded"] == 3 and result["expected_days"] == 5
    assert result["has_rise_before"] is None
    assert summary(history([SALE]*13 + [price(800, 700)]))["always_on_sale"] is None


def sample(folder, names):
    path = folder / "TEST.db"
    with closing(sqlite3.connect(path)) as db:
        db.executescript("""
        CREATE TABLE listings(listing_id, store, category, url, variant, pack_qty, pack_unit, added_on);
        INSERT INTO listings VALUES ('TEST1','TESTshop','shoes','https://example.invalid','41',NULL,NULL,'2026-01-01');
        CREATE TABLE prices(listing_id,date,checked_at,name,seller,sale_price,original_price,status);
        """)
        for i, name in enumerate(names):
            db.execute("INSERT INTO prices VALUES ('TEST1',?,?,?,NULL,800,1000,'ok')",
                       (day(i), day(i) + "T09:00:00+05:00", name))
        db.commit()
    return path


@pytest.mark.parametrize("names", [[], [None, " "], ["TEST Shoe", "Shoe"]])
def test_reject_unidentified_or_mixed_before_writing(tmp_path, names):
    path = sample(tmp_path, names)
    with pytest.raises(ValueError):
        run(path, tmp_path / "results", tmp_path / "TEST_results")
    assert not list(tmp_path.rglob("*.csv"))


@pytest.mark.parametrize("name,flag", [(" TEST Shoe", "1"), ("test Shoe", "0")])
def test_four_files_and_separation(tmp_path, name, flag):
    db = sample(tmp_path, [name, None])
    original = db.read_bytes()
    real, test = tmp_path / "results", tmp_path / "TEST_results"
    run(db, real, test)
    assert db.read_bytes() == original
    output, other = (test, real) if flag == "1" else (real, test)
    assert not other.exists()
    doc = Path("data_contracts.md").read_text(encoding="utf-8")
    assert len(list(output.glob("*.csv"))) == 4
    for filename, count in [("daily", 2), ("listing_summary", 1), ("category_summary", 3),
                            ("run_summary", 1)]:
        with (output / (filename + ".csv")).open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            assert ",".join(reader.fieldnames) == doc.split("### " + filename + ".csv")[1].split("```csv\n")[1].splitlines()[0]
            records = list(reader)
            assert len(records) == count
            if filename == "run_summary":
                assert records[0]["is_test_data"] == flag
                assert records[0]["coverage_rate"] == "1"
                assert records[0]["last_updated"] == day(1) + "T09:00:00+05:00"
            if filename == "daily":
                assert records[0]["overstated_10"] == ""
