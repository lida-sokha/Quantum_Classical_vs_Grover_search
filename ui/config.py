
"""Colors and fixed options used across the dashboard."""

# Main theme
NAVY = "#101B32"
QUANTUM = "#2563EB"
PURPLE = "#8B5CF6"
BACKGROUND = "#F8FAFC"

# Supporting colors
CLASSICAL = "#101B32"
HIT = "#2563EB"
MUTED = "#94A3B8"

# UI colors
CARD_BACKGROUND = "#FFFFFF"
BORDER = "#E2E8F0"
TEXT = "#101B32"
SECONDARY_TEXT = "#64748B"

# Noise options
NOISE_LEVELS = {
    "None (ideal)": 0.0,
    "Very low": 0.001,
    "Low": 0.002,
    "Medium": 0.005,
    "High": 0.01,
}

NOISY_GATE_OPTIONS = {
    "U gate (single-qubit)": "u",
    "CX gate (two-qubit)": "cx",
}

BAR_OFF = "#CBD5E1"   # non-target bars
SLATE = "#648B65"     # secondary series (same as SECONDARY_TEXT)

TARGET = "#24AF27"