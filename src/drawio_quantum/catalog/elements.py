"""Wires, state labels, measurement and other circuit building blocks."""

from collections.abc import Callable

from drawio_quantum import stencil
from drawio_quantum.circuit import (
    Operation,
    Symbol,
    draw_box,
    draw_cross,
    draw_dot,
    draw_meter,
    draw_plus,
    draw_script_meter,
    operation_shape,
)
from drawio_quantum.model import Drawing, Shape, StyleValue
from drawio_quantum.style import (
    CLASSICAL,
    CROSS,
    DASHED,
    DOT,
    GATE,
    LABEL_SIZE,
    MARGIN,
    PITCH,
    TARGET,
    TEXT,
    Tone,
    ket,
    ports,
)

KETS = ["0", "1", "+", "−", "i", "−i", "ψ", "φ"]


def _symbol(title: str, draw: Callable[..., str], size: float, **options: object) -> Shape:
    """Wrap a centred symbol in its own entry."""
    drawing = Drawing()
    draw(drawing, size / 2, size / 2, **options)
    return Shape(title=title, width=size, height=size, drawing=drawing)


def _line(
    title: str, width: float, height: float, style: dict[str, StyleValue] | None = None
) -> Shape:
    """Build a straight line entry; zero height or width gives an axis-aligned line."""
    drawing = Drawing()
    drawing.edge((0, 0), (width, height), style=style)
    return Shape(title=title, width=max(width, 10), height=max(height, 10), drawing=drawing)


def _text(title: str, label: str, width: float = 30) -> Shape:
    """Build a text label entry."""
    drawing = Drawing()
    style = {**TEXT, "fontSize": LABEL_SIZE, "points": ports([0.5])}
    drawing.vertex(0, 0, width, GATE, label, base="text", style=style)
    return Shape(title=title, width=width, height=GATE, drawing=drawing)


def _stencil(title: str, shape: str, width: float, height: float) -> Shape:
    """Build an entry from a stroked stencil."""
    drawing = Drawing()
    drawing.vertex(0, 0, width, height, style={"shape": shape})
    return Shape(title=title, width=width, height=height, drawing=drawing)


def _register(wires: int) -> Shape:
    """Build a set of labelled, evenly spaced qubit wires."""
    drawing = Drawing()
    for i in range(wires):
        y = MARGIN + i * PITCH
        label = f"q<sub>{i}</sub>"
        style = {**TEXT, "fontSize": LABEL_SIZE}
        drawing.vertex(0, y - MARGIN, 30, GATE, label, base="text", style=style)
        drawing.edge((30, y), (300, y))
    height = (wires - 1) * PITCH + GATE
    title = f"Register, {wires} qubit{'s' if wires > 1 else ''}"
    return Shape(title=title, width=300, height=height, drawing=drawing)


def _measurement_to_classical(title: str, draw: Callable[..., str]) -> Shape:
    """Build a measurement whose outcome drops to a classical wire."""
    drawing = Drawing()
    drawing.edge((0, MARGIN), (18, MARGIN))
    drawing.edge((0, 52), (60, 52), style=CLASSICAL)
    drawing.edge((30, GATE), (30, 50), style={"endArrow": "block", "endFill": 1, "endSize": 3})
    draw(drawing, 30, MARGIN)
    return Shape(title=title, width=60, height=56, drawing=drawing)


def _highlight() -> Shape:
    """Build a dashed frame for marking part of a circuit."""
    drawing = Drawing()
    style = {
        **DASHED,
        "rounded": 1,
        "arcSize": 4,
        "fillColor": "none",
        "strokeColor": "#6c8ebf",
        "labelPosition": "center",
        "verticalLabelPosition": "top",
        "verticalAlign": "bottom",
        # Lets clicks through to the gates the frame surrounds.
        "pointerEvents": 0,
    }
    drawing.vertex(0, 20, 160, 120, "Subroutine", style=style)
    return Shape(title="Circuit section frame", width=160, height=140, drawing=drawing)


def circuit_elements() -> list[Shape]:
    """Return the circuit building blocks."""
    conditional = Operation(
        name="conditional", label="X", tone=Tone.BLUE, targets=(0,), classical_controls=(1,)
    )
    delay = Operation(name="delay", label="Delay", targets=(0,), width=44, tone=Tone.GREY)
    barrier = Operation(name="barrier", symbol=Symbol.BARRIER, targets=(0, 1, 2))
    return [
        _line("Qubit wire", 160, 0),
        _line("Classical wire", 160, 0, CLASSICAL),
        _line("Vertical control line", 0, PITCH),
        _line("Vertical classical control line", 0, PITCH, CLASSICAL),
        *(_register(wires) for wires in (1, 2, 3, 5)),
        _stencil("Qubit bundle slash", stencil.SLASH, 6, 12),
        *(_text(f"State {ket(label)}", ket(label)) for label in KETS),
        _text("Bell state |Φ⁺⟩", "|Φ<sup>+</sup>⟩"),
        _text("State |0⟩ on n qubits", "|0⟩<sup>⊗n</sup>", 34),
        _text("Bra ⟨ψ|", "⟨ψ|"),
        _text("Qubit label", "q<sub>0</sub>"),
        _symbol("Control (filled)", draw_dot, DOT),
        _symbol("Control (open)", draw_dot, DOT, filled=False),
        _symbol("NOT target (⊕)", draw_plus, TARGET),
        _symbol("SWAP cross", draw_cross, CROSS),
        _symbol("Measurement", draw_meter, GATE),
        _symbol("Measurement, script M (ℳ)", draw_script_meter, GATE),
        _measurement_to_classical("Measurement to classical bit", draw_meter),
        _measurement_to_classical("Measurement to classical bit, script M (ℳ)", draw_script_meter),
        operation_shape("Classically controlled gate", conditional),
        _symbol("Reset to |0⟩", draw_box, GATE, label=ket("0")),
        operation_shape("Delay", delay),
        operation_shape("Barrier", barrier),
        _stencil("Discard / trace out", stencil.GROUND, 12, 12),
        _highlight(),
    ]
