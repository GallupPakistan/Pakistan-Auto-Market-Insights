from data_loader import *
header("Data quality", "Flags and blank values")
df = prep(load())
df["Flagged"] = df["Check Flag"].notna().map({True: "Flagged", False: "OK"})
df["Price filled"] = df["Price (PKR)"].notna().map({True: "Yes", False: "No"})
df["Blank fields"] = df[["Area","Variant","Price (PKR)","Engine (CC)","Model Year"]].isna().sum(axis=1)
cards([("🗂️","Ads",f"{len(df):,}"), ("🚩","Flagged",f"{df['Check Flag'].notna().sum():,}"), ("❓","Missing price",f"{df['Price (PKR)'].isna().sum():,}")])
grid(df, ['count|Check Flag||Flag reasons', 'pie|Flagged||Flagged share', 'share|Category|Flagged|Flag rate by category', 'share|Province|Price filled|Missing price by province', 'median|Check Flag|Price (PKR)|Price of flagged ads', 'count|Blank fields||Blank key fields per ad', 'pie|Price Status||Price status', 'heat|Category|Check Flag|Flags by category'])
