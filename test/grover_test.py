
import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.grover import (
    mcz,
    oracle,
    diffusion,
    build,
    optimal_iters,
    process_trace,
)


def test_mcz():
    qc = QuantumCircuit(3)
    qc.h(range(3))
    mcz(qc, 3)

    print("\n=== MCZ Circuit ===")
    print(qc.draw())


def test_oracle():
    qc = oracle(3, [5])

    print("\n=== Oracle Circuit ===")
    print(qc.draw())


def test_diffusion():
    qc = diffusion(3)

    print("\n=== Diffusion Circuit ===")
    print(qc.draw())


def test_grover():
    n = 3
    targets = [5]
    iterations = optimal_iters(8, 1)

    qc = build(n, targets, iterations, measure=True)

    print("\n=== Complete Grover Circuit ===")
    print(qc.draw())

    print("\n=== Iteration Results ===")
    trace = process_trace(n, targets, iterations)

    for step in trace:
        print(
            f"Iteration {step['iter']}: "
            f"Success Probability = {step['p_target']:.4%}"
        )


if __name__ == "__main__":
    test_mcz()
    test_oracle()
    test_diffusion()
    test_grover()
