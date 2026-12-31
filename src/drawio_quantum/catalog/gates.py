"""Single-qubit and multi-qubit gates."""

from drawio_quantum.circuit import Operation, Symbol, operation_shape
from drawio_quantum.model import Shape
from drawio_quantum.style import Tone

SINGLE = [
    ("Identity (I)", "I", 24, Tone.GREY),
    ("Pauli-X (NOT)", "X", 24, Tone.BLUE),
    ("Pauli-Y", "Y", 24, Tone.BLUE),
    ("Pauli-Z", "Z", 24, Tone.BLUE),
    ("Hadamard (H)", "H", 24, Tone.ORANGE),
    ("Phase S (√Z)", "S", 24, Tone.GREEN),
    ("S-dagger", "S<sup>†</sup>", 24, Tone.GREEN),
    ("T (π/8)", "T", 24, Tone.GREEN),
    ("T-dagger", "T<sup>†</sup>", 24, Tone.GREEN),
    ("Square root of X (SX, √X)", "√X", 24, Tone.BLUE),
    ("SX-dagger (√X†)", "√X<sup>†</sup>", 32, Tone.BLUE),
    ("Phase P(φ)", "P(φ)", 36, Tone.GREEN),
    ("Rotation Rx(θ)", "R<sub>x</sub>(θ)", 40, Tone.PURPLE),
    ("Rotation Ry(θ)", "R<sub>y</sub>(θ)", 40, Tone.PURPLE),
    ("Rotation Rz(θ)", "R<sub>z</sub>(θ)", 40, Tone.PURPLE),
    ("Universal U(θ, φ, λ)", "U(θ,φ,λ)", 56, Tone.PURPLE),
    ("Generic gate U", "U", 24, Tone.PLAIN),
    ("Generic gate U-dagger", "U<sup>†</sup>", 24, Tone.PLAIN),
]

CONTROLLED = [
    ("Controlled-Y (CY)", "Y", 24, Tone.BLUE),
    ("Controlled-Hadamard (CH)", "H", 24, Tone.ORANGE),
    ("Controlled-S (CS)", "S", 24, Tone.GREEN),
    ("Controlled-T (CT)", "T", 24, Tone.GREEN),
    ("Controlled-SX (CSX)", "√X", 24, Tone.BLUE),
    ("Controlled phase CP(φ)", "P(φ)", 36, Tone.GREEN),
    ("Controlled rotation CRx(θ)", "R<sub>x</sub>(θ)", 40, Tone.PURPLE),
    ("Controlled rotation CRy(θ)", "R<sub>y</sub>(θ)", 40, Tone.PURPLE),
    ("Controlled rotation CRz(θ)", "R<sub>z</sub>(θ)", 40, Tone.PURPLE),
    ("Controlled-U (CU)", "U", 24, Tone.PLAIN),
]

TWO_QUBIT = [
    ("iSWAP", "iSWAP", 48, Tone.YELLOW),
    ("Square root of iSWAP", "√iSWAP", 56, Tone.YELLOW),
    ("Square root of SWAP", "√SWAP", 52, Tone.YELLOW),
    ("fSim(θ, φ)", "fSim(θ,φ)", 64, Tone.YELLOW),
    ("Echoed cross-resonance (ECR)", "ECR", 36, Tone.YELLOW),
    ("Ising coupling Rxx(θ)", "R<sub>xx</sub>(θ)", 44, Tone.PURPLE),
    ("Ising coupling Ryy(θ)", "R<sub>yy</sub>(θ)", 44, Tone.PURPLE),
    ("Ising coupling Rzz(θ)", "R<sub>zz</sub>(θ)", 44, Tone.PURPLE),
    ("Mølmer–Sørensen (MS)", "MS", 36, Tone.YELLOW),
]

BLOCKS = [
    ("Unitary block, 2 qubits", "U", 2, 36, Tone.PLAIN),
    ("Unitary block, 3 qubits", "U", 3, 36, Tone.PLAIN),
    ("Unitary block, 4 qubits", "U", 4, 36, Tone.PLAIN),
    ("Unitary block, 5 qubits", "U", 5, 36, Tone.PLAIN),
    ("Quantum Fourier transform (QFT)", "QFT", 3, 36, Tone.ORANGE),
    ("Inverse QFT", "QFT<sup>†</sup>", 3, 40, Tone.ORANGE),
    ("Oracle U_f", "U<sub>f</sub>", 3, 36, Tone.RED),
    ("Grover diffuser", "Diffuser", 3, 56, Tone.RED),
    ("State preparation", "Prep |ψ⟩", 3, 56, Tone.GREEN),
    ("Parameterised ansatz U(θ)", "U(θ)", 3, 36, Tone.PURPLE),
]


def _gate(title: str, symbol: Symbol, targets: tuple[int, ...], **fields: object) -> Shape:
    """Build a shape for a gate drawn with a dedicated symbol."""
    return operation_shape(title, Operation(name=title, symbol=symbol, targets=targets, **fields))


def _box(
    title: str,
    label: str,
    width: float,
    tone: Tone,
    targets: tuple[int, ...],
    controls: tuple[int, ...] = (),
) -> Shape:
    """Build a shape for a gate drawn as a labelled box."""
    op = Operation(
        name=title, label=label, width=width, tone=tone, targets=targets, controls=controls
    )
    return operation_shape(title, op)


def single_qubit_gates() -> list[Shape]:
    """Return the single-qubit gates."""
    return [_box(title, label, width, tone, (0,)) for title, label, width, tone in SINGLE]


def multi_qubit_gates() -> list[Shape]:
    """Return the gates acting on two or more qubits."""
    plus, dot, cross = Symbol.PLUS, Symbol.DOT, Symbol.CROSS
    return [
        _gate("CNOT (CX), control on top", plus, (1,), controls=(0,)),
        _gate("CNOT (CX), control on bottom", plus, (0,), controls=(1,)),
        _gate("CNOT across one wire", plus, (2,), controls=(0,)),
        _gate("CNOT, open control", plus, (1,), open_controls=(0,)),
        _gate("Controlled-Z (CZ)", dot, (1,), controls=(0,)),
        *(_box(title, label, w, tone, (1,), (0,)) for title, label, w, tone in CONTROLLED),
        _gate("SWAP", cross, (0, 1)),
        *(_box(title, label, w, tone, (0, 1)) for title, label, w, tone in TWO_QUBIT),
        _gate("Toffoli (CCX, CCNOT)", plus, (2,), controls=(0, 1)),
        _gate("CCZ", dot, (2,), controls=(0, 1)),
        _gate("Fredkin (CSWAP)", cross, (1, 2), controls=(0,)),
        _gate("Triple-controlled X (C3X)", plus, (3,), controls=(0, 1, 2)),
        _box("Controlled-U on 2 qubits", "U", 36, Tone.PLAIN, (1, 2), (0,)),
        *(
            _box(title, label, width, tone, tuple(range(wires)))
            for title, label, wires, width, tone in BLOCKS
        ),
    ]
