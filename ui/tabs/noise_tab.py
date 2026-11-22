import streamlit as st
from ui import plots
from ui.config import NOISE_LEVELS
from ui.services import grover_probs


def render(s, r):
    st.write("Noise adds random errors to each gate. Here the same search runs "
             "at different noise levels.")
    runs = [(name, p, *grover_probs(s.n, s.targets, s.iters, s.shots, p))
            for name, p in NOISE_LEVELS.items()]
    plots.noise_curve([x[1] for x in runs], [x[3] for x in runs])

    cols = st.columns(3)
    for col, i in zip(cols, (0, 2, 4)):          # none, medium, very high
        name, _, probs, success = runs[i]
        with col:
            plots.probs_chart(probs, s.targets, f"{name}: {success:.0%} success",
                              figsize=(4, 2.6))