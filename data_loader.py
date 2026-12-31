from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

FILE = Path(__file__).parent / "data" / "PakWheels_Dashboard_Data.xlsx"

@st.cache_data(show_spinner="Reading Excel file...")
def load(sheet="Used Ads"):
    df = pd.read_excel(FILE, sheet_name=sheet)
    if sheet == "Used Ads":
        # The weekly script keeps sold/removed ads with Status = "Removed"; the market is what is listed now.
        total = len(df)                                      # every ad ever tracked, incl. removed
        if "Status" in df:
            df = df[df["Status"].eq("Active")]
        # "Unknown" means the detail page was not read; treat it as blank so it is not shown as a category.
        if df["Model Year"].notna().all():
            df["Model Year"] = df["Model Year"].astype(int)      # shows 2019, not 2019.0, in menus
        for c in ["Assembly", "Is Registered", "Color Group", "Body Type"]:
            if c in df:
                df[c] = df[c].replace("Unknown", pd.NA)
    elif "Date" in df and len(df):
        # New Prices / Upcoming gain one set of rows each time they are scraped; use the latest set.
        df = df[df["Date"] == df["Date"].max()]
    df = df.reset_index(drop=True)
    if sheet == "Used Ads":
        df.attrs["total_tracked"] = total
    return df


THIS_YEAR = pd.Timestamp.now().year
BANDS = {"Price band": ["Under 5 lac", "5-15 lac", "15-30 lac", "30-60 lac", "60 lac+"],
         "Mileage band": ["0-25k", "25-75k", "75-125k", "125-200k", "200k+"],
         "Age band": ["2005 or older", "2006-12", "2013-18", "2019-22", "2023+"]}

def filtered(vehicle=None):
    """Used ads after the sidebar filters. vehicle: 'Car' or 'Bike'."""
    df = load()
    if vehicle:
        df = df[df["Vehicle Class"].str.contains(vehicle, case=False)]
    s = st.sidebar
    if s.checkbox("Hide flagged ads", True):
        df = df[df["Check Flag"].isna()]
    for col in ["Province", "City", "Make", "Model"]:
        pick = s.multiselect(col, sorted(df[col].dropna().unique()), key=f"{vehicle}_{col}")
        if pick:
            df = df[df[col].isin(pick)]
    for col, label in [("Model Year", "Model year"), ("Price (PKR)", "Price (PKR)")]:
        lo, hi = df[col].min(), df[col].max()
        if pd.notna(lo) and lo < hi:
            a, b = s.slider(label, int(lo), int(hi), (int(lo), int(hi)), key=f"{vehicle}_{col}")
            if (a, b) != (int(lo), int(hi)):
                df = df[df[col].between(a, b)]
    if df.empty:
        st.info("No ads match these filters. Remove a filter to see results.")
        st.stop()
    return df

def fmt(v):
    """Menu label: 2019.0 -> 2019"""
    return f"{v:.0f}" if isinstance(v, float) and v == v and v.is_integer() else str(v)

def money(x):
    return "n/a" if pd.isna(x) else f"PKR {x:,.0f}"

def prep(d):
    cut = lambda c, b, l: pd.cut(d[c], b, labels=l).astype(object)
    return d.assign(
        Name=d["Make"] + " " + d["Model"].astype(str),
        **{"Price band": cut("Price (PKR)", [0,5e5,15e5,3e6,6e6,1e10], ["Under 5 lac","5-15 lac","15-30 lac","30-60 lac","60 lac+"]),
           "Mileage band": cut("Mileage (KM)", [-1,25000,75000,125000,200000,1e9], ["0-25k","25-75k","75-125k","125-200k","200k+"]),
           "Age band": cut("Model Year", [0,2005,2012,2018,2022,2100], ["2005 or older","2006-12","2013-18","2019-22","2023+"])})

def header(title, text):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{text}</p></div>', unsafe_allow_html=True)

def cards(items):
    boxes = "".join(f'<div class="kpi"><span>{i} {l}</span><b>{v}</b></div>' for i, l, v in items)
    st.markdown(f'<div class="kpis">{boxes}</div>', unsafe_allow_html=True)

def kpis(d):
    p, y = d["Price (PKR)"].median(), d["Model Year"].median()
    cards([("🗂️","Ads",f"{len(d):,}"), ("💰","Median price",money(p)), ("🛣️","Median mileage",f"{d['Mileage (KM)'].median():,.0f} km"),
           ("📅","Median model year","n/a" if pd.isna(y) else f"{y:.0f}"), ("🏙️","Cities",d["City"].nunique())])

COLORS = px.colors.qualitative.Bold + px.colors.qualitative.Safe
px.defaults.color_discrete_sequence = COLORS

CENTRES = {"punjab": (31.0, 72.5), "sindh": (26.0, 68.8), "khyber": (34.3, 71.8), "kpk": (34.3, 71.8),
           "baloch": (28.3, 65.8), "islamabad": (33.7, 73.1), "azad": (34.0, 73.8), "gilgit": (35.8, 74.5)}

def province_map(d):
    t = d["Province"].value_counts().rename_axis("Province").reset_index(name="Ads")
    t["Share %"] = (t["Ads"] / t["Ads"].sum() * 100).round(2)
    at = t["Province"].map(lambda n: next((v for k, v in CENTRES.items() if k in n.lower()), (None, None)))
    t["lat"], t["lon"] = at.str[0], at.str[1]
    t["Label"] = t["Province"] + " " + t["Share %"].map("{:.1f}%".format)
    with st.container(border=True):
        st.subheader("Share of ads by province")
        a, b = st.columns([2, 1])
        f = px.scatter_map(t.dropna(), lat="lat", lon="lon", size="Ads", color="Province", text="Label", size_max=55,
                           zoom=4, center=dict(lat=30.5, lon=69.5), map_style="carto-positron",
                           hover_data={"Share %": True, "Ads": True, "lat": False, "lon": False, "Label": False})
        f.update_traces(textposition="bottom center").update_layout(height=520, showlegend=False, margin=dict(l=0, r=0, t=0, b=0))
        a.plotly_chart(f, key="map")
        b.dataframe(t[["Province", "Ads", "Share %"]], hide_index=True)

LABELS = {"Name": "Make and model", "Count": "Number of ads", "Ad ID": "Ads", "Engine (CC)": "Engine size (cc)",
          "Mileage (KM)": "Mileage (km)", "Used ads": "Number of used ads", "Used year": "Used model year",
          "Flag %": "Flagged ads (%)", "Missing price %": "Ads without a price (%)"}

def short(v, col=""):
    """Bar label: rupees in lac/crore, years as years, everything else (km, cc) in thousands."""
    if "year" in col.lower():
        return f"{v:.0f}"
    if col and not any(w in col.lower() for w in ("price", "gap")):
        return f"{v / 1000:.0f}k" if abs(v) >= 10000 else f"{v:,.0f}"
    for size, unit in [(1e7, " cr"), (1e5, " lac")]:
        if abs(v) >= size:
            return f"{v / size:.1f}{unit}"
    return f"{v:,.0f}"

def graph(d, spec):
    kind, x, y, title = spec.split("|")
    unit = d.attrs.get("unit", "ads")
    top = lambda c: d[d[c].isin(d[c].value_counts().head(8).index)]
    xl, yl, note = LABELS.get(x, x), LABELS.get(y, y), ""
    one_each = kind == "median" and d[x].is_unique
    if kind in ("median", "mean", "line") and not one_each:
        sizes = d.dropna(subset=[y])[x].value_counts()
        d = d[d[x].isin(sizes[sizes >= 5].index)]
    if kind == "line" and x == "Model Year":
        d = d[d[x] >= 1990]                      # a handful of 1960s-80s classics only add noise
    if kind == "count":
        t = d[x].value_counts().head(10).rename_axis(x).reset_index(name="Count")
        if x in BANDS:                           # budget / mileage / age bands read best in their natural order
            t = t.set_index(x).reindex([b for b in BANDS[x] if b in set(t[x])]).reset_index()
        total = max(d[x].notna().sum(), 1)
        f = px.bar(t, x="Count", y=x, orientation="h", text=[f"{v / total:.1%}" for v in t["Count"]])
        f.update_yaxes(autorange="reversed", type="category", title=xl)
        f.update_xaxes(title=f"Number of {unit}", range=[0, t["Count"].max() * 1.18 if len(t) else 1])
        note = "Percentages are shares of all records with a value."
    elif kind == "pie":
        t = d[x].value_counts()
        if len(t) > 6:
            t = pd.concat([t.head(5), pd.Series({"All others": t.iloc[5:].sum()})])
        f = px.pie(names=t.index.astype(str), values=t.values, hole=.55)
        f.update_traces(textinfo="percent", textposition="inside")
        note = f"Share by {xl.lower()}."
    elif kind in ("median", "mean", "sum"):
        g = top(x) if kind in ("median", "mean") and not one_each else d
        t = g.groupby(x)[y].agg(kind).dropna()
        if x in BANDS:
            t = t.reindex([b for b in BANDS[x] if b in t.index])
        else:
            t = t.sort_values(ascending=False).head(8)
        if "%" in y:
            text = [f"{v:.1f}%" if kind == "mean" else f"{v:.0f}%" for v in t]
        elif kind == "sum":
            text = [f"{v / t.sum():.1%}" for v in t]
        else:
            text = [short(v, y) for v in t]
        f = px.bar(x=t.index.astype(str), y=t.values, text=text)
        f.update_xaxes(title=xl, type="category")
        f.update_yaxes(title=yl if kind == "mean" else ("Total " if kind == "sum" else "Median ") + yl.replace("Median ", ""))
        if len(t) and "year" in y.lower():
            f.update_yaxes(range=[t.min() - 4, t.max() + 2])   # years: a bar from 0 hides the differences
        elif len(t) and t.min() >= 0:
            f.update_yaxes(range=[0, t.max() * 1.18])
        note = {"sum": "Percentages are shares of the bars shown.",
                "mean": "Labels show the rate in each group. Groups with fewer than 5 records are left out.",
                "median": "Labels show the median value. Groups with fewer than 5 records are left out."}[kind]
    elif kind == "line":
        split = "Vehicle Class" if "Vehicle Class" in d and d["Vehicle Class"].nunique() > 1 else None
        t = d.groupby([x] + ([split] if split else []))[y].median().dropna().reset_index()
        f = px.line(t, x=x, y=y, color=split, markers=True, labels={x: xl, y: "Median " + yl, "Vehicle Class": ""})
        note = "Hover over a point to see its value. Points with fewer than 5 ads are left out." + \
               (" Cars and bikes are shown separately." if split else "")
    elif kind == "share":
        t = (pd.crosstab(top(x)[x], top(x)[y], normalize="index") * 100).reset_index().melt(x, value_name="Share %")
        order = {c: BANDS[c] for c in (x, y) if c in BANDS}
        f = px.bar(t, x=x, y="Share %", color=y, labels={x: xl, y: yl, "Share %": f"Share of {unit} (%)"},
                   category_orders=order, text=[f"{v:.0f}%" if v >= 8 else "" for v in t["Share %"]])
        note = "Each bar adds up to 100%. Very small shares have no label."
    elif kind == "heat":
        g = top(x)
        g = g[g[y].isin(g[y].value_counts().head(8).index)]
        f = px.imshow(pd.crosstab(g[y], g[x]), text_auto=True, aspect="auto", color_continuous_scale="Blues",
                      labels=dict(x=xl, y=yl, color=unit.capitalize()))
        f.update_xaxes(type="category")
        note = f"Numbers are {unit} counts." if unit == "ads" else f"Numbers are counts of {unit}."
    elif kind == "box":
        f = px.box(top(x), x=x, y=y, color=x, points=False, labels={x: xl, y: yl})
        note = "The middle line is the median; the box holds the middle half."
    else:
        f = px.histogram(d, x=x, nbins=20, labels={x: xl})
        f.update_traces(texttemplate="%{y:.1f}%", histnorm="percent")
        f.update_yaxes(title=f"Share of {unit} (%)")
        f.update_layout(bargap=.08)
        note = f"Bar height is the share of {unit}."
    if kind in ("count", "median", "mean", "sum"):
        n = len(f.data[0].x)
        f.update_traces(marker_color=[COLORS[i % len(COLORS)] for i in range(n)], textposition="outside", cliponaxis=False)
    f.update_xaxes(automargin=True)
    f.update_yaxes(automargin=True)
    f.update_layout(height=430, margin=dict(l=10, r=20, t=20, b=10), showlegend=kind in ("pie", "share") or (kind == "line" and len(f.data) > 1),
                    legend=dict(orientation="h", y=-.35, x=0, title_text=""),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.markdown(f"#### {title}")
    st.caption(note)
    st.plotly_chart(f, key=title)

def grid(d, specs):
    cols, i = None, 0
    for spec in specs:
        if spec.split("|")[0] in ("share", "heat"):
            with st.container(border=True):
                graph(d, spec)
            cols, i = None, 0
        else:
            if i % 2 == 0:
                cols = st.columns(2)
            with cols[i % 2], st.container(border=True):
                graph(d, spec)
            i += 1
