from data_loader import *
header("Cars", "Used car listings")
df = prep(filtered("Car"))
kpis(df)
grid(df, ['count|Name||Most listed cars', 'median|Make|Price (PKR)|Price level of top makes', 'pie|Body Type||Body types', 'line|Model Year|Price (PKR)|Price by model year', 'line|Model Year|Mileage (KM)|Usage by model year', 'share|Make|Transmission|Automatic and manual by make', 'share|Make|Assembly|Local and imported by make', 'box|Body Type|Price (PKR)|Price spread by body type'])
