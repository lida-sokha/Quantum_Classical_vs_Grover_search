"""Step 2: run both searches and show the two result cards."""
import streamlit as st

from core import classical as C
from core import analysis as A
from ui.models import Settings, Results
from ui.services import grover_probs


def render_results(s: Settings) -> Results:
    classical = C.run_method(s.classical_method, s.N, s.targets, s.seed)
    probs, p_success = grover_probs(s.n, s.targets, s.iters, s.shots, s.noise_p)
    row = A.scaling([s.N], s.M)[0]
    row["classical_avg"] = C.expected_queries(s.classical_method, s.N, s.M)
    row["classical_worst"] = C.worst_queries(s.classical_method, s.N, s.M)

    st.subheader("Step 2. Results")
    left, right = st.columns(2)

    with left.container(border=True):
        st.markdown("#### :orange[Classical search]")
        a, b = st.columns(2)
        a.metric("Queries used", classical["queries"])
        b.metric("Success", "100%" if classical["found"] is not None else "Missed")
        st.caption(f"{s.classical_method}. Average for this size: "
                   f"{row['classical_avg']:.1f} queries, worst case: {row['classical_worst']}.")

    with right.container(border=True):
        st.markdown("#### :blue[Grover search]")
        a, b = st.columns(2)
        a.metric("Queries used", s.iters)
        b.metric("Success", f"{p_success:.0%}")
        st.caption("Checks all items at once with quantum states. "
                   "It can fail, so success is a probability.")

    if s.iters > 0 and classical["queries"] > s.iters:
        st.success(f"For this target, Grover used {s.iters} queries and classical used "
                   f"{classical['queries']}. Grover's success chance was {p_success:.0%}.")
    elif s.iters > 0:
        st.info(f"For this target, classical needed only {classical['queries']} "
                f"queries. Try other targets or a larger list to see the average case.")

    return Results(classical=classical, probs=probs, p_success=p_success, row=row)