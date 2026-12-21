from data_loader import *
header("New vs used", "Matched models only")
st.warning("Only models whose names match in both the Used Ads and New Prices sheets are compared. Some models may be missing. "
           "New prices are ex-factory, without registration, taxes or freight.")
u, n = load(), load("New Prices")
kind = st.radio("Vehicle", ["Car", "Bike"], horizontal=True)
since = st.slider("Compare with used ads from model year", 2010, THIS_YEAR, THIS_YEAR - 3,
                  help="Older used vehicles are cheaper simply because they are older. Recent years give a fairer comparison.")
u = u[u["Vehicle Class"].str.contains(kind) & u["Check Flag"].isna() & (u["Model Year"] >= since)]
n = n[n["Type"].str.contains(kind)]
key = lambda d: (d["Make"].astype(str) + " " + d["Model"].astype(str)).str.lower().str.strip()
a = n.assign(Shown=n["Make"].astype(str) + " " + n["Model"].astype(str)).groupby(key(n)).agg(
    **{"New price": ("Price (PKR)", "median"), "Make": ("Make", "first"), "Shown": ("Shown", "first")})
b = u.groupby(key(u)).agg(**{"Used price": ("Price (PKR)", "median"), "Used ads": ("Ad ID", "size"), "Used year": ("Model Year", "median")})
df = a.join(b, how="inner").dropna()
df = df[df["Used ads"] >= 5].set_index("Shown").rename_axis("Name").reset_index()
if df.empty:
    st.info("No models match with at least 5 used ads. Choose an earlier model year.")
    st.stop()
df.attrs["unit"] = "models"
df["Gap"] = df["New price"] - df["Used price"]
df["Used below new %"] = df["Gap"] / df["New price"] * 100
cards([("🔗","Matched models",len(df)), ("🆕","Median new",money(df["New price"].median())), ("🔁","Median used",money(df["Used price"].median())), ("📉","Median gap",f"{df['Used below new %'].median():.0f}%")])
st.caption(f"Used prices are the median of {since}-{THIS_YEAR} ads across all variants, and only models with at least 5 such ads are shown. "
           "A negative gap means recent used ads are listed above the ex-factory price.")
grid(df, ['median|Name|New price|Highest new prices among matched models', 'median|Name|Used price|Highest used prices among matched models', 'median|Make|Used below new %|Discount by make', 'median|Make|Gap|Rupee gap by make', 'sum|Make|Used ads|Used supply by make', 'hist|Used below new %||Spread of discounts', 'count|Make||Matched models per make', 'median|Make|Used year|Used model year by make'])
st.dataframe(df.sort_values("Used below new %")[["Name", "Used ads", "Used year", "New price", "Used price", "Used below new %"]]
             .round({"Used below new %": 1, "Used year": 0}), hide_index=True)
