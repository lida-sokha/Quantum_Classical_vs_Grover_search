import streamlit as st


def render():
    from ui.results_panel import render_results   # imported only on this page

    settings = st.session_state.settings
    if (
        settings is None
        or not hasattr(settings, "shots")
        or settings.iters is None
    ):
        st.session_state.current_page = 1
        st.rerun()

    render_results(settings)