from data_loader import *
header("Mileage analysis", "Same model and year, so mileage compares fairly")
df = prep(load())
df = df[df["Check Flag"].isna()]
df = df[df["Vehicle Class"].str.contains(st.radio("Vehicle", ["Car", "Bike"], horizontal=True))]
for col, label in [("Name", "Model"), ("Model Year", "Model year")]:
    df = df[df[col] == st.selectbox(label, df[col].value_counts().index, format_func=fmt)]
st.caption("Small groups are not reliable.")
if df.empty:
    st.info("No ads match. Change your selection.")
    st.stop()
kpis(df)
grid(df, ['median|Mileage band|Price (PKR)|Price by mileage group', 'count|Mileage band||Ads by mileage group', 'hist|Mileage (KM)||Mileage distribution', 'box|Mileage band|Price (PKR)|Price spread by mileage', 'median|City|Mileage (KM)|Mileage by city', 'median|Variant|Mileage (KM)|Mileage by variant', 'share|Mileage band|City|City mix by mileage', 'share|Mileage band|Variant|Variant mix by mileage'])
