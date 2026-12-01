import streamlit as st
from ui.results_panel import render_results


def render():
    settings = st.session_state.settings

    # Missing, stale from an older version, or Grover setup not finished yet
    if (
        settings is None
        or not hasattr(settings, "shots")
        or settings.iters is None
    ):
        st.session_state.current_page = 1
        st.rerun()

    render_results(settings)