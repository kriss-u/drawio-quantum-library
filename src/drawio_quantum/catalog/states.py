"""Bloch spheres, energy levels, pulses, histograms and ZX-calculus notation."""

from math import cos, radians, sin

from drawio_quantum import stencil
from drawio_quantum.model import Drawing, Shape
from drawio_quantum.style import DASHED, SOLID, TEXT, Tone, ket

ARROW = {"endArrow": "classic", "endFill": 1}
SMALL_TEXT = {**TEXT, "fontSize": 12}


def project(theta: float, phi: float, radius: float) -> tuple[float, float]:
    """Project Bloch angles in degrees to page offsets, with x toward the viewer."""
    t, p = radians(theta), radians(phi)
    x, y, z = sin(t) * cos(p), sin(t) * sin(p), cos(t)
    return radius * (y - 0.45 * x), radius * (0.3 * x - z)


def bloch_sphere(
    title: str,
    angles: tuple[float, float] | None,
    label: str = "",
    nudge: tuple[float, float] = (6, -16),
) -> Shape:
    """Build a Bloch sphere with an optional state vector.

    ``nudge`` places the label's top-left corner relative to the arrow tip.
    """
    drawing = Drawing()
    size, radius = 200, 70
    centre = size / 2
    group = drawing.vertex(
        0, 0, size, size, base="group", style={"fillColor": "none", "strokeColor": "none"}
    )
    low, span = centre - radius, 2 * radius
    drawing.vertex(
        low,
        low,
        span,
        span,
        base="ellipse",
        style=Tone.BLUE.style | {"opacity": 60},
        parent=group,
        connectable=False,
    )
    equator = {**DASHED, "fillColor": "none", "strokeColor": "#6c8ebf"}
    drawing.vertex(
        low,
        centre - 0.3 * radius,
        span,
        0.6 * radius,
        base="ellipse",
        style=equator,
        parent=group,
        connectable=False,
    )
    axes = [((0, 0), "z", (8, 4)), ((90, 90), "y", (-4, 10)), ((90, 0), "x", (10, 7))]
    for (theta, phi), name, (nudge_x, nudge_y) in axes:
        dx, dy = project(theta, phi, radius * (1.22 if name != "x" else 1.5))
        drawing.edge(
            (centre, centre),
            (centre + dx, centre + dy),
            parent=group,
            style={**ARROW, "endSize": 4, "strokeColor": "#666666"},
        )
        drawing.vertex(
            centre + dx + nudge_x - 10,
            centre + dy + nudge_y - 8,
            20,
            16,
            name,
            base="text",
            style=SMALL_TEXT,
            parent=group,
            connectable=False,
        )
    for name, y in ((ket("0"), low - 16), (ket("1"), low + span)):
        drawing.vertex(
            centre - 32,
            y,
            30,
            16,
            name,
            base="text",
            style=SMALL_TEXT,
            parent=group,
            connectable=False,
        )
    if angles:
        dx, dy = project(*angles, radius)
        drawing.edge(
            (centre, centre),
            (centre + dx, centre + dy),
            parent=group,
            style={**ARROW, "strokeWidth": 2, "strokeColor": "#b85450"},
        )
        drawing.vertex(
            centre + dx + nudge[0],
            centre + dy + nudge[1],
            30,
            16,
            label,
            base="text",
            style={**SMALL_TEXT, "fontColor": "#b85450"},
            parent=group,
            connectable=False,
        )
    return Shape(title=title, width=size, height=size, drawing=drawing)


def energy_levels() -> Shape:
    """Build an anharmonic three-level diagram with its drive transitions."""
    drawing = Drawing()
    heights = {"0": 160, "1": 80, "2": 15}
    for name, y in heights.items():
        drawing.edge((0, y), (120, y), style={"strokeWidth": 2})
        drawing.vertex(125, y - 12, 35, 24, ket(name), base="text", style=TEXT)
    both = {**ARROW, "startArrow": "classic", "startFill": 1, "strokeColor": "#6c8ebf"}
    for x, lower, upper, label in (
        (30, "0", "1", "ω<sub>01</sub>"),
        (30, "1", "2", "ω<sub>12</sub>"),
    ):
        drawing.edge((x, heights[lower]), (x, heights[upper]), style=both)
        middle = (heights[lower] + heights[upper]) / 2
        drawing.vertex(x + 8, middle - 12, 40, 24, label, base="text", style=TEXT)
    return Shape(title="Transmon energy levels", width=160, height=175, drawing=drawing)


def histogram(title: str, probabilities: dict[str, float]) -> Shape:
    """Build a measurement histogram with bars drawn to scale."""
    drawing = Drawing()
    plot, left, bar, gap = 120, 40, 30, 15
    width = left + gap + len(probabilities) * (bar + gap)
    for tick in (0, 0.5, 1):
        y = 10 + plot * (1 - tick)
        drawing.vertex(
            0, y - 8, left - 6, 16, f"{tick:g}", base="text", style={**SMALL_TEXT, "align": "right"}
        )
        drawing.edge((left - 5, y), (left, y))
    drawing.edge((left, 10), (left, 10 + plot))
    drawing.edge((left, 10 + plot), (width, 10 + plot))
    for i, (state, probability) in enumerate(probabilities.items()):
        x = left + gap + i * (bar + gap)
        if probability:
            height = plot * probability
            drawing.vertex(x, 10 + plot - height, bar, height, style=Tone.BLUE.style)
        drawing.vertex(x - 5, 12 + plot, bar + 10, 18, state, base="text", style=SMALL_TEXT)
    return Shape(title=title, width=width, height=plot + 30, drawing=drawing)


def _pulse(title: str, shape: str) -> Shape:
    """Build a control pulse envelope."""
    drawing = Drawing()
    style = {"shape": shape, "strokeColor": "#b85450", "strokeWidth": 2}
    drawing.vertex(0, 0, 100, 40, style=style)
    return Shape(title=title, width=100, height=40, drawing=drawing)


def _spider(title: str, label: str, tone: Tone, *, square: bool = False) -> Shape:
    """Build a ZX-calculus node."""
    drawing = Drawing()
    size = 20 if square else 30
    base = "" if square else "ellipse"
    drawing.vertex(0, 0, size, size, label, base=base, style=tone.style | {"fontSize": 14})
    return Shape(title=title, width=size, height=size, drawing=drawing)


def _zx_cnot() -> Shape:
    """Build a CNOT in ZX notation: a Z spider joined to an X spider."""
    drawing = Drawing()
    top, bottom = drawing.reserve_id(), drawing.reserve_id()
    for y in (15, 75):
        drawing.edge((0, y), (90, y))
    drawing.edge(source=top, target=bottom)
    for identifier, y, tone in ((top, 0, Tone.GREEN), (bottom, 60, Tone.CRIMSON)):
        drawing.vertex(30, y, 30, 30, base="ellipse", style=tone.style, id=identifier)
    return Shape(title="ZX CNOT", width=90, height=90, drawing=drawing)


def _entangled_pair() -> Shape:
    """Build two qubits joined by an entanglement link."""
    drawing = Drawing()
    left, right = drawing.reserve_id(), drawing.reserve_id()
    drawing.edge(
        source=left, target=right, style={**DASHED, "strokeWidth": 2, "strokeColor": "#9673a6"}
    )
    for identifier, x, label in ((left, 0, "A"), (right, 100, "B")):
        drawing.vertex(x, 0, 40, 40, label, base="ellipse", style=Tone.PURPLE.style, id=identifier)
    return Shape(title="Entangled pair", width=140, height=40, drawing=drawing)


def _qubit() -> Shape:
    """Build a plain qubit node."""
    drawing = Drawing()
    drawing.vertex(0, 0, 40, 40, "q", base="ellipse", style=Tone.BLUE.style | {"fontSize": 14})
    return Shape(title="Qubit node", width=40, height=40, drawing=drawing)


def _bloch_point() -> Shape:
    """Build a marker for a state on the Bloch sphere."""
    drawing = Drawing()
    drawing.vertex(0, 0, 8, 8, base="ellipse", style=SOLID)
    return Shape(title="Bloch state marker", width=8, height=8, drawing=drawing)


def state_shapes() -> list[Shape]:
    """Return the state visualisation and notation shapes."""
    return [
        bloch_sphere("Bloch sphere", None),
        bloch_sphere("Bloch sphere with state |ψ⟩", (45, 65), ket("ψ"), (-33, -16)),
        bloch_sphere("Bloch sphere with state |+⟩", (90, 0), ket("+"), (2, 2)),
        bloch_sphere("Bloch sphere with state |i⟩", (90, 90), ket("i")),
        _bloch_point(),
        _qubit(),
        _entangled_pair(),
        energy_levels(),
        histogram("Histogram, 1 qubit in |+⟩", {"0": 0.5, "1": 0.5}),
        histogram("Histogram, Bell state", {"00": 0.5, "01": 0, "10": 0, "11": 0.5}),
        _pulse("Gaussian pulse", stencil.GAUSSIAN),
        _pulse("Square pulse", stencil.SQUARE_PULSE),
        _spider("ZX Z spider", "α", Tone.GREEN),
        _spider("ZX X spider", "β", Tone.CRIMSON),
        _spider("ZX Hadamard box", "", Tone.YELLOW, square=True),
        _zx_cnot(),
    ]
