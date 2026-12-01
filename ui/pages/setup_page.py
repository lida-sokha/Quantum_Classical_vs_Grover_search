
import streamlit as st

from ui.classical_panel import render_setup


def render():

    st.header("Step 1: Set Up Your Search")

    st.write(
        "Configure your search problem before comparing "
        "classical and quantum algorithms."
    )

    settings = render_setup()

    st.divider()

    if st.button(
        "Continue to Algorithms →",
        type="primary",
        use_container_width=True
    ):
        st.session_state.settings = settings
        st.session_state.results = None
        st.session_state.current_page = 2
        st.rerun()
