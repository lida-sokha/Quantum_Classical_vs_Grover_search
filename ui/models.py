"""Small containers that carry data between the dashboard parts."""
from dataclasses import dataclass
import numpy as np


@dataclass
class Settings:
    n: int
    N: int
    targets: tuple
    M: int
    opt: int
    classical_method: str = "Linear search"

    iters: int | None = None
    shots: int = 2048
    noise_name: str = "None (ideal)"
    noise_p: float = 0.0
    noisy_gates: tuple = ("u", "cx")


@dataclass
class Results:
    """What both searches produced (Step 2)."""
    classical: dict     # output of linear_search
    probs: np.ndarray   # Grover probability of each item
    p_success: float    # Grover success probability
    row: dict           # theory numbers from analysis.scaling