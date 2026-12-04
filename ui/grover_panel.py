"""Step 2: Grover settings (shots, iterations, noise)."""
import dataclasses
import streamlit as st

from ui.models import Settings
from ui.styles import section_header
from ui.config import NOISE_LEVELS, NOISY_GATE_OPTIONS


def render_setup_grover(settings: Settings) -> Settings | None:
    opt = settings.opt

    # ---------- Card 1: shots & iterations ----------
    with st.container(key="card_run"):
        section_header(1, "Shots & Grover iterations", alt=True)
        c1, c2 = st.columns(2, gap="large")

        with c1:
            shots = st.slider(
                "Measurement shots", min_value=256, max_value=8192,
                value=settings.shots, step=256,
                help="Number of times the quantum circuit is sampled.",
            )

        with c2:
            max_iters = max(1, 3 * opt)
            default_iters = (
                settings.iters
                if settings.iters is not None and settings.iters <= max_iters
                else opt
            )
            iters = st.slider(
                "Grover iterations", min_value=0, max_value=max_iters,
                value=default_iters,
                help=f"The optimal number for this setup is {opt}.",
            )
            if iters == opt:
                st.markdown('<span class="pill ok">Optimal</span>', unsafe_allow_html=True)
            elif iters < opt:
                st.markdown('<span class="pill mute">Under-amplified</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="pill warn">Overshooting</span>', unsafe_allow_html=True)

    st.write("")

    # ---------- Card 2: noise ----------
    # Pre-fill from saved settings (same pattern as the targets on page 1)
    if "noisy_gate_labels" not in st.session_state:
        st.session_state.noisy_gate_labels = [
            label for label, code in NOISY_GATE_OPTIONS.items()
            if code in settings.noisy_gates
        ]

    with st.container(key="card_noise"):
        section_header(2, "Quantum noise")
        c3, c4 = st.columns([1, 2], gap="large")

        # --- Left: how strong is the noise? ---
        with c3:
            noise_name = st.select_slider(
                "Noise level", options=list(NOISE_LEVELS),
                value=settings.noise_name,
                help="Simulates hardware errors during circuit execution.",
            )
            noise_p = NOISE_LEVELS[noise_name]
            if noise_p == 0:
                st.markdown('<span class="pill mute">Ideal simulation</span>', unsafe_allow_html=True)
            else:
                st.markdown(f'<span class="pill warn">p = {noise_p}</span>', unsafe_allow_html=True)

        # --- Right: which gates are noisy? ---
        with c4:
            st.multiselect(
                "Noisy gate(s)",
                options=list(NOISY_GATE_OPTIONS),
                key="noisy_gate_labels",
                disabled=(noise_p == 0),
                help="Pick which gate types receive errors. "
                     "Raise the noise level to enable this.",
            )

            # With no noise, no gate can be noisy
            if noise_p == 0:
                noisy_gates = ()
                st.caption("Raise the noise level to choose which gates are noisy.")
            else:
                noisy_gates = tuple(sorted(
                    NOISY_GATE_OPTIONS[g] for g in st.session_state.noisy_gate_labels
                ))
                if "u" in noisy_gates:
                    st.caption("**U gate:** single-qubit depolarizing error.")
                if "cx" in noisy_gates:
                    st.caption("**CX gate:** two-qubit depolarizing error.")

        # --- Bottom: summary ---
        st.divider()
        if noise_p == 0:
            st.caption("Ideal simulation: no noise is applied.")
        elif not noisy_gates:
            st.info("No gates selected, so the simulation will run without gate noise.")
        else:
            gates_txt = " + ".join(g.upper() for g in noisy_gates)
            st.markdown(
                f'<span class="pill warn">Noise p = {noise_p} on {gates_txt}</span>',
                unsafe_allow_html=True,
            )
            
    return dataclasses.replace(
        settings,
        iters=iters, shots=shots,
        noise_name=noise_name, noise_p=noise_p, noisy_gates=noisy_gates,
    )