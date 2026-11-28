
"""Noise simulation for Grover circuits using Qiskit Aer."""

from qiskit import transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, depolarizing_error


SUPPORTED_NOISY_GATES = ("u", "cx")


def prepare_noisy_circuit(qc, p=0.0, noisy_gates=("u", "cx")):
    """Prepare a quantum circuit with selected gate noise."""

    if not 0 <= p <= 1:
        raise ValueError("Noise probability must be between 0 and 1.")

    if noisy_gates is None:
        noisy_gates = SUPPORTED_NOISY_GATES

    noisy_gates = set(noisy_gates)

    invalid_gates = noisy_gates - set(SUPPORTED_NOISY_GATES)

    if invalid_gates:
        raise ValueError(f"Unsupported noisy gates: {invalid_gates}")

    # Create noise model
    noise_model = NoiseModel()

    # Single-qubit U gate noise
    if p > 0 and "u" in noisy_gates:
        error_1q = depolarizing_error(p, 1)
        noise_model.add_all_qubit_quantum_error(
            error_1q,
            ["u"]
        )

    # Two-qubit CX gate noise
    if p > 0 and "cx" in noisy_gates:
        error_2q = depolarizing_error(min(2 * p, 1.0), 2)
        noise_model.add_all_qubit_quantum_error(
            error_2q,
            ["cx"]
        )

    # Create simulator
    if p > 0 and noisy_gates:
        simulator = AerSimulator(noise_model=noise_model)
    else:
        simulator = AerSimulator()

    # Transpile circuit into U and CX gates
    transpiled_circuit = transpile(
        qc,
        basis_gates=["u", "cx"],
        optimization_level=0
    )

    return simulator, transpiled_circuit


def run(qc, shots=2048, p=0.0, noisy_gates=("u", "cx")):
    """Run a quantum circuit with selected noise."""

    simulator, transpiled_circuit = prepare_noisy_circuit(
        qc,
        p=p,
        noisy_gates=noisy_gates
    )

    result = simulator.run(
        transpiled_circuit,
        shots=shots
    ).result()

    return result.get_counts()


def get_transpiled_gate_counts(qc):
    """Count gates after transpilation."""

    _, transpiled_circuit = prepare_noisy_circuit(
        qc,
        p=0.0
    )

    return dict(transpiled_circuit.count_ops())


def get_circuit_diagram(qc):
    """Return a transpiled circuit for UI visualization."""

    _, transpiled_circuit = prepare_noisy_circuit(
        qc,
        p=0.0
    )

    return transpiled_circuit
