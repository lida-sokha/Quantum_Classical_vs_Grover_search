import streamlit as st
from ui.grover_panel import render_setup_grover


def render():
    base = st.session_state.settings
    if base is None or not hasattr(base, "shots"):   # missing or stale from an older version
        st.session_state.settings = None
        st.session_state.current_page = 1
        st.rerun()

    settings = render_setup_grover(base)
    st.write("")
    if st.button("Get the Result ", type="primary", disabled=settings is None, use_container_width=True):
        st.session_state.settings = settings
        st.session_state.current_page = 3
        st.rerun()