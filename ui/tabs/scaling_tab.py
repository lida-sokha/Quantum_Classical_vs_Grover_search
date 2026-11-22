import streamlit as st
from core import analysis as A
from ui import plots


def render(s, r):
    st.write("Classical search grows in step with the list size N. "
             "Grover grows with √N, so the gap widens as the list grows.")
    sizes = [2 ** k for k in range(2, 11)]
    rows = A.scaling(sizes, s.M)
    plots.scaling_chart(sizes, rows)
    st.dataframe(rows, width="stretch")
    st.caption("Counts oracle queries only. Simulated run time is not compared, "
               "because simulating a quantum computer is slow.")