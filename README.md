# Pakistan Auto Market Insights

An interactive Streamlit dashboard by Gallup Pakistan Digital Analytics that explores about 93,000 used car and bike ads listed on PakWheels. It covers market overviews, price tools, comparisons and a price estimator.

> **Disclaimer:** This is an independent project, not an official PakWheels product. All prices are **asking prices from ads**, not selling prices. The listing data belongs to its respective owners.

## Pages

| Group | Page | What it does |
|---|---|---|
| Market | Executive Summary | Key numbers, five findings with graphs, and used-vs-new price checks |
| Market | Home | Overview graphs, province map and key insights |
| Market | Market Scorecard | Compares two provinces, cities, makes or models measure by measure |
| Market | Cars / Bikes | Makes, models, prices, fuel, transmission, assembly and features |
| Market | Cities & Fuel | City comparison and fuel type analysis |
| Market | New & Upcoming | New vs used prices and upcoming launches |
| Buyer tools | Best Year to Buy | Shows where one model year newer costs much more |
| Buyer tools | Insights | Good deals, price guidance, city price gaps, low supply, affordability, electric and hybrid listings, brand share |
| Buyer tools | Price Predictor | AI price estimate, market prices, mileage and depreciation |
| Buyer tools | Find a Vehicle | Search by budget or browse and download ads |
| Buyer tools | Compare | Compare models, or view one brand in detail |
| Data | Data Quality | Flagged ads and missing values |

## Run locally

```bash
git clone https://github.com/GallupPakistan/Parkwheels-Dashboard.git
cd Parkwheels-Dashboard
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`. The first load reads the Excel file and may take several seconds.

## Project structure

```
app.py              menu and page navigation
data_loader.py      data loading, filters, KPI cards and chart helpers
pages/              the sidebar pages
views/              the sections shown inside the merged pages
data/               PakWheels_Dashboard_Data.xlsx
.streamlit/         theme settings
```

## Data

`data/PakWheels_Dashboard_Data.xlsx` has these sheets:

- **Used Ads:** about 93,000 car and bike ads
- **New Prices:** new vehicle prices
- **Upcoming:** upcoming launches, without prices (new prices are ex-factory, without registration and taxes)
- **Price History** and **Weekly Runs:** empty, so there are no trend or selling-speed insights yet

To update the data, replace the Excel file with the new `output/PakWheels_Dashboard_Data.xlsx` from the weekly script
(same sheet and column names), then restart the app. The app automatically:

- shows only ads with **Status = Active** (sold or removed ads stay in the file for history but are left out),
- uses only the **latest date** in New Prices and Upcoming, so a model is never counted twice,
- treats "Unknown" assembly, registration, colour and body type as blank.

## AI price predictor

Separate gradient boosting models (scikit-learn) estimate car and bike asking prices. On ads held out from training, the typical error was about 6% for cars and 8.6% for bikes. The bike model was only slightly better than a simple median, and the estimates ignore vehicle condition.

## Limitations

- The data shows what is **listed**, not what sells, so it says nothing about demand or selling speed.
- Flagged ads are hidden by default on most pages.
- Differences between cities or brands can come from a different mix of models.
- Small groups give less reliable results, and the dashboard warns where it can.

## Built with

Python, Streamlit, pandas, Plotly, scikit-learn
