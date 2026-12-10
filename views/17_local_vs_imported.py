from data_loader import *
header("Local vs imported", "Cars by assembly. Model mix affects the differences.")
df = prep(load())
df = df[df["Check Flag"].isna()]
df = df[(df["Vehicle Class"].str.contains("Car")) & df["Assembly"].notna()]
if df.empty:
    st.info("No ads match. Change your selection.")
    st.stop()
kpis(df)
grid(df, ['pie|Assembly||Assembly share', 'median|Assembly|Price (PKR)|Median price', 'median|Assembly|Engine (CC)|Median engine size', 'median|Assembly|Model Year|Median model year', 'share|Make|Assembly|Assembly by make', 'share|City|Assembly|Assembly by city', 'share|Body Type|Assembly|Assembly by body type', 'share|Assembly|Fuel|Fuel mix'])
