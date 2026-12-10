from html import escape
from data_loader import *

header("Market scorecard", "Compare two groups of ads, measure by measure")
all_ads = prep(load())
a, b, c = st.columns(3)
kind = a.radio("Vehicle", ["Car", "Bike"], horizontal=True)
all_ads = all_ads[all_ads["Vehicle Class"].str.contains(kind)]
by = b.selectbox("Compare by", ["Province", "City", "Make", "Name"], format_func=lambda v: "Model" if v == "Name" else v)
options = list(all_ads[by].value_counts().index)
first = c.selectbox("Group A", options, 0, key=f"a_{kind}_{by}")
second = c.selectbox("Group B", [o for o in options if o != first], 0, key=f"b_{kind}_{by}")
hide = st.sidebar.checkbox("Hide flagged ads", True)

def share(col, value):
    return lambda d: (d[col].dropna() == value).mean() * 100

def median(col):
    return lambda d: d[col].median()

price = lambda d: (d["Price (PKR)"].dropna() < 15e5).mean() * 100
MEASURES = [("Median price", "Price", median("Price (PKR)"), "rs"), ("Ads under 15 lac", "Price", price, "%"),
    ("Median model year", "Vehicle", median("Model Year"), "yr"), ("Median mileage", "Vehicle", median("Mileage (KM)"), "km"),
    ("Median engine size", "Vehicle", median("Engine (CC)"), "cc"), ("Automatic", "Features", share("Transmission", "Automatic"), "%"),
    ("Imported", "Features", share("Assembly", "Imported"), "%"), ("Registered", "Features", share("Is Registered", "Yes"), "%"),
    ("Petrol", "Fuel", share("Fuel", "Petrol"), "%"), ("Hybrid", "Fuel", share("Fuel", "Hybrid"), "%"),
    ("Electric", "Fuel", share("Fuel", "Electric"), "%"),
    ("Missing price", "Data quality", lambda d: d["Price (PKR)"].isna().mean() * 100, "%"),
    ("Flagged", "Data quality", lambda d: d["Check Flag"].notna().mean() * 100, "%")]
if kind == "Bike":
    MEASURES = [m for m in MEASURES if m[0] not in ("Automatic", "Imported", "Registered", "Hybrid")]

def show(v, unit, diff=False):
    if pd.isna(v):
        return "n/a"
    sign = "+" if diff and v > 0 else ""
    if unit == "%":
        return f"{sign}{v:.1f}{' pp' if diff else '%'}"
    if unit == "rs":
        return f"{sign}PKR {v:,.0f}"
    return f"{sign}{v:,.0f}" + {"yr": " years" if diff else "", "km": " km", "cc": " cc"}[unit]

AGES = ["2005 or older", "2006-12", "2013-18", "2019-22", "2023+"]
def spark(d, fn):
    values = [fn(g) if len(g := d[d["Age band"] == age]) >= 10 else float("nan") for age in AGES]
    good = [v for v in values if pd.notna(v)]
    if len(good) < 2:
        return "n/a"
    lo, span = min(good), (max(good) - min(good)) or 1
    pts = " ".join(f"{5 + i * 22},{28 - (v - lo) / span * 24:.1f}" for i, v in enumerate(values) if pd.notna(v))
    return f'<svg width="98" height="32"><polyline points="{pts}" fill="none" stroke="#14214f" stroke-width="2"/></svg>'

groups = [all_ads[all_ads[by] == g] for g in (first, second)]
rows, tally, notes = [], {"Higher": 0, "Lower": 0, "Similar": 0}, []
for label, category, fn, unit in MEASURES:
    # the flag measure always uses every ad
    da, db = [g if label == "Flagged" or not hide else g[g["Check Flag"].isna()] for g in groups]
    x, y = fn(da), fn(db)
    diff = y - x
    if pd.isna(diff):
        status = "n/a"
    else:
        limit = {"%": 2, "yr": 1, "rs": abs(x) * .05, "km": abs(x) * .05, "cc": abs(x) * .05}[unit]
        status = "Similar" if abs(diff) < limit or diff == 0 else "Higher" if diff > 0 else "Lower"
        tally[status] += 1
        if status != "Similar":
            notes.append(f"{label.lower()} is {status.lower()} ({show(diff, unit, True)})")
    colour = {"Higher": "#1b7f4b", "Lower": "#b3261e"}.get(status, "#667")
    arrow = {"Higher": "▲", "Lower": "▼", "Similar": "●"}.get(status, "")
    enough = "✔ Yes" if min(len(da), len(db)) >= 30 else "⚠ Few ads"
    rows.append(f"<tr><td><b>{label}</b><br><small>{category}</small></td><td>{show(x, unit)}</td><td>{show(y, unit)}</td>"
                f"<td>{spark(db, fn)}</td><td>{show(diff, unit, True)}</td><td>{enough}</td>"
                f"<td style='color:{colour}'>{arrow} {status}</td></tr>")

A, B = escape(str(first)), escape(str(second))
st.info(f"Active filters: {kind}s | A: {first} ({len(groups[0]):,} ads) | B: {second} ({len(groups[1]):,} ads) | "
        f"Flagged ads {'hidden' if hide else 'included'}")
cards([("🗂️", "Ads selected", f"{len(groups[0]) + len(groups[1]):,}"), ("📋", "Measures", len(rows)),
       ("🔼", "Higher in B", tally["Higher"]), ("🔽", "Lower in B", tally["Lower"]), ("⏺️", "Similar", tally["Similar"])])
summary = f"Compared with {first}, in {second}: " + ("; ".join(notes[:3]) if notes else "no clear differences") + "."
st.success(summary)
table = ("<style>.sc{width:100%;border-collapse:collapse;background:#fff;color:#0b1a33}.sc th{background:#14214f;color:#fff}"
         ".sc th,.sc td{border:1px solid #dde;padding:10px;text-align:center}.sc td:first-child{text-align:left}</style>"
         f"<div style='overflow-x:auto'><table class='sc'><tr><th>Measure</th><th>A: {A}</th><th>B: {B}</th>"
         "<th>B across model-year groups</th><th>Difference (B − A)</th><th>Enough data?</th><th>B vs A</th></tr>"
         + "".join(rows) + "</table></div>")
st.markdown(table, unsafe_allow_html=True)
st.caption("The small line runs from older to newer model years in group B. It is not a trend over time. "
           "Similar means within 2 points for shares, 1 year, or 5% for other values. Enough data means at least 30 ads in each group.")
st.download_button("Download report", f"<meta charset='utf-8'><h2>Market scorecard: {kind}s</h2><p>{escape(summary)}</p>{table}",
                   "scorecard.html", "text/html")
