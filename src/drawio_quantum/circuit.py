"""Circuit operations and a small builder that lays them out on qubit wires."""

from collections.abc import Callable
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, model_validator

from drawio_quantum import stencil
from drawio_quantum.model import ROOT, Drawing, Shape, web_font
from drawio_quantum.style import (
    CENTRED,
    CLASSICAL,
    CROSS,
    DASHED,
    DOT,
    GATE,
    LABEL_SIZE,
    MARGIN,
    PITCH,
    SOLID,
    TARGET,
    TEXT,
    Tone,
    ports,
)

LABEL_WIDTH = 34
GAP = 16


class Symbol(Enum):
    """How the target qubits of an operation are drawn."""

    BOX = "box"
    PLUS = "plus"
    DOT = "dot"
    CROSS = "cross"
    METER = "meter"
    BARRIER = "barrier"


class Operation(BaseModel):
    """One circuit operation; qubit 0 is the top wire."""

    model_config = ConfigDict(frozen=True)

    name: str
    label: str = ""
    symbol: Symbol = Symbol.BOX
    targets: tuple[int, ...] = Field(min_length=1)
    controls: tuple[int, ...] = ()
    open_controls: tuple[int, ...] = ()
    classical_controls: tuple[int, ...] = ()
    angle: float | None = None
    tone: Tone = Tone.PLAIN
    width: float = Field(default=GATE, gt=0)

    @model_validator(mode="after")
    def check_qubits(self) -> "Operation":
        """Reject operations that use a qubit twice."""
        if len(set(self.qubits)) != len(self.qubits):
            raise ValueError(f"{self.name} uses a qubit more than once")
        return self

    @property
    def qubits(self) -> tuple[int, ...]:
        """Return every wire the operation touches."""
        return self.targets + self.controls + self.open_controls + self.classical_controls


def draw_dot(
    drawing: Drawing,
    x: float,
    y: float,
    *,
    filled: bool = True,
    parent: str = ROOT,
    id: str | None = None,
) -> str:
    """Draw a control dot centred on ``(x, y)``."""
    style = SOLID if filled else Tone.PLAIN.style
    return drawing.vertex(
        x - DOT / 2,
        y - DOT / 2,
        DOT,
        DOT,
        base="ellipse",
        style=style,
        parent=parent,
        id=id,
        connectable=parent == ROOT,
    )


def draw_plus(
    drawing: Drawing, x: float, y: float, *, parent: str = ROOT, id: str | None = None
) -> str:
    """Draw a controlled-NOT target centred on ``(x, y)``."""
    style = {"shape": "orEllipse", "perimeter": "ellipsePerimeter", **Tone.PLAIN.style}
    return drawing.vertex(
        x - TARGET / 2,
        y - TARGET / 2,
        TARGET,
        TARGET,
        style=style,
        parent=parent,
        id=id,
        connectable=parent == ROOT,
    )


def draw_cross(
    drawing: Drawing, x: float, y: float, *, parent: str = ROOT, id: str | None = None
) -> str:
    """Draw a SWAP cross centred on ``(x, y)``."""
    style = {"shape": stencil.CROSS}
    return drawing.vertex(
        x - CROSS / 2,
        y - CROSS / 2,
        CROSS,
        CROSS,
        style=style,
        parent=parent,
        id=id,
        connectable=parent == ROOT,
    )


def draw_box(
    drawing: Drawing,
    x: float,
    y: float,
    label: str,
    *,
    wires: int = 1,
    width: float = GATE,
    tone: Tone = Tone.PLAIN,
    parent: str = ROOT,
    id: str | None = None,
) -> str:
    """Draw a gate box whose first wire is at height ``y`` and centre at ``x``."""
    height = (wires - 1) * PITCH + GATE
    style = {
        "whiteSpace": "wrap",
        "fontSize": LABEL_SIZE + 1 if len(label) <= 2 else LABEL_SIZE,
        "points": ports([(MARGIN + PITCH * i) / height for i in range(wires)]),
        **tone.style,
    }
    return drawing.vertex(
        x - width / 2,
        y - MARGIN,
        width,
        height,
        label,
        style=style,
        parent=parent,
        id=id,
        connectable=parent == ROOT,
    )


def draw_meter(
    drawing: Drawing, x: float, y: float, *, parent: str = ROOT, id: str | None = None
) -> str:
    """Draw a measurement box centred on ``(x, y)``."""
    style = {"strokeColor": "none", "points": ports([0.5])}
    group = drawing.vertex(
        x - MARGIN,
        y - MARGIN,
        GATE,
        GATE,
        base="group",
        style=style,
        parent=parent,
        id=id,
        connectable=parent == ROOT,
    )
    drawing.vertex(0, 0, GATE, GATE, style=Tone.PLAIN.style, parent=group, connectable=False)
    dial = {"shape": stencil.DIAL}
    drawing.vertex(0, 0, GATE, GATE, style=dial, parent=group, connectable=False)
    return group


def draw_script_meter(
    drawing: Drawing, x: float, y: float, *, parent: str = ROOT, id: str | None = None
) -> str:
    """Draw a measurement box labelled with a script M."""
    style = {
        **Tone.PLAIN.style,
        **web_font("STIX Two Math"),
        "fontSize": 15,
        "points": ports([0.5]),
    }
    return drawing.vertex(
        x - MARGIN,
        y - MARGIN,
        GATE,
        GATE,
        "ℳ",
        style=style,
        parent=parent,
        id=id,
        connectable=parent == ROOT,
    )


def draw_operation(
    drawing: Drawing,
    op: Operation,
    x: float,
    height_of: Callable[[int], float],
    *,
    stubs: bool = False,
) -> None:
    """Draw an operation centred on ``x``, grouping it when it has several parts.

    With ``stubs`` the group carries short wire segments so it can also be used on its own.
    """
    first, last = min(op.qubits), max(op.qubits)
    if op.symbol is Symbol.BARRIER:
        start, end = (x, height_of(first) - MARGIN), (x, height_of(last) + MARGIN)
        drawing.edge(start, end, style=DASHED)
        return

    spans_box = op.symbol is Symbol.BOX
    symbols = [min(op.targets)] if spans_box else list(op.targets)
    parts = len(symbols) + len(op.qubits) - len(op.targets)
    parent, centre, origin = ROOT, x, 0.0
    if parts > 1:
        height = height_of(last) - height_of(first) + GATE
        origin = height_of(first) - MARGIN
        centre = op.width / 2
        fractions = [(height_of(q) - origin) / height for q in range(first, last + 1)]
        parent = drawing.vertex(
            x - centre,
            origin,
            op.width,
            height,
            base="group",
            style={"fillColor": "none", "strokeColor": "none", "points": ports(fractions)},
        )
        if stubs:
            for qubit in range(first, last + 1):
                y = height_of(qubit) - origin
                drawing.edge((0, y), (op.width, y), parent=parent)

    ids = {q: drawing.reserve_id() for q in op.qubits if q not in op.targets or q in symbols}
    if spans_box:
        ids |= {q: ids[symbols[0]] for q in op.targets}
    chain = sorted(op.qubits)
    for upper, lower in zip(chain, chain[1:], strict=False):
        if ids[upper] == ids[lower]:
            continue
        style = {**CENTRED}
        if spans_box:
            if upper in op.targets:
                style["exitY"] = 1
            if lower in op.targets:
                style["entryY"] = 0
        if op.classical_controls:
            style |= CLASSICAL
        drawing.edge(source=ids[upper], target=ids[lower], style=style, parent=parent)

    for qubit in op.controls + op.classical_controls:
        draw_dot(drawing, centre, height_of(qubit) - origin, parent=parent, id=ids[qubit])
    for qubit in op.open_controls:
        draw_dot(
            drawing, centre, height_of(qubit) - origin, filled=False, parent=parent, id=ids[qubit]
        )
    for qubit in symbols:
        y = height_of(qubit) - origin
        match op.symbol:
            case Symbol.BOX:
                draw_box(
                    drawing,
                    centre,
                    y,
                    op.label,
                    wires=max(op.targets) - qubit + 1,
                    width=op.width,
                    tone=op.tone,
                    parent=parent,
                    id=ids[qubit],
                )
            case Symbol.PLUS:
                draw_plus(drawing, centre, y, parent=parent, id=ids[qubit])
            case Symbol.DOT:
                draw_dot(drawing, centre, y, parent=parent, id=ids[qubit])
            case Symbol.CROSS:
                draw_cross(drawing, centre, y, parent=parent, id=ids[qubit])
            case Symbol.METER:
                draw_meter(drawing, centre, y, parent=parent, id=ids[qubit])


def operation_shape(title: str, op: Operation) -> Shape:
    """Turn a single operation into a library entry."""
    drawing = Drawing()
    wires = max(op.qubits) + 1
    draw_operation(drawing, op, op.width / 2, lambda q: MARGIN + PITCH * q, stubs=True)
    height = (wires - 1) * PITCH + GATE
    return Shape(title=title, width=op.width, height=height, drawing=drawing)


class Circuit(BaseModel):
    """A circuit laid out as columns of operations."""

    title: str
    inputs: list[str] = Field(min_length=1)
    outputs: dict[int, str] = Field(default_factory=dict)
    bundles: tuple[int, ...] = ()
    columns: list[list[Operation]] = Field(min_length=1)

    @model_validator(mode="after")
    def check_columns(self) -> "Circuit":
        """Reject columns with overlapping operations or unknown wires."""
        for column in self.columns:
            spans = [q for op in column for q in range(min(op.qubits), max(op.qubits) + 1)]
            if len(spans) != len(set(spans)):
                raise ValueError(f"Operations overlap in a column of {self.title}")
            if max(spans) >= len(self.inputs):
                raise ValueError(f"{self.title} uses a wire that does not exist")
        return self

    @property
    def operations(self) -> list[Operation]:
        """Return the operations in execution order."""
        return [op for column in self.columns for op in column]

    def to_shape(self) -> Shape:
        """Lay out the circuit as a library entry."""
        drawing = Drawing()
        centres = []
        x = LABEL_WIDTH + (20 if self.bundles else GAP / 2)
        for column in self.columns:
            width = max(DOT if op.symbol is Symbol.BARRIER else op.width for op in column)
            centres.append(x + width / 2)
            x += width + GAP
        right = x

        def height_of(qubit: int) -> float:
            """Return the height of a wire."""
            return MARGIN + PITCH * qubit

        for qubit, label in enumerate(self.inputs):
            y = height_of(qubit)
            style = {**TEXT, "fontSize": LABEL_SIZE, "align": "right", "spacingRight": 3}
            drawing.vertex(0, y - MARGIN, LABEL_WIDTH, GATE, label, base="text", style=style)
            self._draw_wire(drawing, qubit, y, centres, right)
            if qubit in self.bundles:
                slash = {"shape": stencil.SLASH}
                drawing.vertex(LABEL_WIDTH + 7, y - 6, 6, 12, style=slash)
                note = {**TEXT, "fontSize": 9}
                drawing.vertex(LABEL_WIDTH + 4, y - 18, 14, 12, "n", base="text", style=note)
        for centre, column in zip(centres, self.columns, strict=True):
            for op in column:
                draw_operation(drawing, op, centre, height_of)
        for qubit, label in self.outputs.items():
            style = {**TEXT, "fontSize": LABEL_SIZE, "align": "left", "spacingLeft": 3}
            y = height_of(qubit) - MARGIN
            drawing.vertex(right, y, LABEL_WIDTH, GATE, label, base="text", style=style)
        width = right + (LABEL_WIDTH if self.outputs else 0)
        height = (len(self.inputs) - 1) * PITCH + GATE
        return Shape(title=self.title, width=width, height=height, drawing=drawing)

    def _draw_wire(
        self, drawing: Drawing, qubit: int, y: float, centres: list[float], right: float
    ) -> None:
        """Draw a wire that turns classical after a measurement."""
        measured = None
        used_later = qubit in self.outputs
        for centre, column in zip(centres, self.columns, strict=True):
            for op in column:
                if op.symbol is Symbol.METER and qubit in op.targets:
                    measured = centre
                elif measured is not None and qubit in op.classical_controls:
                    used_later = True
        if measured is None:
            drawing.edge((LABEL_WIDTH, y), (right, y))
            return
        drawing.edge((LABEL_WIDTH, y), (measured, y))
        if used_later:
            drawing.edge((measured, y), (right, y), style=CLASSICAL)
