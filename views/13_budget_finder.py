from data_loader import *
header("Budget finder", "What your money can buy, based on asking prices")
df = prep(load())
df = df[df["Check Flag"].isna()]
df = df[df["Vehicle Class"].str.contains(st.radio("Vehicle", ["Car", "Bike"], horizontal=True))]
budget = st.number_input("Your maximum budget (PKR)", min_value=20000, value=1500000, step=50000)
df = df[df["Price (PKR)"] <= budget]
if df.empty:
    st.info("No ads match. Change your selection.")
    st.stop()
kpis(df)
grid(df, ['count|Name||Models within budget', 'count|City||Where to buy', 'count|Make||Makes within budget', 'hist|Price (PKR)||Prices within budget', 'count|Age band||Age you can get', 'median|Name|Model Year|Model year by popular model', 'median|Name|Mileage (KM)|Mileage by popular model', 'pie|Fuel||Fuel choices'])
