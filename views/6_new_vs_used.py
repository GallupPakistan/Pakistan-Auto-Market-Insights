from data_loader import *
header("New vs used", "Matched models only")
st.warning("Only models whose names match in both the Used Ads and New Prices sheets are compared. Some models may be missing.")
u, n = load(), load("New Prices")
kind = st.radio("Vehicle", ["Car", "Bike"], horizontal=True)
u = u[u["Vehicle Class"].str.contains(kind) & u["Check Flag"].isna()]
n = n[n["Type"].str.contains(kind)]
key = lambda d: (d["Make"].astype(str) + " " + d["Model"].astype(str)).str.lower().str.strip()
a = n.groupby(key(n)).agg(**{"New price": ("Price (PKR)", "median"), "Make": ("Make", "first")})
b = u.groupby(key(u)).agg(**{"Used price": ("Price (PKR)", "median"), "Used ads": ("Ad ID", "size"), "Used year": ("Model Year", "median")})
df = a.join(b, how="inner").dropna().rename_axis("Name").reset_index()
df["Gap"] = df["New price"] - df["Used price"]
df["Used below new %"] = df["Gap"] / df["New price"] * 100
cards([("🔗","Matched models",len(df)), ("🆕","Median new",money(df["New price"].median())), ("🔁","Median used",money(df["Used price"].median())), ("📉","Median gap",f"{df['Used below new %'].median():.0f}%")])
st.caption("Used prices cover all model years and variants, so gaps include age differences.")
grid(df, ['median|Name|New price|Highest new prices among matched models', 'median|Name|Used price|Highest used prices among matched models', 'median|Make|Used below new %|Discount by make', 'median|Make|Gap|Rupee gap by make', 'sum|Make|Used ads|Used supply by make', 'hist|Used below new %||Spread of discounts', 'count|Make||Matched models per make', 'median|Make|Used year|Used model year by make'])
