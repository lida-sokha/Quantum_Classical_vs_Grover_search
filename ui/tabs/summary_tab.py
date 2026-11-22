import streamlit as st


def render(s, r):
    st.dataframe({
        "Item": ["List size N", "Target(s)", "Noise", "Shots",
                 "Classical queries (this run)", "Classical queries (average)",
                 "Grover iterations used", "Best iterations (theory)",
                 "Grover success (measured)"],
        "Value": [str(v) for v in [
            s.N, ", ".join(map(str, s.targets)), s.noise_name, s.shots,
            r.classical["queries"], f"{r.row['classical_avg']:.1f}",
            s.iters, s.opt, f"{r.p_success:.1%}"]],
    }, hide_index=True, width="stretch")
    st.write(
        f"With a list of {s.N} items, classical search needed {r.classical['queries']} "
        f"queries this time ({r.row['classical_avg']:.1f} on average). Grover used "
        f"{s.iters} oracle queries and found the target {r.p_success:.0%} of the time "
        f"under '{s.noise_name.lower()}' noise.")
    if s.iters != s.opt:
        st.caption(f"The best iteration count is {s.opt}. You used {s.iters}.")