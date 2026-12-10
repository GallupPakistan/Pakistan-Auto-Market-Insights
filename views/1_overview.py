from data_loader import *
header("Overview", "The used market at a glance")
df = prep(filtered())
kpis(df)
province_map(df)
grid(df, ['pie|Vehicle Class||Cars and bikes', 'count|Province||Where ads are listed', 'count|Make||Most listed makes', 'count|Price band||Budget segments', 'line|Model Year|Price (PKR)|Price by model year', 'share|Province|Vehicle Class|Car and bike mix by province', 'median|Category|Mileage (KM)|Mileage by category', 'pie|Fuel||Fuel mix'])

city, name, band = (df[c].value_counts() for c in ["City", "Name", "Price band"])
st.subheader("Key insights")
st.info(f"""- {city.index[0]} has the most ads: {city.iloc[0] / len(df):.0%} of this selection.
- The most listed model is {name.index[0]}, with {name.iloc[0]:,} ads.
- The typical (median) asking price is {money(df["Price (PKR)"].median())}.
- The largest budget band is {band.index[0] if len(band) else "n/a"}.
- The five most listed makes hold {df["Make"].value_counts().head(5).sum() / len(df):.0%} of ads.""")
