"""Step 1: the settings form. Returns a Settings object."""
import numpy as np
import streamlit as st

from core import grover as G
from ui.config import NOISE_LEVELS
from ui.models import Settings


def render_setup() -> Settings:
    with st.container(border=True):
        st.subheader("Step 1. Set up the search")
        c1, c2 = st.columns([1, 2])

        with c1:
            n = st.slider("List size (qubits)", 2, 8, 4, key="n",
                          help="A list of N items needs n qubits, where N = 2ⁿ.")
            N = 2 ** n
            st.caption(f"The list has **{N} items**, numbered 0 to {N - 1}.")

        with c2:
            if "targets" not in st.session_state:
                st.session_state.targets = [N // 3]
            st.session_state.targets = [t for t in st.session_state.targets if t < N]

            def pick_random():
                st.session_state.targets = [int(np.random.randint(2 ** st.session_state.n))]

            t1, t2 = st.columns([4, 1], vertical_alignment="bottom")
            t1.multiselect("Item to find (the target)", list(range(N)), key="targets",
                           help="Item numbers start at 0. You can pick more than one.")
            t2.button("Random", on_click=pick_random, width="stretch")

        targets = tuple(sorted(st.session_state.targets))
        if not targets:
            st.info("Pick at least one target item to start.")
            st.stop()

        M = len(targets)
        opt = G.optimal_iters(N, M)

        c3, c4 = st.columns(2)
        with c3:
            noise_name = st.select_slider(
                "Quantum noise", list(NOISE_LEVELS), "None (ideal)",
                help="Real quantum computers make small errors. Higher noise = more errors.")
        with c4:
            if st.toggle("Use the best number of Grover iterations", value=True):
                iters = opt
                st.caption(f"Best number for this problem: **{opt}**")
            else:
                iters = st.slider("Grover iterations", 0, 3 * opt, opt,
                                  help=f"Best is {opt}. Too many makes the result worse.")

        with st.expander("Advanced"):
            shots = st.select_slider("Shots (number of quantum runs)",
                                     [512, 1024, 2048, 4096], 2048)

    if M >= N / 2:
        st.warning("Half or more of the items are targets. Grover search does not "
                   "help much here, because a random guess already works well.")

    return Settings(n=n, N=N, targets=targets, M=M, opt=opt, iters=iters,
                    shots=shots, noise_name=noise_name,
                    noise_p=NOISE_LEVELS[noise_name])