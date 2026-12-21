import re
from data_loader import *
header("Upcoming launches", "Expected launches. No prices announced in this file.")
df = load("Upcoming").sort_values("Launch Month")
df.attrs["unit"] = "launches"
df["Month"] = df["Launch Month"].dt.strftime("%Y-%m")
# Engine holds a fuel type (Electric, PHEV ...) or an engine size (1500, 1.5L) for petrol/diesel-style engines
df["Power"] = df["Engine"].astype(str).map(lambda e: "Petrol or other engine" if re.match(r"^\d", e) else e)
df["Year"] = df["Model Year"].astype(str)
this_month = pd.Timestamp.now().to_period("M").to_timestamp()
due = df["Launch Month"] < this_month
df["Status"] = due.map({True: "Expected date passed", False: "Upcoming"})
scraped = load("Upcoming")["Date"].max()
cards([("🚀","Launches",len(df)), ("🏭","Makes",df["Make"].nunique()), ("📅","Launch months",df["Month"].nunique()),
       ("⏰","Expected date passed",int(due.sum()))])
st.caption(f"List taken from PakWheels on {scraped:%d %b %Y}." + (
    f" {int(due.sum())} launches had an expected month before this month; they may have launched or been delayed, "
    "and the next monthly update will move launched models to New Prices." if due.any() else ""))
st.dataframe(df[["Name", "Expected Launch", "Status", "Engine", "Expected Price"]], hide_index=True)
grid(df, ['count|Make||Launches by make', 'count|Month||Launches by month', 'pie|Power||Powertrain mix', 'pie|Year||Model years', 'heat|Month|Make|Make timing', 'share|Make|Power|Powertrain by make', 'share|Month|Power|Powertrain by month'])
