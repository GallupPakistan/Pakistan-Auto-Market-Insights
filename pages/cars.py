import runpy
from pathlib import Path
import streamlit as st

views = {'Cars': '2_cars', 'Local vs imported': '17_local_vs_imported', 'Features': '11_features'}
names = list(views)
pick = st.radio("View", names, horizontal=True) if len(names) > 1 else names[0]
runpy.run_path(str(Path(__file__).parent.parent / "views" / f"{views[pick]}.py"))
