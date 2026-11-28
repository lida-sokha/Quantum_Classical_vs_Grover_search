"""All drawing code. Each function draws straight into the Streamlit page."""
import numpy as np
import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from qiskit import QuantumCircuit

from core import grover as G
from ui.config import CLASSICAL, QUANTUM, HIT, MUTED


def _show(fig):
    st.pyplot(fig)
    plt.close(fig)


def _clean(ax):
    ax.spines[["top", "right"]].set_visible(False)


def probs_chart(probs, targets, title="", figsize=(6, 3)):
    """Bar chart of the chance of each item. Targets are green."""
    fig, ax = plt.subplots(figsize=figsize)
    colors = [HIT if i in targets else QUANTUM for i in range(len(probs))]
    ax.bar(range(len(probs)), probs * 100, color=colors, width=0.9)
    ax.set_ylim(0, 100)
    ax.set_ylabel("Chance of this result (%)")
    ax.set_xlabel("Item number")
    ax.set_title(title, fontsize=10)
    ax.set_xticks(sorted(targets) if len(probs) > 32 else range(len(probs)))
    _clean(ax)
    _show(fig)


def classical_grid(N, classical, targets):
    """Grid of boxes: which items classical search checked."""
    cols = min(N, 16)
    grid = np.zeros(N, dtype=int)             # 0 not checked
    for step in classical["trace"]:
        grid[step["index"]] = 1               # 1 checked, no match
    if classical["found"] is not None:
        grid[classical["found"]] = 2          # 2 found
    for t in targets:
        if grid[t] == 0:
            grid[t] = 3                       # 3 target never reached
    grid = grid.reshape(-1, cols)

    fig, ax = plt.subplots(figsize=(6, max(1.2, grid.shape[0] * 0.4)))
    ax.imshow(grid, cmap=ListedColormap([MUTED, CLASSICAL, HIT, "#8bc9a3"]),
              vmin=0, vmax=3)
    if N <= 64:
        for i in range(N):
            ax.text(i % cols, i // cols, i, ha="center", va="center", fontsize=8,
                    color="white" if grid.flat[i] in (1, 2) else "black")
    ax.axis("off")
    _show(fig)


def iteration_curve(trace, k, opt):
    """Success vs iterations, with the current slider position marked."""
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot([t["iter"] for t in trace], [t["p_target"] * 100 for t in trace],
            color=QUANTUM, marker="o")
    ax.axvline(opt, color=HIT, linestyle="--", label=f"Best = {opt}")
    ax.plot([k], [trace[k]["p_target"] * 100], "o", color=CLASSICAL, markersize=10)
    ax.set_xlabel("Grover iterations")
    ax.set_ylabel("Success chance (%)")
    ax.set_ylim(0, 100)
    ax.legend()
    _clean(ax)
    _show(fig)



def noise_curve(noise_values, success_by_n):
    """Compare noise effects for 3, 4, and 5 qubits."""

    fig, ax = plt.subplots(figsize=(8, 4))

    for n, successes in success_by_n.items():
        ax.plot(
            noise_values,
            [success * 100 for success in successes],
            marker="o",
            linewidth=2,
            label=f"n = {n} ({2**n} items)"
        )

    ax.set_title("Effect of Quantum Noise on Grover Search")
    ax.set_xlabel("Noise probability")
    ax.set_ylabel("Success probability (%)")

    ax.set_ylim(0, 100)
    ax.legend()
    ax.grid(alpha=0.25)

    _clean(ax)
    _show(fig)



def scaling_chart(sizes, rows):
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot(sizes, [r["classical_avg"] for r in rows], color=CLASSICAL,
            marker="o", label="Classical (average)")
    ax.plot(sizes, [r["classical_worst"] for r in rows], color=CLASSICAL,
            linestyle="--", label="Classical (worst case)")
    ax.plot(sizes, [r["grover"] for r in rows], color=QUANTUM, marker="o",
            label="Grover")
    ax.set_xscale("log", base=2)
    ax.set_yscale("log")
    ax.set_xlabel("List size N")
    ax.set_ylabel("Queries")
    ax.legend()
    _clean(ax)
    _show(fig)


def show_circuit(n, targets, iters):
    """Circuit with Oracle and Diffusion drawn as single blocks."""
    shown = min(iters, 4)
    qc = QuantumCircuit(n, n)
    qc.h(range(n))
    for _ in range(shown):
        qc.append(G.oracle(n, list(targets)).to_gate(label="Oracle"), range(n))
        qc.append(G.diffusion(n).to_gate(label="Diffusion"), range(n))
    qc.measure(range(n), range(n))
    try:
        _show(qc.draw("mpl", fold=-1))
    except Exception:
        st.code(str(qc.draw("text")))
    if iters > shown:
        st.caption(f"Only the first {shown} of {iters} iterations are drawn. "
                   "The Oracle + Diffusion pair repeats.")