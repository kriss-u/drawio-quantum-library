"""Ready-made, editable circuits for common algorithms and protocols."""

from math import pi

from drawio_quantum.circuit import Circuit, Operation, Symbol
from drawio_quantum.model import Shape
from drawio_quantum.style import Tone, ket


def h(q: int) -> Operation:
    """Return a Hadamard gate."""
    return Operation(name="h", label="H", targets=(q,), tone=Tone.ORANGE)


def pauli(name: str, q: int, *, when: int | None = None, power: str = "") -> Operation:
    """Return a Pauli gate, optionally conditioned on a measured wire."""
    label = name.upper() + (f"<sup>{power}</sup>" if power else "")
    classical = () if when is None else (when,)
    return Operation(
        name=name, label=label, targets=(q,), classical_controls=classical, tone=Tone.BLUE
    )


def cx(control: int, target: int) -> Operation:
    """Return a CNOT gate."""
    return Operation(name="x", symbol=Symbol.PLUS, controls=(control,), targets=(target,))


def cz(a: int, b: int) -> Operation:
    """Return a controlled-Z gate."""
    return Operation(name="z", symbol=Symbol.DOT, controls=(a,), targets=(b,))


def cp(control: int, target: int, divisor: int) -> Operation:
    """Return a controlled phase gate of angle π/divisor."""
    return Operation(
        name="p",
        label=f"P(π/{divisor})",
        controls=(control,),
        targets=(target,),
        angle=pi / divisor,
        width=44,
        tone=Tone.GREEN,
    )


def ry(q: int, index: int) -> Operation:
    """Return a parameterised Y rotation."""
    label = f"R<sub>y</sub>(θ<sub>{index}</sub>)"
    return Operation(name="ry", label=label, targets=(q,), width=44, tone=Tone.PURPLE)


def swap(a: int, b: int, control: int | None = None) -> Operation:
    """Return a SWAP gate, optionally controlled."""
    controls = () if control is None else (control,)
    return Operation(name="swap", symbol=Symbol.CROSS, targets=(a, b), controls=controls)


def block(
    label: str,
    *targets: int,
    control: int | None = None,
    tone: Tone = Tone.PLAIN,
    width: float = 40,
) -> Operation:
    """Return a labelled multi-qubit block."""
    controls = () if control is None else (control,)
    return Operation(
        name="block", label=label, targets=targets, controls=controls, tone=tone, width=width
    )


def measure(q: int) -> Operation:
    """Return a measurement."""
    return Operation(name="measure", symbol=Symbol.METER, targets=(q,))


def barrier(wires: int) -> Operation:
    """Return a barrier across the first ``wires`` qubits."""
    return Operation(name="barrier", symbol=Symbol.BARRIER, targets=tuple(range(wires)))


ZERO, ONE, PSI, PHI = ket("0"), ket("1"), ket("ψ"), ket("φ")

CIRCUITS = {
    "bell": Circuit(
        title="Bell state preparation",
        inputs=[ZERO, ZERO],
        columns=[[h(0)], [cx(0, 1)]],
    ),
    "ghz": Circuit(
        title="GHZ state, 3 qubits",
        inputs=[ZERO] * 3,
        columns=[[h(0)], [cx(0, 1)], [cx(1, 2)]],
    ),
    "teleportation": Circuit(
        title="Quantum teleportation",
        inputs=[PSI, ZERO, ZERO],
        outputs={2: PSI},
        columns=[
            [h(1)],
            [cx(1, 2)],
            [barrier(3)],
            [cx(0, 1)],
            [h(0)],
            [measure(0), measure(1)],
            [pauli("x", 2, when=1)],
            [pauli("z", 2, when=0)],
        ],
    ),
    "superdense": Circuit(
        title="Superdense coding",
        inputs=[ZERO, ZERO],
        outputs={0: "b<sub>1</sub>", 1: "b<sub>2</sub>"},
        columns=[
            [h(0)],
            [cx(0, 1)],
            [pauli("x", 0, power="b<sub>2</sub>")],
            [pauli("z", 0, power="b<sub>1</sub>")],
            [cx(0, 1)],
            [h(0)],
            [measure(0), measure(1)],
        ],
    ),
    "deutsch_jozsa": Circuit(
        title="Deutsch–Jozsa algorithm",
        inputs=["|0⟩<sup>⊗n</sup>", ONE],
        bundles=(0,),
        columns=[
            [block("H<sup>⊗n</sup>", 0, tone=Tone.ORANGE), h(1)],
            [block("U<sub>f</sub>", 0, 1, tone=Tone.RED)],
            [block("H<sup>⊗n</sup>", 0, tone=Tone.ORANGE)],
            [measure(0)],
        ],
    ),
    "grover": Circuit(
        title="Grover search, 2 qubits, marks |11⟩",
        inputs=[ZERO, ZERO],
        columns=[
            [h(0), h(1)],
            [barrier(2)],
            [cz(0, 1)],
            [barrier(2)],
            [h(0), h(1)],
            [pauli("x", 0), pauli("x", 1)],
            [cz(0, 1)],
            [pauli("x", 0), pauli("x", 1)],
            [h(0), h(1)],
            [barrier(2)],
            [measure(0), measure(1)],
        ],
    ),
    "qft": Circuit(
        title="Quantum Fourier transform, 3 qubits",
        inputs=["q<sub>0</sub>", "q<sub>1</sub>", "q<sub>2</sub>"],
        columns=[
            [h(0)],
            [cp(1, 0, 2)],
            [cp(2, 0, 4)],
            [h(1)],
            [cp(2, 1, 2)],
            [h(2)],
            [swap(0, 2)],
        ],
    ),
    "phase_estimation": Circuit(
        title="Quantum phase estimation, 3 counting qubits",
        inputs=[ZERO, ZERO, ZERO, PSI],
        outputs={3: PSI},
        columns=[
            [h(0), h(1), h(2)],
            [block("U", 3, control=2, width=24)],
            [block("U<sup>2</sup>", 3, control=1, width=24)],
            [block("U<sup>4</sup>", 3, control=0, width=24)],
            [block("QFT<sup>†</sup>", 0, 1, 2, tone=Tone.ORANGE)],
            [measure(0), measure(1), measure(2)],
        ],
    ),
    "hadamard_test": Circuit(
        title="Hadamard test",
        inputs=[ZERO, PSI],
        columns=[[h(0)], [block("U", 1, control=0, width=24)], [h(0)], [measure(0)]],
    ),
    "swap_test": Circuit(
        title="SWAP test",
        inputs=[ZERO, PSI, PHI],
        columns=[[h(0)], [swap(1, 2, control=0)], [h(0)], [measure(0)]],
    ),
    "ansatz": Circuit(
        title="Hardware-efficient ansatz (VQE)",
        inputs=[ZERO] * 3,
        columns=[
            [ry(q, q + 1) for q in range(3)],
            [cx(0, 1)],
            [cx(1, 2)],
            [ry(q, q + 4) for q in range(3)],
            [measure(q) for q in range(3)],
        ],
    ),
    "bit_flip": Circuit(
        title="Bit-flip code with syndrome extraction",
        inputs=[PSI, ZERO, ZERO, ZERO, ZERO],
        columns=[
            [cx(0, 1)],
            [cx(0, 2)],
            [barrier(5)],
            [cx(0, 3)],
            [cx(1, 3)],
            [cx(1, 4)],
            [cx(2, 4)],
            [measure(3), measure(4)],
        ],
    ),
}


def circuit_templates() -> list[Shape]:
    """Return all ready-made circuits."""
    return [circuit.to_shape() for circuit in CIRCUITS.values()]
