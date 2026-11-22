import streamlit as st
from ui import plots


def render(s, r):
    left, right = st.columns(2)
    with left:
        st.markdown("**Classical: checks one item at a time**")
        plots.classical_grid(s.N, r.classical, s.targets)
        st.caption("Orange = checked and not a match. Green = found. Grey = never checked.")
        with st.expander("Show every step"):
           st.dataframe(r.classical["trace"], width="stretch")
    with right:
        st.markdown("**Grover: boosts the target using quantum states**")
        plots.probs_chart(r.probs, s.targets)
        st.caption("Each bar is how often an item came out when measured. "
                   "Green = target. A tall green bar means Grover found it.")
        with st.expander("Show the quantum circuit"):
            plots.show_circuit(s.n, s.targets, s.iters)