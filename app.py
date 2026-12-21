import streamlit as st
st.set_page_config(page_title="Pakistan Auto Market Insights", page_icon="icon.png", layout="wide")
st.markdown("""<style>
[data-testid="stMainBlockContainer"]{padding-top:1rem}
[data-testid="stHeader"]{background:transparent;height:2.5rem}
[data-testid="stSidebar"]{background:#14214f}
[data-testid="stSidebar"] span{color:#fff}
[data-testid="stSidebar"] label p,[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p{color:#fff}
[data-testid="stSidebar"] [data-baseweb] span{color:#14214f}
[data-testid="stSidebarHeader"]{height:auto}
[data-testid="stSidebarHeader"] img{height:auto;width:100%;max-width:240px}
.hero{background:#14214f;border-bottom:6px solid #f5a817;border-radius:14px;padding:18px 28px;margin-bottom:16px}
.hero h1,.hero p{color:#fff;margin:0;padding:0}
.kpi{background:#fff;border-left:5px solid #14214f;border-radius:12px;padding:14px;margin-bottom:12px;min-height:100px;box-shadow:0 2px 6px #0002}
.kpi span{display:block;color:#456;font-size:.85rem}
.kpi b{font-size:1.35rem;color:#0b1a33}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-bottom:14px}
.kpis .kpi{margin:0;overflow-wrap:anywhere}
[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border-radius:14px}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] [data-testid="stSlider"] div{color:#fff}
[data-testid="stSidebar"] [data-testid="stSlider"] [data-baseweb] div{color:#fff}
[data-testid="stSidebar"] [data-baseweb="select"] div{color:#14214f}
</style>""", unsafe_allow_html=True)
st.logo("logo.png", size="large", icon_image="icon.png")
st.navigation({
    "Market": [st.Page("pages/executive.py", title="Executive Summary", icon="📌"),
        st.Page("pages/home.py", title="Home", icon="🏠"),
        st.Page("pages/scorecard.py", title="Market Scorecard", icon="📊"),
        st.Page("pages/cars.py", title="Cars", icon="🚗"),
        st.Page("pages/bikes.py", title="Bikes", icon="🏍️"),
        st.Page("pages/cities_fuel.py", title="Cities & Fuel", icon="🏙️"),
        st.Page("pages/new_upcoming.py", title="New & Upcoming", icon="🚀")],
    "Buyer tools": [st.Page("pages/best_year.py", title="Best Year to Buy", icon="🏆"),
        st.Page("pages/insights.py", title="Insights", icon="💡"),
        st.Page("pages/price.py", title="Price Predictor", icon="🤖"),
        st.Page("pages/find.py", title="Find a Vehicle", icon="🔎"),
        st.Page("pages/compare.py", title="Compare", icon="⚖️")],
    "Data": [st.Page("pages/quality.py", title="Data Quality", icon="✅")],
}, expanded=True).run()
