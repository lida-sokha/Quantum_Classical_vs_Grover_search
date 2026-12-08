"""Step 3: show both searches and compare them."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from qiskit import QuantumCircuit
from qiskit.circuit import Gate
import streamlit as st

from core import classical as C
from core import grover as G
from core.noise import prepare_noisy_circuit
from ui.config import NAVY, QUANTUM, PURPLE, BORDER, SECONDARY_TEXT, BAR_OFF, SLATE, NOISE_LEVELS
from ui.grover_cache import grover_probs
from ui.models import Settings
from ui.styles import section_header, callout


# ---------- small helpers ----------

def _theme() -> None:
    plt.rcParams.update({
        "figure.facecolor": "none", "axes.facecolor": "none", "savefig.transparent": True,
        "text.color": NAVY, "axes.labelcolor": SECONDARY_TEXT,
        "xtick.color": SECONDARY_TEXT, "ytick.color": SECONDARY_TEXT,
        "axes.edgecolor": BORDER, "grid.color": BORDER,
        "axes.spines.top": False, "axes.spines.right": False,
        "legend.frameon": False, "font.size": 10,
    })


def _plot(draw, xlabel, ylabel, title, size=(8, 3.2), legend=False):
    """Make a figure, let `draw(ax)` fill it, style it and show it."""
    fig, ax = plt.subplots(figsize=size)
    draw(ax)
    ax.set(xlabel=xlabel, ylabel=ylabel)
    ax.set_title(title, fontsize=11, color=NAVY, loc="left", fontweight="bold")
    ax.grid(axis="y", alpha=0.8)
    ax.set_axisbelow(True)
    if legend:
        ax.legend(fontsize=8)
    fig.tight_layout()
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def _metrics(items):
    """items: [(label, value) or (label, value, help), ...] in one row."""
    for col, (label, value, *h) in zip(st.columns(len(items)), items):
        col.metric(label, value, help=h[0] if h else None)


# ---------- tabs ----------

def _classical_tab(s, run, expected, worst):
    info = C.METHODS[s.classical_method]
    with st.container(key="card_classical_result"):
        section_header(1, s.classical_method)
        st.write(info["about"])
        if info["note"]:
            st.caption(info["note"])
        _metrics([("Complexity", info["big_o"]), ("Queries used", run["queries"]),
                  ("Average queries", f"{expected:.1f}"), ("Worst case", worst)])

        st.dataframe(pd.DataFrame(run["trace"]), hide_index=True, width="stretch")


def _grover_tab(s, probs, success, ideal):
    with st.container(key="card_grover_result"):
        section_header(2, "Grover search", alt=True)
        _metrics([("Iterations", s.iters, f"Optimal is {s.opt}."), ("Shots", s.shots),
                  ("Noisy gates", ", ".join(g.upper() for g in s.noisy_gates) or "none")])

        items = np.arange(s.N)
        colors = [QUANTUM if i in s.targets else BAR_OFF for i in items]

        def draw(ax):
            ax.bar(items, probs, color=colors)
            if s.N <= 32:
                ax.set_xticks(items)

        _plot(draw, "Item", "Measured probability", "Measurement result (targets in blue)")

        # ---------- Circuit ----------
        st.markdown("**Grover circuit**")
        qc = G.build(s.n, list(s.targets), s.iters, measure=True)

        fig = qc.draw(output="mpl", fold=20, idle_wires=False, scale=0.8)
        st.pyplot(fig, width="stretch")
        plt.close(fig)
        st.caption("The Grover circuit as built: superposition, then the oracle "
                   "and diffuser repeated for each iteration.")

def _noisy_circuit(qc, noisy_gates):
    """Copy of qc with a noise box after every gate that receives noise.
    1-qubit gates get a 'U noise' box, multi-qubit gates get a 'CX noise' box."""
    out = QuantumCircuit(*qc.qregs, *qc.cregs)
    for inst in qc.data:
        op, qubits = inst.operation, inst.qubits
        out.append(op, qubits, inst.clbits)
        if op.name in ("measure", "barrier"):
            continue
        k = len(qubits)
        if k == 1 and "u" in noisy_gates:
            out.append(Gate("U noise", 1, []), qubits)
        elif k >= 2 and "cx" in noisy_gates:
            out.append(Gate("CX noise", k, []), qubits)
    return out

def _noise_tab(s, ideal):
    with st.container(key="card_circuit_result"):
        section_header(3, "Noise")
        qc = G.build(s.n, list(s.targets), s.iters, measure=True)

        has_gates = bool(s.noisy_gates)
        shown = _noisy_circuit(qc, s.noisy_gates) if has_gates else qc

        fig = shown.draw(output="mpl", fold=20, idle_wires=False, scale=0.8)
        st.pyplot(fig, width="stretch")
        plt.close(fig)

        if not has_gates:
            st.caption("No noisy gates selected, so the circuit has no error boxes.")
        elif s.noise_p == 0:
            st.caption(
                "Noise boxes mark where errors would be added. "
                "The selected noise level is None (ideal), so no errors are applied."
            )
        else:
            st.caption(
                f"Noise is applied after the selected gates "
                f"({' + '.join(g.upper() for g in s.noisy_gates)}), "
                f"with depolarizing probability p = {s.noise_p}."
            )

        # ---------- Noise graph and table ----------
        gates = tuple(s.noisy_gates)
        gate_name = " + ".join(g.upper() for g in gates) if gates else "No noisy gates"

        rows = []
        plot_x = []
        plot_y = []

        for i, (name, p) in enumerate(NOISE_LEVELS.items()):
            # Only the noise level chosen in Step 2 is shown
            if abs(p - s.noise_p) > 1e-12:
                continue

            _, noisy = grover_probs(
                s.n, s.targets, s.iters, s.shots, p, gates
            )

            # p = 0 is the ideal baseline, so it is not drawn as a noisy point
            if p > 0:
                plot_x.append(i)
                plot_y.append(noisy * 100)

            rows.append({
                "Noise level": name,
                "Noise probability": p,
                "Gate configuration": gate_name,
                "Ideal success (%)": round(ideal * 100, 2),
                "Noisy success (%)": round(noisy * 100, 2),
                "Difference (%)": round((ideal - noisy) * 100, 2),
            })

        df = pd.DataFrame(rows)

        labels = [
            "None\n(ideal)" if p == 0 else f"{name}\n({p:g})"
            for name, p in NOISE_LEVELS.items()
        ]
        x = np.arange(len(labels))

        if set(gates) == {"u", "cx"}:
            line_color, marker = "#2563EB", "o"
        elif gates == ("u",):
            line_color, marker = "#24AF27", "^"
        elif gates == ("cx",):
            line_color, marker = "#8B5CF6", "s"
        else:
            line_color, marker = "#101B32", "o"

        targets = ", ".join(map(str, sorted(s.targets)))

        # Plain matplotlib look (white box, full frame, default fonts), not the dashboard theme.
        with plt.style.context("default"):
            fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)

            if len(plot_x):
                ax.plot(
                    plot_x,
                    plot_y,
                    marker + "-",
                    color=line_color,
                    label=f"{gate_name} noisy",
                )
                for px, py in zip(plot_x, plot_y):
                    ax.annotate(f"{py:.1f}%", (px, py), textcoords="offset points",
                                xytext=(0, 9), ha="center", fontsize=8)

            ax.axhline(
                ideal * 100,
                ls="--",
                color="#101B32",
                lw=1,
                label=f"Theoretical ideal ({ideal * 100:.2f}%)",
            )

            ax.axhline(
                100 / s.N,
                ls=":",
                color="#94A3B8",
                lw=1.2,
                label=f"Random guess (1/N = {100 / s.N:.2f}%)",
            )

            ax.set_title(
                f"Effect of gate noise on Grover search "
                f"(n = {s.n}, target = {targets}, "
                f"{s.iters} iterations, {s.shots} shots)",
                fontsize=9.5,
            )
            ax.set_xlabel("Noise level (depolarizing probability p)")
            ax.set_ylabel("Target success probability (%)")
            ax.set_xticks(x)
            ax.set_xticklabels(labels)
            ax.set_ylim(0, 105)
            ax.set_xlim(-0.2, len(labels) - 0.8)
            ax.grid(alpha=0.3)
            ax.legend(loc="best", fontsize=8)

            fig.tight_layout()
            st.pyplot(fig, width="stretch")
            plt.close(fig)

        st.dataframe(df, hide_index=True, width="stretch")
        st.caption(
            "The graph and table use the gate and noise level selected in Step 2. "
            "The dashed line shows theoretical ideal success; the dotted line "
            "shows random-guess probability."
        )


def _compare_tab(s, run, expected, worst, success, ideal):
    N, M, name = s.N, s.M, s.classical_method
    with st.container(key="card_compare_result"):
        section_header(4, "Classical vs Grover", alt=True)

        st.dataframe(pd.DataFrame({
            "": ["Queries (this run)", "Queries (average)", "Queries (worst)",
                 "Success probability", "Complexity"],
            name: [run["queries"], f"{expected:.1f}", worst,
                   "100%" if run["found"] is not None else "0%", C.METHODS[name]["big_o"]],
            "Grover": [s.iters, s.iters, s.iters, f"{success:.1%}", "O(√N)"],
        }), hide_index=True, width="stretch")

        col1, col2 = st.columns(2, gap="large")

        with col1:
            vals = [expected, worst, s.iters]

            def bars(ax):
                ax.bar(["Classical\n(average)", "Classical\n(worst)", "Grover"], vals,
                       color=[NAVY, SLATE, QUANTUM], width=0.55)
                for i, v in enumerate(vals):
                    ax.text(i, v, f"{v:.1f}".rstrip("0").rstrip("."), ha="center",
                            va="bottom", fontsize=9)

            _plot(bars, "", "Queries", "Queries needed", size=(5, 3.4))

        with col2:
            ks = range(0, max(3 * s.opt, 4) + 1)

            def curves(ax):
                ax.plot(ks, [C.success_within(name, N, M, k) for k in ks],
                        color=NAVY, linewidth=2, label="Classical")
                ax.plot(ks, [G.ideal_success(N, M, k) for k in ks],
                        color=QUANTUM, linewidth=2, label="Grover (ideal)")
                ax.scatter([s.iters], [success], color=PURPLE, s=70, zorder=5,
                           edgecolor="white", linewidth=1.5, label="Your Grover run")
                ax.set_ylim(0, 1.05)

            _plot(curves, "Queries / iterations", "Success probability",
                  "Success for the same number of queries", size=(5, 3.4), legend=True)

        st.caption(f"With {s.iters} queries a classical search would succeed with probability "
                   f"{C.success_within(name, N, M, s.iters):.1%}. Grover reached {success:.1%}.")

        ns = [k for k in range(2, 9) if M < 2 ** k]

        def scaling(ax):
            ax.plot(ns, [C.expected_queries(name, 2 ** k, M) for k in ns], marker="o",
                    color=NAVY, linewidth=2, label=f"{name} (average)")
            ax.plot(ns, [G.optimal_iters(2 ** k, M) for k in ns], marker="o",
                    color=QUANTUM, linewidth=2, label="Grover (optimal iterations)")
            ax.axvline(s.n, color=PURPLE, linestyle="--", alpha=0.8, label="Your n")
            ax.set_xticks(ns)

        _plot(scaling, "Qubits (n)", "Queries", f"How the cost grows (M = {M})", legend=True)

        if s.noise_p > 0:
            callout(f"<b>Noise lowered Grover's success</b> from {ideal:.1%} to {success:.1%}. "
                    "Deeper circuits (more iterations or qubits) collect more errors.", "purple")


# ---------- main ----------

def render_results(s: Settings) -> None:
    _theme()

    run = C.run_method(s.classical_method, s.N, s.targets, seed=0)
    expected = C.expected_queries(s.classical_method, s.N, s.M)
    worst = C.worst_queries(s.classical_method, s.N, s.M)

    with st.spinner("Running Grover simulation..."):
        probs, success = grover_probs(s.n, s.targets, s.iters, s.shots, s.noise_p, s.noisy_gates)
    ideal = G.ideal_success(s.N, s.M, s.iters)

    best = int(np.argmax(probs))
    hit = best in s.targets

    st.markdown("#### Summary")
    with st.container(key="summary"):
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Classical queries (this run)", run["queries"],
                  help=f"{s.classical_method}. Average is {expected:.1f}.")
        m2.metric("Grover oracle calls", s.iters, help="One oracle call per Grover iteration.")
        m3.metric("Grover success", f"{success:.1%}", delta_color="off",
                  delta=f"{(success - ideal) * 100:+.1f}% vs ideal" if s.noise_p > 0 else None)
        with m4.container(key="answer_hit" if hit else "answer_miss"):
            st.metric("Target", best)

    st.write("")
    t1, t2, t3, t4 = st.tabs(["Classical", "Grover", "Noise", "Comparison"])
    with t1:
        _classical_tab(s, run, expected, worst)
    with t2:
        _grover_tab(s, probs, success, ideal)
    with t3:
        _noise_tab(s, ideal)
    with t4:
        _compare_tab(s, run, expected, worst, success, ideal)