from data_loader import *
header("Brand report card", "One make in detail")
df = prep(load())
df = df[df["Check Flag"].isna()]
df = df[df["Vehicle Class"].str.contains(st.radio("Vehicle", ["Car", "Bike"], horizontal=True))]
df = df[df["Make"] == st.selectbox("Make", df["Make"].value_counts().index)]
if df.empty:
    st.info("No ads match. Change your selection.")
    st.stop()
kpis(df)
grid(df, ['count|Model||Top models', 'median|Model|Price (PKR)|Price by model', 'count|City||Top cities', 'hist|Price (PKR)||Price range', 'pie|Fuel||Fuel mix', 'count|Model Year||Supply by model year', 'share|Model|Age band|Age mix by model', 'share|Model|Transmission|Transmission by model'])
