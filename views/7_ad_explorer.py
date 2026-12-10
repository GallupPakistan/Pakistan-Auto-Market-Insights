from data_loader import *
header("Ad explorer", "Search single ads")
df = prep(filtered())
text = st.text_input("Search make, model or variant")
if text:
    df = df[(df["Name"] + " " + df["Variant"].fillna("").astype(str)).str.contains(text, case=False, regex=False)]
if df.empty:
    st.info("No ads match this search.")
    st.stop()
kpis(df)
st.dataframe(df.head(500), hide_index=True, column_config={"Ad Link": st.column_config.LinkColumn()})
st.download_button("Download CSV", df.to_csv(index=False), "ads.csv")
grid(df, ['hist|Model Year||Years in results', 'hist|Mileage (KM)||Mileage in results', 'count|Price band||Price groups', 'count|Variant||Common variants', 'pie|Color Group||Colours', 'heat|Age band|Mileage band|Age against mileage', 'median|Age band|Price (PKR)|Price by age group', 'pie|Is Registered||Registration'])
