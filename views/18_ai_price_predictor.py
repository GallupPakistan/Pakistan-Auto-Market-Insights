import numpy as np
from sklearn.compose import make_column_transformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import TargetEncoder
from data_loader import *

NUM = ["Model Year", "Mileage (KM)", "Engine (CC)"]
CATS = {"Car": ["Make", "Model", "Variant", "Fuel", "Transmission", "Assembly", "Is Registered", "City"],
        "Bike": ["Make", "Model", "Fuel", "Bike Engine Type", "City"]}

def data(kind):
    d = load()
    d = d[d["Vehicle Class"].str.contains(kind) & d["Check Flag"].isna() & d["Price (PKR)"].notna()].copy()
    d[CATS[kind]] = d[CATS[kind]].fillna("Unknown").astype(str)
    return d

@st.cache_resource(show_spinner="Training the model...")
def train(kind):
    d, cats = data(kind), CATS[kind]
    tr, te = train_test_split(d, test_size=.2, random_state=1)
    model = make_pipeline(
        make_column_transformer((TargetEncoder(target_type="continuous", random_state=1), cats), remainder="passthrough"),
        HistGradientBoostingRegressor(max_iter=400, learning_rate=.08, random_state=1))
    model.fit(tr[cats + NUM], np.log(tr["Price (PKR)"]))
    pred, real = np.exp(model.predict(te[cats + NUM])), te["Price (PKR)"]
    keys = ["Make", "Model", "Model Year"]
    base = te[keys].join(tr.groupby(keys)["Price (PKR)"].median(), on=keys)["Price (PKR)"].fillna(tr["Price (PKR)"].median())
    error = lambda p: float(np.median(np.abs(p - real) / real) * 100)
    low, high = np.quantile(real / pred, [.1, .9])
    return model, {"error": error(pred), "rupees": float(np.median(np.abs(pred - real))),
                   "base": error(base), "low": low, "high": high, "tested": len(te)}

header("AI price predictor", "Estimated asking price for cars and bikes")
st.warning("This estimates asking prices, not selling prices. It does not know the vehicle's condition or accident history.")
kind = st.radio("Vehicle", ["Car", "Bike"], horizontal=True)
d, cats = data(kind), CATS[kind]
cols, row, match = st.columns(3), {}, d
for i, c in enumerate(cats):
    row[c] = cols[i % 3].selectbox(c, match[c].value_counts().index, key=f"{kind}_{c}")
    if c in ("Make", "Model", "Variant"):
        match = match[match[c] == row[c]]
row["Model Year"] = cols[0].selectbox("Model year", sorted(match["Model Year"].dropna().astype(int).unique(), reverse=True))
row["Mileage (KM)"] = cols[1].number_input("Mileage (KM)", 0, 1000000, 50000 if kind == "Car" else 15000, 1000)
cc = match["Engine (CC)"].median()
row["Engine (CC)"] = cols[2].number_input("Engine (CC), 0 if unknown", 0, 15000, 0 if pd.isna(cc) else int(cc), key=f"cc_{kind}_{row['Model']}") or np.nan

model, m = train(kind)
price = float(np.exp(model.predict(pd.DataFrame([row])[cats + NUM]))[0])
cards([("🤖", "Estimated price", money(price)), ("↔️", "Likely range", f"{money(price * m['low'])} to {money(price * m['high'])}"),
       ("🎯", "Typical error", f"{m['error']:.1f}%"), ("📏", "Simple median error", f"{m['base']:.1f}%")])
st.caption(f"Tested on {m['tested']:,} ads not used in training. Typical error is {money(m['rupees'])}. "
           "The range held about 80% of test prices. Unusual vehicles can be much further off.")
if len(match) < 20:
    st.warning(f"Only {len(match)} ads match this make and model, so the estimate is less reliable.")
st.subheader("Similar ads")
near = match.assign(gap=(match["Model Year"] - row["Model Year"]).abs()).sort_values("gap").head(10)
st.dataframe(near[["Make", "Model", "Model Year", "Mileage (KM)", "City", "Price (PKR)", "Ad Link"]], hide_index=True,
             column_config={"Ad Link": st.column_config.LinkColumn()})
