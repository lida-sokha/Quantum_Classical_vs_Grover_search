
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from ui.config import NOISE_LEVELS
from ui.noise_probs import grover_probs
from core.noise import prepare_noisy_circuit
from core import grover as G


def render(s, r):

    st.header("Quantum Noise Simulation")

    st.write(
        "Explore how quantum gate errors affect Grover's Algorithm. "
        "This experiment uses the same qubits, target items, iterations, "
        "and shots selected in Step 1."
    )

    # --------------------------------
    # 1. Use the shared Step 1 settings
    # --------------------------------

    st.subheader("1. Current search settings")

    c1, c2, c3 = st.columns(3)

    c1.metric("Number of qubits", s.n)
    c2.metric("Search space", f"{s.N} items")
    c3.metric("Number of shots", s.shots)

    st.write(f"**Target item(s):** {', '.join(map(str, s.targets))}")
    st.write(f"**Grover iterations:** {s.iters}")

    # --------------------------------
    # 2. Select gates receiving noise
    # --------------------------------

    st.subheader("2. Select noisy gates")

    noisy_gates = st.multiselect(
        "Choose which gates receive noise:",
        options=["u", "cx"],
        default=["u", "cx"],
        format_func=lambda gate: {
            "u": "U gate (single-qubit)",
            "cx": "CX gate (two-qubit)"
        }[gate],
        key="noise_gates"
    )

    if "u" in noisy_gates:
        st.write("U gate: Single-qubit depolarizing error.")

    if "cx" in noisy_gates:
        st.write("CX gate: Two-qubit depolarizing error.")

    if not noisy_gates:
        st.info(
            "No gates selected. The simulation will run without "
            "gate noise, even when the noise probability is increased."
        )

    selected_gates = tuple(sorted(noisy_gates))

    # --------------------------------
    # 3. Build the shared Grover circuit
    # --------------------------------

    st.subheader("3. Grover quantum circuit")

    qc = G.build(
        s.n,
        list(s.targets),
        s.iters,
        measure=True
    )

    _, transpiled_circuit = prepare_noisy_circuit(
        qc,
        p=0.0,
        noisy_gates=selected_gates
    )

    with st.expander("Show the Grover circuit", expanded=True):

        fig = transpiled_circuit.draw(
            output="mpl",
            fold=20,
            idle_wires=False,
            scale=0.8
        )

        st.pyplot(fig, width="stretch")
        plt.close(fig)

        st.caption(
            "This is the Grover circuit for your Step 1 selection, "
            "transpiled into U and CX gates."
        )

        st.write("Transpiled gate counts:")
        st.json(dict(transpiled_circuit.count_ops()))

    # --------------------------------
    # 4. Run noise experiments
    # --------------------------------

    st.subheader("4. Run noise experiments")

    st.write(
        "Compare ideal Grover search (without noise) against noisy "
        "Grover search using the same problem settings and shot count."
    )

    run_experiment = st.button(
        "Run Noise Experiments",
        type="primary",
        use_container_width=True
    )

    if run_experiment:

        noise_names = list(NOISE_LEVELS.keys())
        noise_values = list(NOISE_LEVELS.values())

        results_table = []

        progress = st.progress(0)
        total_runs = len(noise_values) + 1
        completed = 0

        with st.spinner("Running Grover noise experiments..."):

            # Ideal baseline: no noise
            _, ideal_success = grover_probs(
                s.n,
                s.targets,
                s.iters,
                s.shots,
                0.0,
                selected_gates
            )

            completed += 1
            progress.progress(completed / total_runs)

            # Run each configured noise level
            for noise_name, p in zip(noise_names, noise_values):

                _, noisy_success = grover_probs(
                    s.n,
                    s.targets,
                    s.iters,
                    s.shots,
                    p,
                    selected_gates
                )

                results_table.append({
                    "Noise level": noise_name,
                    "Noise probability": p,
                    "Ideal success (%)": round(ideal_success * 100, 2),
                    "Noisy success (%)": round(noisy_success * 100, 2),
                    "Difference (%)": round(
                        (ideal_success - noisy_success) * 100, 2
                    )
                })

                completed += 1
                progress.progress(completed / total_runs)

        progress.empty()

        # --------------------------------
        # 5. Display comparison graph
        # --------------------------------

        st.subheader("5. Ideal vs noisy Grover success")

        df = pd.DataFrame(results_table)

        fig, ax = plt.subplots(figsize=(10, 5))

        ax.plot(
            df["Noise level"],
            df["Noisy success (%)"],
            marker="o",
            label="Noisy Grover"
        )

        ax.axhline(
            y=ideal_success * 100,
            linestyle="--",
            label="Ideal Grover (no noise)"
        )

        ax.set_xlabel("Noise level")
        ax.set_ylabel("Target success probability (%)")
        ax.set_title("Effect of Quantum Gate Noise on Grover Search")
        ax.set_ylim(0, 105)
        ax.grid(True, alpha=0.3)
        ax.legend()

        plt.xticks(rotation=20)
        plt.tight_layout()

        st.pyplot(fig, width="stretch")
        plt.close(fig)

        # --------------------------------
        # 6. Display results table
        # --------------------------------

        st.subheader("6. Experimental results")

        st.metric(
            "Ideal Grover success",
            f"{ideal_success * 100:.2f}%"
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download experimental results (CSV)",
            data=csv,
            file_name="grover_noise_results.csv",
            mime="text/csv"
        )

        # --------------------------------
        # 7. Explain limitations
        # --------------------------------

        st.subheader("7. Noise simulation limitations")

        st.warning(
            """
            **Limitation 1: No measurement error**

            This simulation models quantum gate errors but does not
            simulate measurement errors.

            **Limitation 2: Same error on every qubit**

            The same noise model is applied to every applicable qubit.
            Real quantum hardware can have different error rates
            for different qubits.
            """
        )

        st.success("Noise experiments completed successfully.")
