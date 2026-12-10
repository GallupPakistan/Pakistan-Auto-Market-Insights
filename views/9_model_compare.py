from data_loader import *
header("Model compare", "Compare 2 or 3 models")
df = prep(load())
df = df[df["Check Flag"].isna()]
names = df["Name"].value_counts().index
pick = st.multiselect("Models", names, default=list(names[:3]), max_selections=3)
if len(pick) < 2:
    st.info("Choose at least 2 models.")
    st.stop()
df = df[df["Name"].isin(pick)]
kpis(df)
grid(df, ['box|Name|Price (PKR)|Price spread', 'median|Name|Mileage (KM)|Typical mileage', 'count|Name||Supply', 'share|Name|Age band|Age mix', 'share|Name|City|City mix', 'share|Name|Transmission|Transmission mix', 'heat|Name|Mileage band|Mileage groups', 'share|Name|Color Group|Colour mix'])
