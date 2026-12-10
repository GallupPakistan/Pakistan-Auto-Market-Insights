import runpy
from pathlib import Path
import streamlit as st

views = {'Cities': '4_city_analysis', 'Fuel types': '10_fuel_types'}
names = list(views)
pick = st.radio("View", names, horizontal=True) if len(names) > 1 else names[0]
runpy.run_path(str(Path(__file__).parent.parent / "views" / f"{views[pick]}.py"))
