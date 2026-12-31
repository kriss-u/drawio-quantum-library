"""Physical devices, qubit layouts and quantum system architecture."""

from drawio_quantum import stencil
from drawio_quantum.model import Drawing, Shape
from drawio_quantum.style import DASHED, SOLID, TEXT, Tone, ports

X_CHECKS = [
    [(0, 0), (0, 1), (1, 0), (1, 1)],
    [(1, 1), (1, 2), (2, 1), (2, 2)],
    [(0, 1), (0, 2)],
    [(2, 0), (2, 1)],
]
Z_CHECKS = [
    [(0, 1), (0, 2), (1, 1), (1, 2)],
    [(1, 0), (1, 1), (2, 0), (2, 1)],
    [(0, 0), (1, 0)],
    [(1, 2), (2, 2)],
]


def _device(title: str, shape: str, width: float, height: float, tone: Tone | None = None) -> Shape:
    """Build an entry from a stencil, tinted when it has a filled outline."""
    drawing = Drawing()
    colours = tone.style if tone else {}
    style = {"shape": shape, "points": ports([0.5]), **colours}
    drawing.vertex(0, 0, width, height, style=style)
    return Shape(title=title, width=width, height=height, drawing=drawing)


def _layered(
    title: str, size: float, inset: float, detail: str, tone: Tone, label: str = ""
) -> Shape:
    """Build a filled square and its line detail as separately editable parts."""
    drawing = Drawing()
    frame = {"strokeColor": "none", "points": ports([0.5])}
    group = drawing.vertex(0, 0, size, size, base="group", style=frame)
    body = size - 2 * inset
    drawing.vertex(
        inset, inset, body, body, label, style=tone.style, parent=group, connectable=False
    )
    line = {"shape": detail, "strokeColor": tone.value[1]}
    drawing.vertex(0, 0, size, size, style=line, parent=group, connectable=False)
    return Shape(title=title, width=size, height=size, drawing=drawing)


def _parallel(title: str, upper: str, lower: str) -> Shape:
    """Build two components in parallel between a pair of terminals."""
    drawing = Drawing()
    for x in (20, 80):
        drawing.edge((x, 10), (x, 60))
    drawing.edge((0, 35), (20, 35))
    drawing.edge((80, 35), (100, 35))
    for y, shape in ((0, upper), (50, lower)):
        drawing.vertex(20, y, 60, 20, style={"shape": shape})
    return Shape(title=title, width=100, height=70, drawing=drawing)


def _coupling_map(
    title: str, positions: list[tuple[int, int]], links: list[tuple[int, int]]
) -> Shape:
    """Build a qubit connectivity graph from grid positions and index pairs."""
    drawing = Drawing()
    ids = [drawing.reserve_id() for _ in positions]
    for a, b in links:
        drawing.edge(source=ids[a], target=ids[b], style={"strokeWidth": 2})
    for i, (row, column) in enumerate(positions):
        drawing.vertex(
            column * 50, row * 50, 30, 30, str(i), base="ellipse", style=Tone.BLUE.style, id=ids[i]
        )
    width = max(column for _, column in positions) * 50 + 30
    height = max(row for row, _ in positions) * 50 + 30
    return Shape(title=title, width=width, height=height, drawing=drawing)


def _grid(rows: int, columns: int) -> Shape:
    """Build a square-lattice coupling map."""
    positions = [(r, c) for r in range(rows) for c in range(columns)]
    links = [
        (a, b)
        for a, (r, c) in enumerate(positions)
        for b, (s, d) in enumerate(positions)
        if (s - r, d - c) in {(0, 1), (1, 0)}
    ]
    return _coupling_map(f"Coupling map, {rows}×{columns} grid", positions, links)


def _heavy_hex() -> Shape:
    """Build one 12-qubit heavy-hex cell."""
    positions = [(0, c) for c in range(5)] + [(1, 0), (1, 4)] + [(2, c) for c in range(5)]
    links = [(i, i + 1) for i in (0, 1, 2, 3, 7, 8, 9, 10)] + [(0, 5), (5, 7), (4, 6), (6, 11)]
    return _coupling_map("Coupling map, heavy-hex cell", positions, links)


def _surface_code() -> Shape:
    """Build a distance-3 rotated surface code patch."""
    drawing = Drawing()
    step, offset, bulge = 60, 40, 30

    def at(index: int) -> float:
        """Return the page coordinate of a data-qubit row or column."""
        return offset + index * step

    for checks, tone, name in ((X_CHECKS, Tone.RED, "X"), (Z_CHECKS, Tone.BLUE, "Z")):
        for check in checks:
            rows, columns = [r for r, _ in check], [c for _, c in check]
            x, y = at(min(columns)), at(min(rows))
            width, height = at(max(columns)) - x, at(max(rows)) - y
            style = {**tone.style, "fontSize": 14}
            if height == 0:
                top = rows[0] == 0
                style |= {"shape": "or", "direction": "north" if top else "south"}
                y, height = (y - bulge if top else y), bulge
            elif width == 0:
                left = columns[0] == 0
                style |= {"shape": "or", "direction": "west" if left else "east"}
                x, width = (x - bulge if left else x), bulge
            drawing.vertex(x, y, width, height, name, style=style)
    for row in range(3):
        for column in range(3):
            drawing.vertex(at(column) - 7, at(row) - 7, 14, 14, base="ellipse", style=SOLID)
    return Shape(title="Surface code, distance 3", width=200, height=200, drawing=drawing)


def _ion_trap() -> Shape:
    """Build a linear ion trap with five ions."""
    drawing = Drawing()
    for y in (0, 70):
        drawing.vertex(0, y, 220, 20, "RF electrode", style=Tone.GREY.style | {"fontSize": 11})
    drawing.edge((0, 45), (220, 45), style=DASHED)
    for i in range(5):
        drawing.vertex(20 + 40 * i, 35, 20, 20, "+", base="ellipse", style=Tone.PURPLE.style)
    return Shape(title="Linear ion trap", width=220, height=90, drawing=drawing)


def _atom_array() -> Shape:
    """Build a neutral-atom array with one blockaded pair."""
    drawing = Drawing()
    blockade = {
        **DASHED,
        "fillColor": "none",
        "strokeColor": "#b85450",
        "rounded": 1,
        "arcSize": 50,
    }
    drawing.vertex(0, 0, 80, 40, style=blockade)
    for row in range(3):
        for column in range(4):
            excited = row == 0 and column == 0
            tone = Tone.RED if excited else Tone.GREEN
            drawing.vertex(
                10 + 40 * column,
                10 + 40 * row,
                20,
                20,
                "r" if excited else "",
                base="ellipse",
                style=tone.style,
            )
    return Shape(
        title="Neutral-atom array with Rydberg blockade", width=160, height=120, drawing=drawing
    )


def _dilution_refrigerator() -> Shape:
    """Build a dilution refrigerator with typical stage temperatures."""
    drawing = Drawing()
    stages = [
        ("50 K", 200),
        ("4 K", 180),
        ("Still, 800 mK", 160),
        ("Cold plate, 100 mK", 140),
        ("Mixing chamber, 10 mK", 140),
    ]
    centre, spacing = 100, 50
    for x in (60, 100, 140):
        drawing.edge((x, 0), (x, spacing * len(stages)), style={"strokeColor": "#666666"})
    for i, (label, width) in enumerate(stages):
        drawing.vertex(
            centre - width / 2,
            i * spacing,
            width,
            20,
            label,
            style=Tone.YELLOW.style | {"fontSize": 11},
        )
    drawing.vertex(50, spacing * len(stages), 100, 40, "QPU", style=Tone.BLUE.style)
    return Shape(title="Dilution refrigerator", width=200, height=290, drawing=drawing)


def _component(title: str, label: str, tone: Tone) -> Shape:
    """Build a system architecture block."""
    drawing = Drawing()
    style = {"rounded": 1, "whiteSpace": "wrap", "arcSize": 10, **tone.style}
    drawing.vertex(0, 0, 120, 60, label, style=style)
    return Shape(title=title, width=120, height=60, drawing=drawing)


def _hybrid_loop() -> Shape:
    """Build the variational quantum-classical optimisation loop."""
    drawing = Drawing()
    box = {"rounded": 1, "whiteSpace": "wrap", "arcSize": 10}
    quantum = drawing.vertex(
        0, 30, 180, 60, "QPU<br>prepare and measure |ψ(θ)⟩", style=box | Tone.BLUE.style
    )
    classical = drawing.vertex(
        280, 30, 140, 60, "CPU<br>minimise ⟨H⟩", style=box | Tone.GREEN.style
    )
    arrow = {"endArrow": "classic", "exitPerimeter": 0, "entryPerimeter": 0}
    forward = {"exitX": 1, "exitY": 0.25, "entryX": 0, "entryY": 0.25}
    back = {"exitX": 0, "exitY": 0.75, "entryX": 1, "entryY": 0.75}
    drawing.edge(source=quantum, target=classical, style=arrow | forward)
    drawing.edge(source=classical, target=quantum, style=arrow | back)
    drawing.vertex(180, 15, 100, 24, "samples", base="text", style=TEXT | {"fontSize": 12})
    drawing.vertex(180, 80, 100, 24, "new θ", base="text", style=TEXT | {"fontSize": 12})
    return Shape(title="Hybrid variational loop", width=420, height=120, drawing=drawing)


def hardware_shapes() -> list[Shape]:
    """Return the hardware and architecture shapes."""
    line = [(0, column) for column in range(5)]
    return [
        _device("Josephson junction", stencil.JUNCTION, 60, 20),
        _device("Capacitor", stencil.CAPACITOR, 60, 20),
        _device("Inductor", stencil.INDUCTOR, 60, 20),
        _parallel("Transmon (junction and shunt capacitor)", stencil.JUNCTION, stencil.CAPACITOR),
        _parallel("SQUID loop", stencil.JUNCTION, stencil.JUNCTION),
        _parallel("LC resonator", stencil.INDUCTOR, stencil.CAPACITOR),
        _device("Meandered readout resonator", stencil.MEANDER, 120, 40),
        _layered("Beam splitter", 40, 0, stencil.DIAGONAL, Tone.BLUE),
        _device("Directional coupler", stencil.COUPLER, 120, 40),
        _device("Single-photon detector", stencil.DETECTOR, 30, 40, Tone.GREY),
        _coupling_map("Coupling map, 5-qubit line", line, [(i, i + 1) for i in range(4)]),
        _grid(3, 3),
        _heavy_hex(),
        _surface_code(),
        _ion_trap(),
        _atom_array(),
        _dilution_refrigerator(),
        _layered("Quantum chip", 60, 10, stencil.PINS, Tone.BLUE, "QPU"),
        _component("Quantum processor", "Quantum processor<br>(QPU)", Tone.BLUE),
        _component("Classical compute", "Classical compute<br>(CPU / GPU)", Tone.GREEN),
        _component("Transpiler", "Transpiler", Tone.ORANGE),
        _component("Control electronics", "Control electronics<br>(AWG, readout)", Tone.YELLOW),
        _component("Error correction decoder", "QEC decoder", Tone.RED),
        _component("Error mitigation", "Error mitigation", Tone.PURPLE),
        _component("Job queue", "Job queue", Tone.GREY),
        _hybrid_loop(),
    ]
