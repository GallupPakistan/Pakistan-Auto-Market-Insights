from data_loader import *
header("Depreciation", "Estimate from vehicles listed now, not one vehicle over time")
df = prep(load())
df = df[df["Check Flag"].isna()]
df = df[df["Vehicle Class"].str.contains(st.radio("Vehicle", ["Car", "Bike"], horizontal=True))]
name = st.selectbox("Model", df["Name"].value_counts().index)
df = df[df["Name"] == name].dropna(subset=["Model Year", "Price (PKR)"])
g = df.groupby("Model Year")["Price (PKR)"]
by = g.median()[g.size() >= 5]
df = df.assign(**{"Below newest %": (1 - df["Model Year"].map(by) / by.iloc[-1]) * 100 if len(by) else 0, "Age (years)": THIS_YEAR - df["Model Year"]})
st.caption("Years with few ads, and changes in variants, can distort the estimate.")
if df.empty:
    st.info("No ads match. Change your selection.")
    st.stop()
kpis(df)
grid(df, ['line|Model Year|Price (PKR)|Median price by model year', 'line|Model Year|Below newest %|Percent below newest year', 'line|Age (years)|Mileage (KM)|Mileage by age', 'count|Model Year||Ads per model year', 'box|Age band|Price (PKR)|Price spread by age group', 'share|Age band|Variant|Variant mix by age', 'share|Age band|Transmission|Transmission by age', 'median|City|Age (years)|Vehicle age by city'])
