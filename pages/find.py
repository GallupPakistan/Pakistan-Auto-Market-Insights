import runpy
from pathlib import Path
import streamlit as st

views = {'By budget': '13_budget_finder', 'Search ads': '7_ad_explorer'}
names = list(views)
pick = st.radio("View", names, horizontal=True) if len(names) > 1 else names[0]
runpy.run_path(str(Path(__file__).parent.parent / "views" / f"{views[pick]}.py"))
