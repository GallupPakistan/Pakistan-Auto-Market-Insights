from data_loader import *

header("Best year to buy", "See where one model year newer costs much more")
st.warning("Based on asking prices of different vehicles listed now. A big jump may come from a facelift, new generation "
           "or different variant. It does not show future resale value or vehicle condition.")
df = prep(load())
df = df[df["Check Flag"].isna()].dropna(subset=["Price (PKR)", "Model Year"])
kind = st.radio("Vehicle", ["Car", "Bike"], horizontal=True)
df = df[df["Vehicle Class"].str.contains(kind)]
df = df[df["Name"] == st.selectbox("Model", df["Name"].value_counts().index)]
variant = st.selectbox("Variant", ["All variants"] + list(df["Variant"].dropna().value_counts().index))
if variant != "All variants":
    df = df[df["Variant"] == variant]
start = st.slider("Oldest model year to consider", 1990, THIS_YEAR - 2, 2012)
df = df[df["Model Year"] >= start]
t = df.groupby("Model Year").agg(Ads=("Ad ID", "size"), Price=("Price (PKR)", "median"), Mileage=("Mileage (KM)", "median"))
t = t[t["Ads"] >= 10]
if len(t) < 3:
    st.info("Not enough ads. At least 3 model years need 10 ads each. Lower the oldest year, choose all variants or pick a more common model.")
    st.stop()
t.index = t.index.astype(int)
# only compare neighbouring years
next_year = t.index.to_series().diff() == 1
t["Extra cost"] = t["Price"].diff().where(next_year)
t["Extra %"] = (t["Price"].pct_change() * 100).where(next_year)
usual = t["Extra %"].median()

verdict = {}
for year in t.index:
    after = t["Extra %"].get(year + 1)
    if pd.isna(after):
        verdict[year] = "No next year to compare"
    elif after >= max(usual * 1.5, usual + 5):
        verdict[year] = "Good value: next year costs much more"
    elif after <= usual * .5:
        verdict[year] = "Consider the next year: small extra cost"
    else:
        verdict[year] = "Usual step to next year"
t["Verdict"] = pd.Series(verdict)

best = t[t["Verdict"].str.startswith("Good value")]
if len(best):
    year = int((t["Extra %"].reindex(best.index + 1)).idxmax()) - 1
    st.success(f"Look at {year}: typical price {money(t.at[year, 'Price'])}, while {year + 1} costs "
               f"{money(t.at[year + 1, 'Extra cost'])} more ({t.at[year + 1, 'Extra %']:.0f}%). "
               f"The usual step for this selection is {usual:.0f}%.")
else:
    st.info("No model year stands out. Prices rise fairly evenly, so choose by budget and condition.")

fig = px.bar(x=t.index.astype(str), y=t["Price"], text=[f"{v / 1e5:.1f} lac" for v in t["Price"]],
             labels={"x": "Model year", "y": "Median asking price (PKR)"})
fig.update_traces(textposition="outside", cliponaxis=False,
                  marker_color=["#1b7f4b" if v.startswith("Good") else "#8a94ad" for v in t["Verdict"]])
st.plotly_chart(fig)
st.caption("Green bars mark good value years.")
st.dataframe(t.reset_index().round({"Extra %": 1}), hide_index=True)
year = st.selectbox("Where to find this model year", t.index[::-1])
st.dataframe(df[df["Model Year"] == year].sort_values("Price (PKR)")[["Variant", "City", "Mileage (KM)", "Price (PKR)", "Ad Link"]],
             hide_index=True, column_config={"Ad Link": st.column_config.LinkColumn()})
