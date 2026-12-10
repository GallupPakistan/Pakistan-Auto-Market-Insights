import runpy
from pathlib import Path
import streamlit as st

views = {'Models': '9_model_compare', 'Brand report': '16_brand_report'}
names = list(views)
pick = st.radio("View", names, horizontal=True) if len(names) > 1 else names[0]
runpy.run_path(str(Path(__file__).parent.parent / "views" / f"{views[pick]}.py"))
