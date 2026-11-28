import streamlit as st

from core import classical as C
from ui.setup_panel import render_setup
from ui.results_panel import render_results
from ui.tabs import side_by_side, grover_steps, noise_tab, scaling_tab, summary_tab

st.set_page_config(page_title="Classical vs Grover Search", layout="wide")
st.title("Classical vs Quantum (Grover) Search")
st.write("Both methods look for the same hidden item in the same list. "
         "Set up the problem below, then compare how each one finds it.")

# Step 1: user choices
settings = render_setup()              

# ---- Choose the classical method
with st.container(border=True):
    method = st.selectbox("Classical method to compare with",
                          C.available_methods(settings.M),
                          help="Pick how the classical search looks for the target.")
    info = C.METHODS[method]
    st.caption(f"**{info['big_o']}**. {info['about']}")
    if info["note"]:
        st.info(info["note"])
    if info["random"]:
        st.button("Try another random order",
                  on_click=lambda: st.session_state.update(seed=st.session_state.get("seed", 0) + 1))

settings.classical_method = method                  
settings.seed = st.session_state.get("seed", 0)

 # Step 2: run both searches
results = render_results(settings)     

st.subheader("Step 3. See how each method works")
tabs = st.tabs(["Side by side", "How Grover works", "Noise", "Bigger lists", "Summary"])
for tab, page in zip(tabs, [side_by_side, grover_steps, noise_tab, scaling_tab, summary_tab]):
    with tab:
        page.render(settings, results)