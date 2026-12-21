from data_loader import *
header("Price checker", "Typical asking price for a model")
st.warning("These are asking prices from ads, not actual selling prices. Results based on only a few matching ads may not be reliable.")
df = prep(load())
df = df[df["Check Flag"].isna() & df["Price (PKR)"].notna()]
for col in ["Vehicle Class", "Make", "Model"]:
    df = df[df[col] == st.selectbox(col, df[col].value_counts().index)]
year = st.selectbox("Model year", df["Model Year"].value_counts().index, format_func=fmt)
one = df[df["Model Year"] == year]
q = one["Price (PKR)"].quantile([.25, .5, .75])
cards([("🗂️","Matching ads",len(one)), ("⬇️","Lower quarter",money(q[.25])), ("💰","Median",money(q[.5])), ("⬆️","Upper quarter",money(q[.75]))])
if len(one) < 10:
    st.warning("Fewer than 10 ads match, so treat this range with care.")
st.caption("The graphs cover all years of the chosen model.")
grid(df, ['hist|Price (PKR)||Price distribution', 'line|Model Year|Price (PKR)|Value by model year', 'median|Mileage band|Price (PKR)|Price by mileage', 'median|City|Price (PKR)|Price by city', 'median|Variant|Price (PKR)|Price by variant', 'count|Model Year||Supply by year', 'count|City||Where to find it', 'pie|Color Group||Colours on offer'])
