import numpy as np
import streamlit as st
from ui import plots
from ui.noise_probs import grover_trace


def render(s, r):
    st.write("Grover starts with every item equally likely, then repeats two steps: "
             "the **oracle** marks the target, and the **diffusion** step boosts the "
             "marked item. Move the slider to watch the target grow.")
    max_it = 3 * s.opt
    trace = grover_trace(s.n, s.targets, max_it)
    k = st.slider("Iteration", 0, max_it, min(1, max_it))
    left, right = st.columns(2)
    with left:
        plots.probs_chart(np.array(trace[k]["probs"]), s.targets, f"After {k} iteration(s)")
    with right:
        plots.iteration_curve(trace, k, s.opt)
    st.caption("Success rises, peaks at the best iteration count, then falls again. "
               "More iterations is not always better.")