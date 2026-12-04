"""Cached calls into the core/ modules, so sliders stay fast."""

import numpy as np
import streamlit as st

from core import grover as G, noise as Nz


@st.cache_data(show_spinner=False)
def grover_probs(n, targets, iters, shots, p, noisy_gates=("u", "cx")):
    """Run Grover with selected noise gates.

    Returns:
        Probability of each item and total target success probability.
    """

    # No noise level, or no gates selected ideal simulation.
    # Pass the default gate list so the noise code never gets an empty list.
    if p == 0 or not noisy_gates:
        p = 0.0
        noisy_gates = ("u", "cx")

    counts = Nz.run(
        G.build(n, list(targets), iters),
        shots=shots,
        p=p,
        noisy_gates=noisy_gates,
    )

    probs = np.zeros(2 ** n)

    for bits, count in counts.items():
        # Remove spaces from bitstrings if present
        item = int(bits.replace(" ", ""), 2)
        probs[item] = count / shots

    success = float(sum(probs[t] for t in targets))

    return probs, success


@st.cache_data(show_spinner=False)
def grover_trace(n, targets, max_iters):
    """Probabilities after 0..max_iters Grover iterations."""

    return G.process_trace(n, list(targets), max_iters)