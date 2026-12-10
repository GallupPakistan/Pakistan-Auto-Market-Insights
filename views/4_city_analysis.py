from data_loader import *
header("City analysis", "How cities differ. Model mix affects city prices.")
df = prep(filtered(st.radio("Vehicle", ["Car", "Bike"], horizontal=True)))
kpis(df)
grid(df, ['count|City||Most active cities', 'median|City|Price (PKR)|Asking price by city', 'median|City|Mileage (KM)|Mileage by city', 'median|City|Model Year|Model year by city', 'share|City|Price band|Budget mix by city', 'heat|City|Make|Popular makes by city', 'share|City|Age band|Vehicle age by city', 'count|Area||Busiest areas'])
