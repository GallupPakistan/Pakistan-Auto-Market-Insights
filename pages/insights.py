import numpy as np
from sklearn.compose import make_column_transformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import TargetEncoder
from data_loader import *

LINK = {"Ad Link": st.column_config.LinkColumn()}

@st.cache_data(show_spinner="Estimating prices for every ad...")
def estimates(kind):
    d = load()
    d = d[d["Vehicle Class"].str.contains(kind) & d["Check Flag"].isna() & d["Price (PKR)"].notna()].copy()
    cats = ["Make", "Model", "Variant", "Fuel", "Transmission", "Assembly", "Is Registered", "City", "Bike Engine Type"]
    x = d[cats + ["Model Year", "Mileage (KM)", "Engine (CC)"]].copy()
    x[cats] = x[cats].fillna("Unknown").astype(str)
    model = make_pipeline(
        make_column_transformer((TargetEncoder(target_type="continuous", random_state=1), cats), remainder="passthrough"),
        HistGradientBoostingRegressor(max_iter=300, random_state=1))
    # each ad is estimated by a model that did not train on it
    d["Estimate"] = np.exp(cross_val_predict(model, x, np.log(d["Price (PKR)"]), cv=KFold(3, shuffle=True, random_state=1))).round(-3)
    d["Below estimate %"] = ((1 - d["Price (PKR)"] / d["Estimate"]) * 100).round(1)
    return d

header("Insights", "Practical answers from current listings")
view = st.radio("Insight", ["Good deals", "Price guidance", "City price gaps", "Low supply", "Affordability",
                            "Electric and hybrid listings", "Brand share of listings"], horizontal=True)
kind = st.radio("Vehicle", ["Car", "Bike"], horizontal=True)
df = prep(load())
df = df[df["Vehicle Class"].str.contains(kind) & df["Check Flag"].isna()]

def choose(d, col, label):
    return d[d[col] == st.selectbox(label, d[col].value_counts().index, format_func=fmt)]

if view == "Good deals":
    st.warning("Ads worth checking, not confirmed bargains. A low price can mean damage, missing papers or a typing mistake." +
               (" The model is much less useful for bikes." if kind == "Bike" else ""))
    d = estimates(kind)
    common = d["Make"] + " " + d["Model"]
    d = d[common.map(common.value_counts()) >= 30]          # the estimate is only trustworthy for common models
    d = d[d["Model Year"] >= 2010]                          # older vehicles are priced mostly by condition
    d = d[d["Below estimate %"].between(15, 35)]   # bigger gaps are mostly typos, installment or booking-price ads
    d = d[d["City"].isin(st.multiselect("City (all if empty)", sorted(d["City"].unique())) or d["City"])]
    st.write(f"{len(d):,} ads are 15% to 35% below their estimate. Only 2010 and newer vehicles of models with at least 30 ads are "
             "included. Larger gaps are left out because they are mostly typing mistakes or installment and booking-price ads.")
    st.dataframe(d.sort_values("Below estimate %", ascending=False).head(300)[
        ["Make", "Model", "Variant", "Model Year", "Mileage (KM)", "City", "Price (PKR)", "Estimate", "Below estimate %", "Ad Link"]],
        hide_index=True, column_config=LINK)
elif view == "Price guidance":
    st.warning("Based on asking prices, not selling prices. Condition is not included.")
    d = choose(choose(df.dropna(subset=["Price (PKR)"]), "Name", "Your model"), "Model Year", "Model year")
    km = st.number_input("Your mileage (KM)", 0, 1000000, 50000, 5000)
    near = d[d["Mileage (KM)"].between(km * .6, km * 1.4)]
    if len(near) >= 10:
        d = near
    else:
        st.info("Too few ads with similar mileage, so all mileages are used.")
    if len(d) < 10:
        st.warning("Fewer than 10 similar ads. Treat this range with care.")
    q = d["Price (PKR)"].quantile([.25, .5, .75])
    cards([("🗂️", "Similar ads", len(d)), ("⚡", "Lower asking price", money(q[.25])), ("💰", "Typical", money(q[.5])), ("⬆️", "Higher asking price", money(q[.75]))])
elif view == "City price gaps":
    st.warning("Compares asking prices for the same model and year. Condition, variant and mileage can also explain a gap, so it is not guaranteed profit.")
    d = choose(choose(df, "Name", "Model"), "Model Year", "Model year")
    t = d.groupby("City").agg(Ads=("Ad ID", "size"), Price=("Price (PKR)", "median"), Mileage=("Mileage (KM)", "median"))
    t = t[t["Ads"] >= 5].dropna()
    if len(t) < 2:
        st.info("Fewer than two cities have 5 or more ads. Choose a more common model or year.")
    else:
        t["Gap from overall %"] = ((t["Price"] / d["Price (PKR)"].median() - 1) * 100).round(1)
        st.caption("Only cities with at least 5 ads are shown. Small groups are less reliable.")
        st.dataframe(t.sort_values("Price"))
elif view == "Low supply":
    st.warning("Shows models with few listings in a city. Few listings do not prove high demand.")
    city = st.selectbox("City", df["City"].value_counts().index)
    top = df["Name"].value_counts().head(30)
    t = pd.DataFrame({"Ads nationally": top, "Ads in city": df[df["City"] == city]["Name"].value_counts().reindex(top.index, fill_value=0)})
    t["Expected at city average"] = (top / len(df) * (df["City"] == city).sum()).round(0)
    t["City vs expected %"] = (t["Ads in city"] / t["Expected at city average"].replace(0, np.nan) * 100).round(0)
    st.caption("Top 30 national models. Below 100% means fewer ads than the city's size would suggest.")
    st.dataframe(t.sort_values("City vs expected %"))
elif view == "Affordability":
    st.warning("Shows what is listed in each budget, not what people can afford.")
    grid(df, ["count|Price band||Ads in each budget", "median|Price band|Model Year|Model year by budget",
              "median|Price band|Mileage (KM)|Mileage by budget", "share|Price band|Make|Makes in each budget"])
elif view == "Electric and hybrid listings":
    st.warning("Share of used-vehicle ads, not actual ownership or adoption. Change over time is not available.")
    d = df[df["Fuel"].isin(["Electric", "Hybrid", "Plug-in Hybrid", "PHEV", "REEV"])]
    cards([("⚡", "Electric and hybrid ads", f"{len(d):,}"), ("📊", "Share of ads", f"{len(d) / len(df):.1%}")])
    grid(d, ["count|City||Cities", "count|Make||Makes", "count|Price band||Budget bands", "pie|Fuel||Fuel types"])
else:
    st.warning("Share of used ads, not share of vehicle sales.")
    grid(df, ["count|Make||Brand share of listings", "share|City|Make|Brand share by city"] +
             (["share|Body Type|Make|Brand share by body type"] if kind == "Car" else []))
