"""Global CSS and small HTML components for the dashboard."""
import streamlit as st

from ui.config import NAVY, QUANTUM, PURPLE, BORDER, SECONDARY_TEXT, MUTED, TARGET


def apply_styles() -> None:
    st.markdown(
        f"""
        <style>
        /* Tighter page */
        .block-container {{
            padding-top: 2rem;
            padding-left: 3rem;
            padding-right: 3rem;
            max-width: 100%;
        }}

        /* Hero banner */
        .hero {{
            background: linear-gradient(135deg, {NAVY} 0%, {QUANTUM} 65%, {PURPLE} 100%);
            border-radius: 16px;
            padding: 2rem 2.25rem;
            color: #F8FAFC;
            margin-bottom: 1.25rem;
        }}
        .hero h1 {{ margin: 0; padding: 0; font-size: 2rem; color: #F8FAFC; }}
        .hero p  {{ margin: .35rem 0 0; opacity: .85; font-size: 1rem; }}

        /* Stepper */
        .stepper {{ display: flex; gap: .75rem; margin-bottom: 1.25rem; }}
        .step {{
            flex: 1; display: flex; align-items: center; gap: .6rem;
            padding: .6rem .9rem; border-radius: 999px;
            border: 1px solid {BORDER}; background: #FFFFFF;
            color: {SECONDARY_TEXT}; font-weight: 500; font-size: .9rem;
        }}
        .step .dot {{
            width: 1.5rem; height: 1.5rem; border-radius: 50%;
            display: inline-flex; align-items: center; justify-content: center;
            background: {BORDER}; color: {SECONDARY_TEXT}; font-size: .8rem; font-weight: 700;
        }}
        .step.active {{ border-color: {QUANTUM}; color: {NAVY}; box-shadow: 0 0 0 3px {QUANTUM}22; }}
        .step.active .dot {{ background: {QUANTUM}; color: #FFFFFF; }}
        .step.done .dot {{ background: {PURPLE}; color: #FFFFFF; }}
        .step.done {{ color: {NAVY}; }}

        /* Cards (containers created with key="card_...") */
        [class*="st-key-card_"] {{
            background: #FFFFFF;
            border: 1px solid {BORDER};
            border-radius: 14px;
            padding: 1.25rem 1.5rem;
            box-shadow: 0 1px 2px rgba(16, 27, 50, .04);
        }}

        /* Section header with numbered badge */
        .sec-head {{ display: flex; align-items: center; gap: .75rem; margin-bottom: .75rem; }}
        .sec-badge {{
            width: 2rem; height: 2rem; border-radius: 10px; flex: none;
            display: flex; align-items: center; justify-content: center;
            background: {QUANTUM}; color: #FFFFFF; font-weight: 700;
        }}
        .sec-badge.alt {{ background: {PURPLE}; }}
        .sec-title {{ font-weight: 700; color: {NAVY}; line-height: 1.2; }}
        .sec-sub {{ color: {SECONDARY_TEXT}; font-size: .85rem; }}

        /* Metrics */
        [data-testid="stMetric"] {{
            background: #F8FAFC; border: 1px solid {BORDER};
            border-radius: 12px; padding: .75rem 1rem;
        }}
        [data-testid="stMetricLabel"] {{ color: {SECONDARY_TEXT}; }}
        [data-testid="stMetricValue"] {{ color: {NAVY}; }}

        /* Status pill */
        .pill {{
            display: inline-block; padding: .15rem .6rem; border-radius: 999px;
            font-size: .8rem; font-weight: 600;
        }}
        .pill.ok   {{ background: {QUANTUM}18; color: {QUANTUM}; }}
        .pill.warn {{ background: {PURPLE}18;  color: {PURPLE}; }}
        .pill.mute {{ background: {MUTED}30;   color: {SECONDARY_TEXT}; }}


        [class*="st-key-step_"] button {{
            border-radius: 999px;
            font-weight: 600;
        }}
        .st-key-step_1 button[kind="secondary"],
        .st-key-step_2 button[kind="secondary"]:not(:disabled) {{
            border-color: {PURPLE};
            color: {PURPLE};
        }}

        /* Callouts (replace st.success / st.info / st.warning) */
    .callout {{
            padding: .75rem 1rem; margin: .5rem 0; border-radius: 10px;
            border-left: 4px solid; color: {NAVY}; font-size: .95rem;
        }}
        .callout.blue   {{ border-color: {QUANTUM}; background: {QUANTUM}14; }}
        .callout.navy   {{ border-color: {NAVY};    background: {NAVY}0D; }}
        .callout.purple {{ border-color: {PURPLE};  background: {PURPLE}14; }}

        /* Tabs */
        .stTabs [data-baseweb="tab"] {{ font-weight: 600; }}

        /* Summary strip: colored top edge per metric */
        .st-key-summary [data-testid="stColumn"]:nth-child(1) [data-testid="stMetric"] {{ border-top: 3px solid {NAVY}; }}
        .st-key-summary [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] {{ border-top: 3px solid {QUANTUM}; }}
        .st-key-summary [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] {{ border-top: 3px solid {PURPLE}; }}
        .st-key-summary [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"] {{ border-top: 3px solid {TARGET}; }}

        /* Target box: same shape as the other summary boxes */
        .st-key-answer_hit [data-testid="stMetric"],
        .st-key-answer_miss [data-testid="stMetric"] {{
            background: #FFFFFF;
            border: 1px solid {BORDER};
            border-radius: 12px;
            padding: .75rem 1rem;
        }}

        /* Only the top edge carries the result: blue = hit, purple = miss */
        .st-key-answer_hit [data-testid="stMetric"]  {{ border-top: 3px solid {QUANTUM}; }}
        .st-key-answer_miss [data-testid="stMetric"] {{ border-top: 3px solid {PURPLE}; }}

        /* Same text colors as the other boxes */
        .st-key-answer_hit [data-testid="stMetricLabel"],
        .st-key-answer_hit [data-testid="stMetricLabel"] *,
        .st-key-answer_miss [data-testid="stMetricLabel"],
        .st-key-answer_miss [data-testid="stMetricLabel"] * {{
            color: {SECONDARY_TEXT};
        }}
        .st-key-answer_hit [data-testid="stMetricValue"],
        .st-key-answer_miss [data-testid="stMetricValue"] {{
            color: {NAVY};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True,
    )


def stepper(current: int, labels: list[str]) -> None:
    settings = st.session_state.get("settings")
    # Which steps can be opened: page 1 always, page 2 once page 1 is done,
    # page 3 once the Grover settings exist
    reachable = {
        1: True,
        2: settings is not None,
        3: settings is not None and getattr(settings, "iters", None) is not None,
    }

    cols = st.columns(len(labels), gap="small")
    for i, (col, label) in enumerate(zip(cols, labels), start=1):
        with col:
            if st.button(
                f"{i}  ·  {label}",
                key=f"step_{i}",
                type="primary" if i == current else "secondary",
                disabled=not reachable[i],
                width="stretch",
            ):
                st.session_state.current_page = i
                st.rerun()


def section_header(num: int, title: str, subtitle: str = "", alt: bool = False) -> None:
    cls = "sec-badge alt" if alt else "sec-badge"
    sub = f'<div class="sec-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f'<div class="sec-head"><div class="{cls}">{num}</div>'
        f'<div><div class="sec-title">{title}</div>{sub}</div></div>',
        unsafe_allow_html=True,
    )

def callout(text: str, kind: str = "blue") -> None:
    """A soft colored note. kind: blue | navy | purple"""
    st.markdown(f'<div class="callout {kind}">{text}</div>', unsafe_allow_html=True)