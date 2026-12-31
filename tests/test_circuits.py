"""Simulate the circuit templates to confirm that they do what their titles say."""

import numpy as np
import pytest

from drawio_quantum.catalog.templates import CIRCUITS
from drawio_quantum.circuit import Circuit, Operation, Symbol

BASE = {
    "h": np.array([[1, 1], [1, -1]]) / np.sqrt(2),
    "x": np.array([[0, 1], [1, 0]]),
    "z": np.diag([1, -1]),
    "swap": np.eye(4)[[0, 2, 1, 3]],
}


def apply(state: np.ndarray, op: Operation) -> np.ndarray:
    """Apply an operation; classical controls act as quantum ones (deferred measurement)."""
    if op.symbol in (Symbol.METER, Symbol.BARRIER):
        return state
    gate = np.diag([1, np.exp(1j * op.angle)]) if op.name == "p" else BASE[op.name]
    qubits = state.ndim
    result = state.copy()
    index = [slice(None)] * qubits
    controls = op.controls + op.classical_controls
    for control in controls:
        index[control] = 1
    free = [q for q in range(qubits) if q not in controls]
    axes = [free.index(target) for target in op.targets]
    count = len(axes)
    part = state[tuple(index)]
    tensor = gate.reshape((2,) * (2 * count))
    moved = np.tensordot(tensor, part, axes=(range(count, 2 * count), axes))
    result[tuple(index)] = np.moveaxis(moved, range(count), axes)
    return result


def run(circuit: Circuit, state: np.ndarray, skip: tuple[str, ...] = ()) -> np.ndarray:
    """Run a circuit on a state vector whose first qubit is the most significant."""
    tensor = state.astype(complex).reshape((2,) * len(circuit.inputs))
    for op in circuit.operations:
        if op.name not in skip:
            tensor = apply(tensor, op)
    return tensor.reshape(-1)


def basis(index: int, qubits: int) -> np.ndarray:
    """Return a computational basis state."""
    return np.eye(2**qubits)[index]


@pytest.mark.parametrize(("name", "qubits"), [("bell", 2), ("ghz", 3)])
def test_entangled_states(name: str, qubits: int) -> None:
    """Bell and GHZ circuits give an equal superposition of all-0 and all-1."""
    expected = (basis(0, qubits) + basis(2**qubits - 1, qubits)) / np.sqrt(2)
    assert np.allclose(run(CIRCUITS[name], basis(0, qubits)), expected)


def test_teleportation() -> None:
    """The third qubit ends in the input state for every outcome."""
    psi = np.array([0.6, 0.8j])
    final = run(CIRCUITS["teleportation"], np.kron(psi, basis(0, 2)))
    assert np.allclose(final, np.kron(np.full(4, 0.5), psi))


@pytest.mark.parametrize("b1", [0, 1])
@pytest.mark.parametrize("b2", [0, 1])
def test_superdense_coding(b1: int, b2: int) -> None:
    """The measured bits equal the encoded ones."""
    skip = (("z",) if not b1 else ()) + (("encode_x",) if not b2 else ())
    circuit = CIRCUITS["superdense"]
    columns = [
        [
            op.model_copy(update={"name": "encode_x"})
            if "sup" in op.label and not b2 and op.name == "x"
            else op
            for op in column
        ]
        for column in circuit.columns
    ]
    final = run(circuit.model_copy(update={"columns": columns}), basis(0, 2), skip)
    assert np.isclose(abs(final[2 * b1 + b2]), 1)


def test_grover_finds_marked_state() -> None:
    """One iteration on two qubits finds |11⟩ with certainty."""
    assert np.isclose(abs(run(CIRCUITS["grover"], basis(0, 2))[3]), 1)


def test_fourier_transform() -> None:
    """The QFT circuit equals the discrete Fourier matrix."""
    columns = [run(CIRCUITS["qft"], basis(i, 3)) for i in range(8)]
    k = np.arange(8)
    assert np.allclose(np.array(columns).T, np.exp(2j * np.pi * np.outer(k, k) / 8) / np.sqrt(8))


@pytest.mark.parametrize(("flipped", "syndrome"), [(None, 0), (0, 2), (1, 3), (2, 1)])
def test_bit_flip_syndromes(flipped: int | None, syndrome: int) -> None:
    """Each single bit flip gives its own syndrome."""
    circuit = CIRCUITS["bit_flip"]
    error = [Operation(name="x", targets=(flipped,))] if flipped is not None else []
    columns = [*circuit.columns[:2], *([error] if error else []), *circuit.columns[3:]]
    psi = np.kron([0.6, 0.8], basis(0, 4))
    final = run(circuit.model_copy(update={"columns": columns}), psi).reshape(8, 4)
    assert np.isclose(np.sum(abs(final[:, syndrome]) ** 2), 1)
