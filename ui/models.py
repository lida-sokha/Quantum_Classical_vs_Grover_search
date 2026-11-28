"""Small containers that carry data between the dashboard parts."""
from dataclasses import dataclass
import numpy as np


@dataclass
class Settings:
    """What the user chose in Step 1."""
    n: int              # number of qubits
    N: int              # list size (2**n)
    targets: tuple      # item numbers to find
    M: int              # number of targets
    opt: int            # best number of Grover iterations
    iters: int          # iterations actually used
    shots: int
    noise_name: str
    noise_p: float
    classical_method: str = "Linear search"  
    seed: int = 0  


@dataclass
class Results:
    """What both searches produced (Step 2)."""
    classical: dict     # output of linear_search
    probs: np.ndarray   # Grover probability of each item
    p_success: float    # Grover success probability
    row: dict           # theory numbers from analysis.scaling