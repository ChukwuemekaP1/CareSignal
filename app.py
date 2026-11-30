"""CareSignal — application shell: global design and navigation."""

import streamlit as st

from src.ui import apply_design

st.set_page_config(
    page_title="CareSignal — Healthcare Pressure Intelligence",
    page_icon="💚",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_design()

pg = st.navigation(
    [
        st.Page("pages/0_Executive_Intelligence.py",
                title="Executive Intelligence", icon="🧭"),
        st.Page("pages/1_Regional_Pressure_Radar.py",
                title="Regional Pressure Radar", icon="📡"),
        st.Page("pages/2_Capacity_Recovery.py",
                title="Capacity & Recovery", icon="🏥"),
        st.Page("pages/3_Workforce_Sustainability.py",
                title="Workforce Sustainability", icon="🧑‍⚕️"),
        st.Page("pages/4_Resource_Efficiency_Outcomes.py",
                title="Resource Efficiency & Outcomes", icon="💰"),
        st.Page("pages/5_Evidence_Methodology.py",
                title="Evidence & Methodology", icon="📐"),
    ],
    position="sidebar",
)
pg.run()
