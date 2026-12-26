"""Read saved results and present counts without reclassifying discounts."""
from fractions import Fraction

import pandas as pd
import plotly.graph_objects as go

LABELS = {"shoes": "Shoes", "clothes": "Clothes", "home_care": "Home care"}
BANDS = ["All prices", "Under Rs 1,000", "Rs 1,000 to 3,000", "Above Rs 3,000", "Unknown price"]
TEAL = "#08766c"
MINIMUM = 30

REQUIRED = {
    "daily": "listing_id date status sale_price original_price normal_price run_start run_has_gap discounted advertised_pct real_pct overstated_10",
    "listing_summary": "listing_id name url store category latest_sale_price latest_price_date days_recorded eligible_days discounted_days rolling_eligible_days overstated_days_10 always_on_sale",
    "category_summary": "category listings_total always_on_sale_count always_on_sale_checked",
    "run_summary": "first_date last_date last_updated checks_recorded checks_expected coverage_rate is_test_data",
}


def load(folder, test):
    frames = {}
    for name, columns in REQUIRED.items():
        table = pd.read_csv(folder / (name + ".csv"), dtype={"listing_id": str})
        if table.empty:
            raise pd.errors.EmptyDataError(name)
        needed = set(columns.split())
        for prefix in ("", "rolling_"):
            if name == "category_summary":
                needed.add(prefix + "listings_eligible")
                needed.update(prefix + "listings_overstated" + s for s in ("", "_5", "_20"))
            if name == "listing_summary":
                needed.update(prefix + "is_overstated" + s for s in ("", "_5", "_20"))
        missing = needed.difference(table.columns)
        if missing:
            raise ValueError(f"{name}.csv is missing {', '.join(sorted(missing))}")
        frames[name] = table
    runs = frames["run_summary"]
    names = frames["listing_summary"].name.dropna().astype(str).str.strip()
    if (len(runs) != 1 or runs.iloc[0].is_test_data != int(test)
            or names.empty or not (names.str.startswith("TEST") == test).all()):
        raise ValueError("Check the TEST flag and product names. Results are inconsistent.")
    return frames


def filter_items(items, category=None, store=None, band=BANDS[0]):
    price = items.latest_sale_price
    keep = items.category.isin([category] if category else LABELS)
    if band != BANDS[0]:
        masks = [price < 1000, price.between(1000, 3000), price > 3000, price.isna()]
        keep &= masks[BANDS.index(band) - 1]
    if store:
        keep &= items.store == store
    return items[keep]


def counts(items, saved, code, prefix="", suffix=""):
    if saved is not None:
        row = saved.loc[code]
        return int(row[prefix + "listings_overstated" + suffix]), int(row[prefix + "listings_eligible"])
    flags = items.loc[items.category == code, prefix + "is_overstated" + suffix]
    return int(flags.eq(1).sum()), int(flags.count())


def rate(yes, total):
    if total < MINIMUM:
        return "Not enough data"
    return f"{yes / total:.0%}"


def headline(groups):
    rates = {k: Fraction(a, b) for k, (a, b) in groups.items() if b >= MINIMUM}
    if not rates:
        return "Not enough data to compare categories."
    leaders = [LABELS[k] for k in rates if rates[k] == max(rates.values())]
    if len(rates) == 1:
        return f"Only {leaders[0]} has enough data. No comparison yet."
    if len(leaders) > 1:
        return f"{', '.join(leaders)} tie for the highest share."
    a, b = groups[max(rates, key=rates.get)]
    return f"{leaders[0]} had the highest share of overstated discounts, with {a} of {b} eligible listings."


def history_chart(rows):
    rows = rows.sort_values("date")
    valid = rows.status.eq("ok") & rows.sale_price.gt(0)
    fig = go.Figure()

    def line(label, values, color, dash, legend=True):
        fig.add_scatter(x=rows.date.tolist(), y=[None if pd.isna(v) else v for v in values],
                        name=label, mode="lines+markers", connectgaps=False, showlegend=legend,
                        legendgroup=label, line=dict(color=color, dash=dash),
                        hovertemplate="Rs %{y:,.2f}<extra>%{fullData.name}</extra>")

    line("Sale", rows.sale_price.where(valid), TEAL, "solid")
    line("Original", rows.original_price.where(valid), "#758399", "dash")
    fixed = rows.normal_price.where(valid)
    for i, start in enumerate(rows.run_start[fixed.notna()].dropna().unique()):
        line("Fixed normal", fixed.where(rows.run_start == start), "#21385c", "dot", i == 0)
    for mask, label, symbol, color in [
        (valid & rows.overstated_10.eq(1), "Overstated", "diamond-open", "#bf3434"),
        (valid & rows.discounted.isna(), "Discount unknown", "x", "#34445c"),
    ]:
        if mask.any():
            fig.add_scatter(x=rows.date[mask].tolist(), y=rows.sale_price[mask].tolist(),
                            mode="markers", name=label,
                            marker=dict(size=13, symbol=symbol, color=color, line_width=2))
    fig.update_layout(hovermode="x unified", height=350, margin=dict(t=10,b=10,l=0,r=0),
                      legend_orientation="h", yaxis_tickprefix="Rs ", yaxis_tickformat=",.0f",
                      xaxis_type="date", xaxis_tickformat="%d %b %Y")
    # Use observed calendar labels so half-day ticks cannot repeat dates.
    ticks = rows.date.tolist()[::max(1, (len(rows) + 4) // 5)]
    fig.update_xaxes(tickmode="array", tickvals=ticks)
    return fig
