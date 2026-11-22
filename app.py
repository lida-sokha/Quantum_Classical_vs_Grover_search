import streamlit as st

from ui.setup_panel import render_setup
from ui.results_panel import render_results
from ui.tabs import side_by_side, grover_steps, noise_tab, scaling_tab, summary_tab

st.set_page_config(page_title="Classical vs Grover Search", layout="wide")
st.title("Classical vs Quantum (Grover) Search")
st.write("Both methods look for the same hidden item in the same list. "
         "Set up the problem below, then compare how each one finds it.")

settings = render_setup()              # Step 1: user choices
results = render_results(settings)     # Step 2: run both searches

st.subheader("Step 3. See how each method works")
tabs = st.tabs(["Side by side", "How Grover works", "Noise", "Bigger lists", "Summary"])
for tab, page in zip(tabs, [side_by_side, grover_steps, noise_tab, scaling_tab, summary_tab]):
    with tab:
        page.render(settings, results)