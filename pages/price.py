import runpy
from pathlib import Path
import streamlit as st

views = {'AI estimate': '18_ai_price_predictor', 'Market prices': '5_price_checker', 'Mileage': '15_mileage_analysis', 'Depreciation': '14_depreciation'}
names = list(views)
pick = st.radio("View", names, horizontal=True) if len(names) > 1 else names[0]
runpy.run_path(str(Path(__file__).parent.parent / "views" / f"{views[pick]}.py"))
