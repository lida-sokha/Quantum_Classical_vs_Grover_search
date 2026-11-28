"""Run Grover circuits with optional depolarizing noise.

Uses Qiskit Aer when it can be loaded. If Windows blocks Aer (Application Control
policy), it falls back to a built-in NumPy density-matrix simulator that applies
the same noise model, so the dashboard still works.
"""
import numpy as np
from qiskit import transpile
from qiskit.circuit.library import UGate
from qiskit.quantum_info import Statevector

BASIS = ["u", "cx"]

try:
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel, depolarizing_error
    HAS_AER = True
except ImportError:          # e.g. "DLL load failed ... Application Control policy"
    HAS_AER = False

USE_AER = HAS_AER            # tests can set this to False to force the fallback


# ---------------------------------------------------------------- Aer path
def _run_aer(tqc, shots, p):
    if p > 0:
        nm = NoiseModel(basis_gates=BASIS)
        nm.add_all_qubit_quantum_error(depolarizing_error(p, 1), ["u"])
        nm.add_all_qubit_quantum_error(depolarizing_error(min(2 * p, 1), 2), ["cx"])
        sim = AerSimulator(noise_model=nm)
    else:
        sim = AerSimulator()
    return sim.run(tqc, shots=shots).result().get_counts()


# ---------------------------------------------------------------- NumPy path
# State is a density matrix stored as a tensor with 2n axes of size 2:
# axes 0..n-1 are the row bits, axes n..2n-1 the column bits. Qubit q sits on
# axis n-1-q, so index bits match Qiskit's ordering (qubit 0 = rightmost bit).

def _apply_u(rho, U, ax, n):
    rho = np.moveaxis(np.tensordot(U, rho, axes=([1], [ax])), 0, ax)
    return np.moveaxis(np.tensordot(rho, U.conj(), axes=([n + ax], [1])), -1, n + ax)


def _apply_cx(rho, ac, at, n):
    rho = rho.copy()
    for off in (0, n):
        idx = [slice(None)] * (2 * n)
        idx[ac + off] = 1
        sub = rho[tuple(idx)]
        axt = at + off - (1 if ac < at else 0)
        rho[tuple(idx)] = np.flip(sub, axis=axt).copy()
    return rho


def _depolarize(rho, axes, p, n):
    """rho -> (1-p) rho + p * (I/d) (x) Tr_qubits(rho)   (same as Aer's depolarizing_error)."""
    k = len(axes)
    rows, cols = list(axes), [a + n for a in axes]
    m = np.moveaxis(rho, rows + cols, list(range(2 * k)))
    shape, d = m.shape, 2 ** k
    m = m.reshape(d, d, *shape[2 * k:])
    tr = np.trace(m, axis1=0, axis2=1)
    out = (1 - p) * m
    for i in range(d):
        out[i, i] += p * tr / d
    return np.moveaxis(out.reshape(shape), list(range(2 * k)), rows + cols)


def _probabilities(tqc, n, p):
    if p <= 0:
        return Statevector.from_instruction(tqc).probabilities()
    rho = np.zeros([2] * (2 * n), dtype=complex)
    rho[(0,) * (2 * n)] = 1.0
    axis = lambda q: n - 1 - q
    for inst in tqc.data:
        name = inst.operation.name
        qs = [tqc.find_bit(q).index for q in inst.qubits]
        if name == "u":
            U = UGate(*[float(x) for x in inst.operation.params]).to_matrix()
            rho = _apply_u(rho, U, axis(qs[0]), n)
            rho = _depolarize(rho, [axis(qs[0])], p, n)
        elif name == "cx":
            rho = _apply_cx(rho, axis(qs[0]), axis(qs[1]), n)
            rho = _depolarize(rho, [axis(qs[0]), axis(qs[1])], min(2 * p, 1), n)
    return np.real(np.diag(rho.reshape(2 ** n, 2 ** n)))


def _run_numpy(tqc, shots, p):
    n = tqc.num_qubits
    probs = np.clip(np.asarray(_probabilities(tqc, n, p), dtype=float), 0, None)
    probs /= probs.sum()
    draws = np.random.multinomial(shots, probs)
    return {format(i, f"0{n}b"): int(c) for i, c in enumerate(draws) if c}


# ---------------------------------------------------------------- public API
def run(qc, shots=2048, p=0.0):
    """Return measurement counts, e.g. {"0101": 1980, ...}."""
    tqc = transpile(qc, basis_gates=BASIS, optimization_level=1)
    if USE_AER:
        return _run_aer(tqc, shots, p)
    return _run_numpy(tqc.remove_final_measurements(inplace=False), shots, p)