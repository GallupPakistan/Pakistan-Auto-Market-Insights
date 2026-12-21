from data_loader import *
header("Data quality", "Flags and blank values")
df = prep(load())
df["Flagged"] = df["Check Flag"].notna().map({True: "Flagged", False: "OK"})
df["Price filled"] = df["Price (PKR)"].notna().map({True: "Yes", False: "No"})
df["Flag %"] = df["Check Flag"].notna() * 100
df["Missing price %"] = df["Price (PKR)"].isna() * 100
# Variant does not exist for bikes, so it is only counted as blank for cars
df["Blank fields"] = df[["Area","Price (PKR)","Engine (CC)","Model Year"]].isna().sum(axis=1) + \
    (df["Variant"].isna() & df["Vehicle Class"].eq("Car"))
cards([("🗂️","Ads",f"{len(df):,}"), ("🚩","Flagged",f"{df['Check Flag'].notna().sum():,}"), ("❓","Missing price",f"{df['Price (PKR)'].isna().sum():,}")])
grid(df, ['count|Check Flag||Flag reasons', 'pie|Flagged||Flagged share', 'mean|Category|Flag %|Flag rate by category', 'mean|Province|Missing price %|Missing price rate by province', 'median|Check Flag|Price (PKR)|Price of flagged ads', 'count|Blank fields||Blank key fields per ad', 'pie|Price Status||Price status', 'heat|Category|Check Flag|Flags by category'])
