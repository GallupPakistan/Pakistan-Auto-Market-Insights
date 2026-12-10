from data_loader import *
header("Bikes", "Used bike listings")
df = prep(filtered("Bike"))
kpis(df)
grid(df, ['count|Name||Most listed bikes', 'median|Make|Price (PKR)|Price level of top makes', 'count|Engine (CC)||Engine sizes', 'pie|Bike Engine Type||Engine type', 'line|Model Year|Price (PKR)|Price by model year', 'count|Mileage band||Mileage groups', 'median|City|Price (PKR)|Price in top cities', 'share|Make|Fuel|Fuel mix by make'])
