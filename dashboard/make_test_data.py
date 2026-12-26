"""Run python -m dashboard.make_test_data from the project root."""
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from analysis.run import run

OUTPUT = Path(__file__).parent / "TEST_results"


def generate(destination=OUTPUT):
    # Agent 3 calculates every verdict. Even the non-test path is disposable.
    start = date(2026, 1, 1)
    with TemporaryDirectory() as folder:
        db = Path(folder) / "TEST.db"
        with closing(sqlite3.connect(db)) as con:
            con.executescript("""
                CREATE TABLE listings(listing_id,store,category,url,variant,pack_qty,pack_unit,added_on);
                CREATE TABLE prices(listing_id,date,checked_at,name,seller,sale_price,original_price,status);
            """)
            groups = [("shoes", "Trainers", 1000, 18), ("clothes", "Shirt", 4000, 12),
                      ("home_care", "Soap", 600, 6)]
            for category, label, base, higher in groups:
                for i in range(36):
                    key = f"TEST-{category}-{i:02}"
                    store = "TEST Market" if i < 30 else "TEST Corner"
                    con.execute("INSERT INTO listings VALUES (?,?,?,?,NULL,NULL,NULL,?)",
                                (key, store, category, f"https://example.invalid/{key}", str(start)))
                    for n in range(34):
                        if i == 32 and 17 <= n < 25:
                            continue
                        day = str(start + timedelta(days=n))
                        status = "ok"
                        sale, original = base, None
                        if n >= 14 or i == 33:
                            sale = base * 4 // 5
                            original = base * 2 if i < higher else base
                        if i == 34 and n == 20:
                            sale, original = base, None
                        if i == 35 or (i == 31 and n == 18):
                            sale, original, status = None, None, "out_of_stock"
                        con.execute("INSERT INTO prices VALUES (?,?,?,?,NULL,?,?,?)",
                                    (key, day, day + "T12:00:00+05:00", f"TEST {label} {i:02}",
                                     sale, original, status))
            con.commit()
        run(db, Path(folder) / "unused", destination)


if __name__ == "__main__":
    generate()
