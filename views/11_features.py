from data_loader import *
header("Features", "Same model and year, so features compare fairly")
df = prep(filtered("Car"))
for col, label in [("Name", "Model"), ("Model Year", "Model year")]:
    df = df[df[col] == st.selectbox(label, df[col].value_counts().index, format_func=fmt)]
kpis(df)
st.caption("Small groups are not reliable.")
grid(df, ['median|Assembly|Price (PKR)|Price by assembly', 'median|Is Registered|Price (PKR)|Price by registration', 'median|Transmission|Price (PKR)|Price by transmission', 'median|Color Group|Price (PKR)|Price by colour', 'median|Variant|Price (PKR)|Price by variant', 'median|Mileage band|Price (PKR)|Price by mileage', 'pie|Variant||Variant mix', 'count|Color Group||Colour popularity'])
