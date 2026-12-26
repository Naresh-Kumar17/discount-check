"""Dashboard behaviour with isolated CSV files and the Streamlit test runner."""
import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from dashboard import views
from dashboard.make_test_data import generate


@pytest.fixture(scope="module")
def demo(tmp_path_factory):
    folder = tmp_path_factory.mktemp("TEST")
    generate(folder)
    return folder


def test_unknown_and_small_groups():
    assert views.rate(0, 0) == views.rate(20, 29) == "Not enough data"
    assert views.rate(0, 30) == "0%"
    assert "No comparison" in views.headline({"shoes": (1, 30), "clothes": (29, 29)})


def test_exact_tie_and_rounding():
    assert "tie for" in views.headline({"shoes": (15, 30), "clothes": (30, 60)})
    assert "Shoes had" in views.headline({"shoes": (15, 30), "clothes": (100, 201)})


def test_filters():
    items = pd.DataFrame(dict(category=["shoes"]*4 + ["clothes"], store=list("abbab"),
                              latest_sale_price=[999, 1000, 3000, 3001, None],
                              is_overstated=[None, 1, 0, None, 1]))
    for band, expected in zip(views.BANDS[1:], [[0], [1, 2], [3], [4]]):
        assert list(views.filter_items(items, band=band).index) == expected
    assert list(views.filter_items(items, "shoes", "b").index) == [1, 2]
    assert views.counts(items, None, "shoes") == (1, 2)
    assert views.filter_items(items, "clothes", "a").empty


def test_chart_gaps_and_run_boundaries(demo):
    rows = views.load(demo, True)["daily"]
    rows = rows[rows.listing_id == "TEST-shoes-32"]
    sale, original, fixed = views.history_chart(rows).data[:3]
    for trace in (sale, original, fixed):
        assert not trace.connectgaps
        assert trace.y[16] and trace.y[17:25] == (None,) * 8
    assert sale.y[25] and fixed.y[25] is None
    rows = rows.iloc[14:17].copy()
    rows.loc[rows.index[-1], "run_start"] = "2026-01-17"
    lines = views.history_chart(rows).data
    assert lines[2].y[-1] is None and lines[3].y[0] is None
    assert list(views.history_chart(rows).layout.xaxis.tickvals) == rows.date.tolist()


def test_mode_mismatch(demo):
    with pytest.raises(ValueError, match="inconsistent"):
        views.load(demo, False)


def app(monkeypatch, test):
    monkeypatch.setattr(sys, "argv", ["app.py", "--test"] if test else ["app.py"])
    path = Path(__file__).resolve().parents[1] / "dashboard" / "app.py"
    return AppTest.from_file(path, default_timeout=30).run()


@pytest.mark.parametrize("test", [True, False])
def test_pages_and_banner(monkeypatch, demo, test):
    load = views.load
    def fixture_data(folder, mode):
        data = load(demo, True)
        if not mode:
            data["run_summary"]["is_test_data"] = 0
        return data
    monkeypatch.setattr(views, "load", fixture_data)
    ui = app(monkeypatch, test)
    for page in ui.radio[0].options:
        ui.radio[0].set_value(page).run()
        assert not ui.exception
        assert [e.value for e in ui.error] == (["TEST DATA. Not real prices."] if test else [])


def test_missing_and_empty_files(monkeypatch, tmp_path):
    load = views.load
    monkeypatch.setattr(views, "load", lambda folder, mode: load(tmp_path, mode))
    for filename in (None, "daily.csv"):
        if filename:
            (tmp_path / filename).touch()
        ui = app(monkeypatch, False)
        for page in ui.radio[0].options:
            ui.radio[0].set_value(page).run()
            assert not ui.exception
            assert ui.info[0].value == "No results yet. Run the analysis first."
