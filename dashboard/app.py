"""Streamlit reads saved CSVs only. Pass --test to view the separate demo."""
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.views import BANDS, LABELS, MINIMUM, TEAL, counts, filter_items, headline, history_chart, load, rate

HERE = Path(__file__).resolve().parent
PAGES = ["Overview", "Listings", "Price history", "Method and limits"]


def overview(items, groups, saved):
    st.info(headline(groups))
    st.caption("Fixed normal price  ·  10 percentage points  ·  Minimum 30 eligible listings per category")
    for col, (code, (yes, total)) in zip(st.columns(len(groups)), groups.items()):
        subset = items[items.category == code]
        always = subset.always_on_sale
        positive, checked = int(always.eq(1).sum()), always.count()
        if saved is not None:
            positive = saved.loc[code, "always_on_sale_count"]
            checked = saved.loc[code, "always_on_sale_checked"]
        with col.container(border=True):
            st.markdown(f"**{LABELS[code]}**  ·  {len(subset)} tracked")
            st.subheader(rate(yes, total))
            st.write(f"{yes} of {total} eligible listings flagged" if total else "0 eligible listings")
            st.caption(f"Always on sale · {positive} of {checked} checked" if checked else "Always on sale · Unknown")
    bars = [(LABELS[k], a, b) for k, (a, b) in groups.items() if b >= MINIMUM]
    if bars:
        fig = go.Figure(go.Bar(orientation="h", marker_color=TEAL,
            y=[label for label, _, _ in bars], x=[a / b for _, a, b in bars],
            text=[f"{a/b:.0%} ({a} of {b})" for _, a, b in bars], hoverinfo="text"))
        fig.update_layout(height=220, xaxis_range=[0, 1], xaxis_tickformat=".0%",
                          margin=dict(l=0,r=10,t=10,b=10))
        st.plotly_chart(fig)
    st.caption("Covers only the listings and dates tracked.")


def listings(items):
    search = st.text_input("Search by name")
    names = items.name.fillna(items.listing_id)
    selected = items[names.str.contains(search, case=False, regex=False)].copy()
    if selected.empty:
        st.info("No listings match these filters.")
        return
    selected["name"] = names
    selected["category"] = selected.category.map(LABELS)
    for field, yes in [("is_overstated", "Overstated"), ("always_on_sale", "Yes")]:
        selected[field] = selected[field].map({1: yes, 0: "No"}).fillna("Unknown")
    labels = {"name":"Listing", "url":"Store link", "category":"Category", "store":"Store",
              "latest_sale_price":"Latest price", "latest_price_date":"Price date",
              "days_recorded":"Recorded days", "eligible_days":"Eligible days",
              "overstated_days_10":"Overstated days", "is_overstated":"Fixed verdict",
              "always_on_sale":"Always on sale"}
    table = selected[list(labels)].rename(columns=labels)
    st.dataframe(table, hide_index=True, column_config={
        "Store link": st.column_config.LinkColumn(display_text="Open"),
        "Latest price": st.column_config.NumberColumn("Latest price (Rs)", format="localized")})
    st.caption("A fixed verdict needs at least 3 eligible days. Until then it stays unknown.")
    st.download_button("Download filtered CSV", table.to_csv(index=False), "listings.csv", "text/csv")


def history(items, daily):
    names = items.set_index("listing_id").name.fillna("Unnamed listing")
    key = st.selectbox("Listing", names.index.tolist(), format_func=lambda k: f"{k} · {names[k]}")
    rows = daily[daily.listing_id == key]
    if rows.empty:
        st.info("No price history available.")
        return
    dates = pd.to_datetime(rows.date).dt.date
    span = st.sidebar.date_input("Price history dates", (dates.min(), dates.max()),
                                 min_value=dates.min(), max_value=dates.max(), key="date_" + key)
    if len(span) != 2:
        st.info("Select both dates.")
        return
    rows = rows[dates.between(*span)]
    if rows.empty:
        st.info("No listings match these filters.")
        return
    if "--test" not in sys.argv:
        st.link_button("View product", items.loc[items.listing_id == key, "url"].iloc[0])
    st.plotly_chart(history_chart(rows))
    if len(rows) == 1:
        st.caption("One day shown. There is no trend to compare.")
    if rows.run_has_gap.eq(1).any():
        st.info("This run has an observation gap. After 8 consecutive unknown days its fixed price stays unknown.")
    if not rows.discounted.eq(1).any():
        st.write("No confirmed discounts yet.")
    elif rows.normal_price.isna().all():
        st.write("No usable pre-sale price history for these discounts.")
    if items.loc[items.listing_id == key, "eligible_days"].iloc[0] < 3:
        st.caption("Unknown. At least 3 eligible days are needed.")
    details = pd.DataFrame({"Date": rows.date, "Check": rows.status.fillna("Missing")})
    valid = rows.status.eq("ok") & rows.sale_price.gt(0)
    for field, label in [("sale_price", "Sale"), ("original_price", "Original"),
                         ("normal_price", "Fixed normal")]:
        details[label] = rows[field].where(valid).map(
            lambda v: "Unknown" if pd.isna(v) else f"Rs {v:,.0f}")
    for field, label in [("advertised_pct", "Advertised"), ("real_pct", "Real")]:
        details[label] = rows[field].map(lambda v: "Unknown" if pd.isna(v) else f"{v:.0%}")
    st.dataframe(details, hide_index=True)


def method(items, saved, groups, run):
    st.subheader("Fixed vs rolling")
    st.write("Fixed uses the median of the 14 calendar days before a sale starts. Rolling moves that window forward each day. Both need 10 valid prices and exclude the reference day.")
    st.write("We subtract the actual price drop from the advertised discount. A gap strictly above the limit flags a day. A listing needs 3 eligible days, with more than half flagged to count as overstated.")
    comparison = []
    for code in groups:
        for limit in (5, 10, 20):
            record = {"Category": LABELS[code], "Limit": f"{limit} points"}
            for prefix, label in [("", "Fixed"), ("rolling_", "Rolling")]:
                a, b = counts(items, saved, code, prefix, "" if limit == 10 else f"_{limit}")
                record[label] = f"{rate(a, b)} ({a} of {b})"
            comparison.append(record)
    st.dataframe(pd.DataFrame(comparison), hide_index=True)
    st.caption("Overstated of eligible listings. Each method needs 30 eligible listings to show a rate. Different listings can qualify.")
    if items.discounted_days.sum() and not items.rolling_eligible_days.sum():
        st.info("Not enough rolling price history for these discounts.")
    st.markdown("**TEST example · A genuine 20-day sale**")
    st.write("After 14 days at Rs 1,000, the price falls to Rs 800 for 20 days. At 10 points, fixed flags 0 of 20 days. Rolling flags 12 of 20 as the sale price replaces the earlier prices in its window.")
    st.subheader("Coverage and limits")
    coverage = "Unknown" if pd.isna(run.coverage_rate) else f"{run.coverage_rate:.0%}"
    st.write(f"All tracked listings · {coverage} ({run.checks_recorded} of {run.checks_expected} expected checks). Out-of-stock checks count for coverage but supply no usable price.")
    st.write("An unknown day keeps a run open. From the eighth consecutive unknown day the fixed result stays unknown until a new run. An original price below the sale price makes the discount unknown.")
    st.write("Always on sale needs 14 valid days, all discounted. A pre-sale rise compares the previous 7 days with the 14 before them, requiring 5 and 10 prices respectively and a rise above 10 percent.")
    st.write("The real trial followed the store’s default collection order and skipped unconfirmed sizes, duplicates and unavailable shoes. Results cover only the tracked period and stores. Delivery and vouchers are excluded. Prices cannot show seller intent.")


def main():
    st.set_page_config(page_title="Discount Check", layout="wide")
    test = "--test" in sys.argv
    folder = HERE / "TEST_results" if test else HERE.parent / "data" / "results"
    st.sidebar.title("Discount Check")
    page = st.sidebar.radio("Pages", PAGES)
    if test:
        st.error("TEST DATA. Not real prices.")
    try:
        data = load(folder, test)
    except (FileNotFoundError, pd.errors.EmptyDataError):
        st.info("No results yet. Run the analysis first.")
        return
    except (ValueError, OSError) as error:
        st.error(str(error))
        return
    run = data["run_summary"].iloc[0]
    stamp = datetime.fromisoformat(run.last_updated)
    st.title("Are these discounts real?" if page == PAGES[0] else page)
    st.caption(f"{run.first_date} to {run.last_date}  ·  Last updated {stamp:%d %b %Y, %H:%M} PKT")
    if datetime.now(stamp.tzinfo) - stamp > timedelta(days=2):
        st.warning("Data may be out of date.")

    items = data["listing_summary"]
    category = st.sidebar.selectbox("Category", [None, *LABELS], key="category", format_func=lambda c: LABELS.get(c, "All categories"))
    store = st.sidebar.selectbox("Store", [None, *sorted(items.store.unique())], key="store", format_func=lambda s: s or "All stores")
    band = st.sidebar.selectbox("Price range", BANDS, key="band")
    st.sidebar.button("Reset filters", on_click=reset_filters)
    saved = None if category or store or band != BANDS[0] else data["category_summary"].set_index("category")
    items = filter_items(items, category, store, band)
    if items.empty:
        st.info("No listings match these filters.")
        return
    groups = {c: counts(items, saved, c) for c in LABELS if not category or c == category}
    if page != "Price history":
        if not items.discounted_days.sum():
            st.info("No confirmed discounts yet.")
        elif not items.eligible_days.sum():
            st.info("No usable pre-sale price history for these discounts.")
    if page == "Overview":
        overview(items, groups, saved)
    elif page == "Listings":
        listings(items)
    elif page == "Price history":
        history(items, data["daily"])
    else:
        method(items, saved, groups, run)


def reset_filters():
    for key in list(st.session_state):
        if key in ("category", "store", "band") or key.startswith("date_"):
            del st.session_state[key]


if __name__ == "__main__":
    main()
