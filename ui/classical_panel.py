"""Step 1: the settings form. Returns a Settings object."""
import numpy as np
import streamlit as st

from core import grover as G
from core import classical as C          # adjust to wherever classical.py lives
from ui.models import Settings
from ui.styles import section_header


def render_setup() -> Settings | None:
    # ---------- Card 1: search space & targets ----------
    with st.container(key="card_search"):
        section_header(1, "Search space & targets")
        c1, c2 = st.columns([1, 2], gap="large")

        with c1:
            n = st.slider(
                "Qubits (n)", min_value=2, max_value=8, value=4, key="n",
                help="A list of N items needs n qubits, where N = 2ⁿ.",
            )
            N = 2 ** n
            st.caption(f"**{N} items** total (indexed `0` to `{N - 1}`)")

        with c2:
            if "targets" not in st.session_state:
                st.session_state.targets = [N // 3]
            st.session_state.targets = [t for t in st.session_state.targets if t < N]

            def pick_random():
                st.session_state.targets = [int(np.random.randint(2 ** st.session_state.n))]

            t1, t2 = st.columns([5, 1], vertical_alignment="bottom")
            t1.multiselect(
                "Target item(s)", options=list(range(N)), key="targets",
                help="Pick one or more item numbers to search for.",
            )
            t2.button("Random", on_click=pick_random, width="stretch")

    targets = tuple(sorted(st.session_state.targets))
    if not targets:
        st.info("Pick at least one target item to continue.")
        return None

    M = len(targets)
    opt = G.optimal_iters(N, M)

    st.write("")  # spacing

    # ---------- Card 2: classical method ----------
    with st.container(key="card_classical"):
        section_header(2, "Classical search method")

        methods = C.available_methods(M)

        # If the previous choice is no longer valid (e.g. M changed), reset it
        if st.session_state.get("classical_method") not in methods:
            st.session_state.classical_method = methods[0]

        c5, c6 = st.columns([1, 2], gap="large")

        with c5:
            method = st.selectbox(
                "Algorithm", options=methods, key="classical_method",
                help="The classical baseline that Grover will be compared against.",
            )
            info = C.METHODS[method]
            st.markdown(
                f'<span class="pill ok">{info["big_o"]}</span>',
                unsafe_allow_html=True,
            )

        with c6:
            st.markdown(f"**About:** {info['about']}")
            if info["note"]:
                st.caption(info["note"])

            m1, m2 = st.columns(2)
            m1.metric(
                "Expected queries", f"{C.expected_queries(method, N, M):.1f}",
                help="Average number of items checked.",
            )
            m2.metric(
                "Worst case", f"{C.worst_queries(method, N, M)}",
                help="Largest number of items the method might check.",
            )

    st.write("")

            
    return Settings(
        n=n, N=N, targets=targets, M=M, opt=opt,
        classical_method=method,
    )