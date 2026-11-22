"""Cached calls into the core/ modules, so sliders stay fast."""
import numpy as np
import streamlit as st

from core import grover as G, noise as Nz


@st.cache_data(show_spinner=False)
def grover_probs(n, targets, iters, shots, p):
    """Run Grover. Returns (probability of each item, success probability)."""
    counts = Nz.run(G.build(n, list(targets), iters), shots, p)
    probs = np.zeros(2 ** n)
    for bits, c in counts.items():
        probs[int(bits, 2)] = c / shots
    return probs, float(sum(probs[t] for t in targets))


@st.cache_data(show_spinner=False)
def grover_trace(n, targets, max_iters):
    """Probabilities after 0..max_iters Grover iterations."""
    return G.process_trace(n, list(targets), max_iters)