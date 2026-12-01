import streamlit as st

from ui.pages import grover_setup_page, setup_page, results_page
from ui.styles import apply_styles, hero, stepper

st.set_page_config(page_title="Classical vs Quantum Search", layout="wide")
apply_styles()

if "current_page" not in st.session_state:
    st.session_state.current_page = 1
if "settings" not in st.session_state:
    st.session_state.settings = None
if "results" not in st.session_state:
    st.session_state.results = None

hero(
    "Classical vs Quantum Search",
    "Compare a linear scan with Grover's algorithm on the same search problem.",
)
stepper(st.session_state.current_page, ["Setup Classical", "Setup Grover", "Results"])

page = st.session_state.current_page
if page == 1:
    setup_page.render()
elif page == 2:
    grover_setup_page.render()
elif page == 3:
    results_page.render()