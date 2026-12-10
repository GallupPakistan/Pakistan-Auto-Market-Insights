from data_loader import *
header("Upcoming launches", "Expected launches. No prices announced in this file.")
df = load("Upcoming").sort_values("Launch Month")
df["Month"] = df["Launch Month"].dt.strftime("%Y-%m")
df["Power"] = df["Engine"].astype(str).map(lambda e: "Petrol or other (cc)" if e.isdigit() else e)
df["Year"] = df["Model Year"].astype(str)
cards([("🚀","Launches",len(df)), ("🏭","Makes",df["Make"].nunique()), ("📅","Launch months",df["Month"].nunique())])
st.dataframe(df[["Name", "Expected Launch", "Expected Price"]], hide_index=True)
grid(df, ['count|Make||Launches by make', 'count|Month||Launches by month', 'pie|Power||Powertrain mix', 'pie|Year||Model years', 'heat|Month|Make|Make timing', 'share|Make|Power|Powertrain by make', 'share|Month|Power|Powertrain by month', 'count|Engine||Engine details'])
