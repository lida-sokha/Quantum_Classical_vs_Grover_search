import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
import math

def mcz(qc, n):
    if n == 1: qc.z(0); return
    qc.h(n-1); qc.mcx(list(range(n-1)), n-1); qc.h(n-1)

def oracle(n, targets):
    qc = QuantumCircuit(n, name="Oracle")
    for t in targets:
        bits = format(t, f"0{n}b")[::-1]          # qubit i = bit i
        zeros = [i for i, b in enumerate(bits) if b == "0"]
        if zeros: qc.x(zeros)
        mcz(qc, n)
        if zeros: qc.x(zeros)
    return qc

def diffusion(n):
    qc = QuantumCircuit(n, name="Diffusion")
    qc.h(range(n)); qc.x(range(n))
    mcz(qc, n)
    qc.x(range(n)); qc.h(range(n))
    return qc

def build(n, targets, iters, measure=True):
    qc = QuantumCircuit(n, n if measure else 0)
    qc.h(range(n))                                # step 1: superposition
    for _ in range(iters):
        qc.compose(oracle(n, targets), inplace=True)     # step 2: mark
        qc.compose(diffusion(n), inplace=True)           # step 3: amplify
    if measure: qc.measure(range(n), range(n))    # step 4: measure
    return qc

def optimal_iters(N, M):
    theta = np.arcsin(np.sqrt(M / N))
    return max(1, int(np.floor(np.pi / (4 * theta))))

def process_trace(n, targets, max_iters):
    """Amplitudes and target probability after 0..max_iters iterations."""
    out = []
    for k in range(max_iters + 1):
        sv = Statevector.from_instruction(build(n, targets, k, measure=False))
        probs = sv.probabilities()
        out.append({"iter": k, "probs": probs,
                    "p_target": float(sum(probs[t] for t in targets))})
    return out

def ideal_success(N, M, k):
    """Noise-free success probability after k iterations."""
    theta = math.asin(math.sqrt(M / N))
    return math.sin((2 * k + 1) * theta) ** 2