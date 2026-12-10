from data_loader import *
header("Fuel types", "Electric and other fuels")
df = prep(filtered(st.radio("Vehicle", ["Car", "Bike"], horizontal=True)))
kpis(df)
grid(df, ['pie|Fuel||Fuel share', 'median|Fuel|Price (PKR)|Price by fuel', 'median|Fuel|Mileage (KM)|Mileage by fuel', 'median|Fuel|Model Year|Model year by fuel', 'share|City|Fuel|Fuel by city', 'share|Age band|Fuel|Fuel by age group', 'heat|Fuel|Make|Makes by fuel', 'share|Price band|Fuel|Fuel by budget'])
