from data_loader import *

header("Executive summary", "The findings worth discussing, with a suggested next step")
ads = load()
total_tracked = ads.attrs["total_tracked"]
ads = prep(ads)
ads = ads[ads["Check Flag"].isna()]
priced = ads.dropna(subset=["Price (PKR)"])
new = load("New Prices")

# 1. used vs new: cars match on make, model and variant; bikes on make and model
def key(d):
    text = lambda c: d[c].fillna("").astype(str).str.strip().str.lower()
    return text("Make") + "|" + text("Model") + "|" + text("Variant").where(~d[KIND].astype(str).str.contains("Bike"), "")

KIND = "Type"
new_price = new.assign(k=key(new)).groupby("k")["Price (PKR)"].median()
KIND = "Vehicle Class"
recent = priced[priced["Model Year"] >= 2025].assign(k=key)
used = recent.groupby("k").agg(Vehicle=("Name", "first"), Variant=("Variant", "first"), Type=("Vehicle Class", "first"),
                               Ads=("Ad ID", "size"), Used=("Price (PKR)", "median"))
used.loc[used["Type"].str.contains("Bike"), "Variant"] = ""
match = used[used["Ads"] >= 5].join(new_price.rename("New"), how="inner")
match["Used vs new %"] = (match["Used"] / match["New"] - 1) * 100
near = match[match["Used vs new %"] >= -5].sort_values("Used vs new %", ascending=False)

# 2. concentration, 3. value, 4. price spread within the same model, variant and year
counts = ads["Name"].value_counts()
half = int((counts.cumsum() < counts.sum() / 2).sum()) + 1
total = priced["Price (PKR)"].sum()
city_value = priced.groupby("City")["Price (PKR)"].sum().sort_values(ascending=False)
g = priced[priced["Model Year"] >= 2010].groupby(["Name", "Variant", "Model Year"])["Price (PKR)"]   # 2010+: old classics are priced by condition
spread = g.agg(Ads="size", Low=lambda s: s.quantile(.25), Typical="median", High=lambda s: s.quantile(.75))
spread = spread[spread["Ads"] >= 20]
spread["Spread %"] = ((spread["High"] - spread["Low"]) / spread["Typical"] * 100).round(1)
spread = spread.sort_values("Spread %", ascending=False)

cards([("📚", "Total ads tracked", f"{total_tracked:,}"), ("🗂️", "Ads analysed", f"{len(ads):,}"), ("💰", "Total asking value", f"PKR {total / 1e9:,.1f} billion"),
       ("🎯", "Models making half of ads", f"{half} of {len(counts):,}"), ("🔁", "Recent used at or near ex-factory", f"{len(near)} of {len(match)}")])

st.caption("Total ads tracked includes removed ads. The other figures use active ads without a Check Flag.")

st.subheader("Five findings")
above = int((match["Used vs new %"] > 0).sum())
wide = spread.iloc[0] if len(spread) else None
findings = [
    (f"{len(near)} of {len(match)} matched 2025-26 models are listed within 5% of the new ex-factory price or higher; {above} are above it.",
     "Ex-factory prices leave out registration and taxes, so compare with the on-road price before calling it a premium."),
    (f"Just {half} models make up half of all ads.", "Focus price guidance and stock decisions on these first."),
    (f"{city_value.index[0]} holds {city_value.iloc[0] / total:.0%} of total asking value.", "Review coverage in this city before smaller ones."),
    (f"The five most listed makes hold {ads['Make'].value_counts().head(5).sum() / len(ads):.0%} of ads.", "Track these brands closely."),
    (f"Widest price spread: {wide.name[0]} {wide.name[1]} {wide.name[2]:.0f}, with the middle half of prices spanning {wide['Spread %']:.0f}% of the median." if wide is not None else "No group is large enough to measure price spread.",
     "Offer buyers and sellers a price range for such models.")]
def style(f):
    f.update_layout(height=340, margin=dict(l=10, r=30, t=10, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    f.update_xaxes(automargin=True)
    f.update_yaxes(automargin=True)
    return f

def donut(labels, values):
    f = px.pie(names=labels, values=values, hole=.6, color_discrete_sequence=["#d9232e", "#14214f", "#e9a23b", "#c9cfdd"])
    f.update_traces(textinfo="percent", sort=False)
    return style(f).update_layout(legend=dict(orientation="h", y=-.05))

def bars(names, values, text):
    f = px.bar(x=values, y=names, orientation="h", text=text, color=names, color_discrete_sequence=px.colors.qualitative.Bold)
    f.update_traces(textposition="outside", cliponaxis=False)
    f.update_yaxes(autorange="reversed", title="")
    f.update_xaxes(visible=False, range=[0, max(values) * 1.25])
    return style(f).update_layout(showlegend=False)

charts = []
charts.append(donut(["Above ex-factory", "Up to 5% below", "More than 5% below"], [above, len(near) - above, len(match) - len(near)]))
charts.append(donut([f"Top {half} models", "All other models"], [counts.head(half).sum(), counts.iloc[half:].sum()]))
top = city_value.head(6)
charts.append(bars(list(top.index), list(top.values), [f"{v / total:.0%}" for v in top]))
makes = ads["Make"].value_counts()
charts.append(bars(list(makes.head(5).index) + ["All others"], list(makes.head(5)) + [makes.iloc[5:].sum()],
                   [f"{v / len(ads):.0%}" for v in list(makes.head(5)) + [makes.iloc[5:].sum()]]))
s5 = spread.head(5)
charts.append(bars([f"{n} {v} {y:.0f}" for n, v, y in s5.index], list(s5["Spread %"]), [f"{v:.0f}%" for v in s5["Spread %"]])
              if len(s5) else None)

titles = ["Recent used vs new (ex-factory) price", "Market concentration", "Asking value by city", "Share of ads by make", "Widest price spreads"]
cols = None
for i, (title, (fact, step), fig) in enumerate(zip(titles, findings, charts)):
    if i % 2 == 0:
        cols = st.columns(2) if i < 4 else [st.container()]
    with cols[i % 2 if i < 4 else 0], st.container(border=True):
        st.markdown(f"#### {title}")
        st.markdown(f"**{fact}**")
        if fig is not None:
            st.plotly_chart(fig, key=title)
        st.caption(f"➡️ Next step: {step}")

view = st.radio("Details", ["Used vs new", "Concentration", "Value on the market", "Price disagreement"], horizontal=True)
if view == "Used vs new":
    st.warning("Compares 2025 and newer used ads (at least 5) with matching new prices. New prices are ex-factory, without registration, "
               "taxes or freight, so a used car listed slightly above them is not necessarily sold at a premium. Specifications and name matching can also affect the gap.")
    best = near[(near["Ads"] >= 20) & (near["Used vs new %"] > 0)].head(8)
    if len(best):
        long = best.assign(Model=best["Vehicle"] + " " + best["Variant"].fillna("").astype(str)).melt("Model", ["New", "Used"], "Price type", "PKR")
        f = px.bar(long, x="PKR", y="Model", color="Price type", barmode="group", orientation="h", text=[f"{v / 1e5:.1f} lac" for v in long["PKR"]],
                   color_discrete_map={"New": "#14214f", "Used": "#d9232e"})
        f.update_traces(textposition="outside", cliponaxis=False)
        f.update_yaxes(autorange="reversed", automargin=True, title="")
        f.update_xaxes(range=[0, long["PKR"].max() * 1.2])
        st.markdown("**Recent used ads priced above ex-factory (at least 20 ads): new ex-factory price against typical used price**")
        st.plotly_chart(f.update_layout(height=560), key="premium")
    st.dataframe(near[["Vehicle", "Variant", "Type", "Ads", "Used", "New", "Used vs new %"]].round({"Used vs new %": 2}), hide_index=True)
elif view == "Concentration":
    top = counts.head(15)
    st.plotly_chart(px.bar(x=top.values, y=top.index, orientation="h", text=[f"{v / len(ads):.1%}" for v in top],
                           labels={"x": "Number of ads", "y": "Model"}).update_yaxes(autorange="reversed"))
elif view == "Value on the market":
    st.warning("Sum of asking prices, not sales or revenue. Duplicate ads or wrong prices can inflate it.")
    for col, series in [("City", city_value), ("Make", priced.groupby("Make")["Price (PKR)"].sum().sort_values(ascending=False))]:
        top = series.head(10)
        st.plotly_chart(px.bar(x=top.index, y=top / 1e9, text=[f"{v / total:.1%}" for v in top], title=f"Asking value by {col.lower()}",
                               labels={"x": col, "y": "PKR billion"}), key=col)
else:
    st.warning("Condition, mileage and city may explain a wide spread. Only 2010 and newer groups with at least 20 ads are shown.")
    st.dataframe(spread.head(25).reset_index(), hide_index=True)
