"""Custom vector stencils embedded directly in cell styles."""

import base64
import zlib
from urllib.parse import quote


def encode(xml: str) -> str:
    """Encode stencil XML the way draw.io expects inside ``shape=stencil(...)``."""
    # Level 0 keeps the generated files byte-identical across zlib implementations.
    compressor = zlib.compressobj(0, zlib.DEFLATED, -15)
    data = compressor.compress(quote(xml, safe="~()*!.'").encode()) + compressor.flush()
    return f"stencil({base64.b64encode(data).decode()})"


def path(*steps: str) -> str:
    """Build a stencil path from compact steps such as ``M 0 0`` or ``L 10 5``.

    Supported commands are M (move), L (line), Q (quadratic), C (cubic),
    A (arc: radius x, radius y, sweep, x, y) and Z (close).
    """
    parts = []
    for step in steps:
        command, *n = step.split()
        match command:
            case "M":
                parts.append(f'<move x="{n[0]}" y="{n[1]}"/>')
            case "L":
                parts.append(f'<line x="{n[0]}" y="{n[1]}"/>')
            case "Q":
                parts.append(f'<quad x1="{n[0]}" y1="{n[1]}" x2="{n[2]}" y2="{n[3]}"/>')
            case "C":
                parts.append(
                    f'<curve x1="{n[0]}" y1="{n[1]}" x2="{n[2]}" y2="{n[3]}" '
                    f'x3="{n[4]}" y3="{n[5]}"/>'
                )
            case "A":
                parts.append(
                    f'<arc rx="{n[0]}" ry="{n[1]}" x-axis-rotation="0" large-arc-flag="0" '
                    f'sweep-flag="{n[2]}" x="{n[3]}" y="{n[4]}"/>'
                )
            case "Z":
                parts.append("<close/>")
            case _:
                raise ValueError(f"Unknown path command: {command}")
    return f"<path>{''.join(parts)}</path>"


def stencil(width: float, height: float, *strokes: str, outline: str = "") -> str:
    """Return an encoded stencil with an optional filled outline and stroked paths."""
    background = f"<background>{outline}</background>" if outline else ""
    first = "<fillstroke/>" if outline else ""
    body = "".join(f"{stroke}<stroke/>" for stroke in strokes)
    return encode(
        f'<shape w="{width}" h="{height}" aspect="variable" strokewidth="inherit">'
        f"{background}<foreground>{first}{body}</foreground></shape>"
    )


DIAL = stencil(
    40,
    40,
    path("M 8 28", "A 12 12 1 32 28"),
    path("M 20 28", "L 30 11"),
    path("M 24.5 13.5", "L 30 11", "L 30.8 17"),
)
CROSS = stencil(12, 12, path("M 0 0", "L 12 12"), path("M 12 0", "L 0 12"))
SLASH = stencil(10, 20, path("M 0 20", "L 10 0"))
GROUND = stencil(
    20,
    20,
    path("M 0 10", "L 8 10"),
    path("M 8 0", "L 8 20"),
    path("M 13 4", "L 13 16"),
    path("M 18 7", "L 18 13"),
)
JUNCTION = stencil(
    60, 20, path("M 0 10", "L 60 10"), path("M 22 2", "L 38 18"), path("M 38 2", "L 22 18")
)
CAPACITOR = stencil(
    60,
    20,
    path("M 0 10", "L 26 10"),
    path("M 26 0", "L 26 20"),
    path("M 34 0", "L 34 20"),
    path("M 34 10", "L 60 10"),
)
INDUCTOR = stencil(
    60,
    20,
    path(
        "M 0 10",
        "L 10 10",
        "A 5 7 1 20 10",
        "A 5 7 1 30 10",
        "A 5 7 1 40 10",
        "A 5 7 1 50 10",
        "L 60 10",
    ),
)
MEANDER = stencil(
    120,
    40,
    path(
        "M 0 20",
        "L 10 20",
        "L 10 10",
        "A 5 5 1 20 10",
        "L 20 30",
        "A 5 5 0 30 30",
        "L 30 10",
        "A 5 5 1 40 10",
        "L 40 30",
        "A 5 5 0 50 30",
        "L 50 10",
        "A 5 5 1 60 10",
        "L 60 30",
        "A 5 5 0 70 30",
        "L 70 10",
        "A 5 5 1 80 10",
        "L 80 30",
        "A 5 5 0 90 30",
        "L 90 10",
        "A 5 5 1 100 10",
        "L 100 30",
        "A 5 5 0 110 30",
        "L 110 20",
        "L 120 20",
    ),
)
DIAGONAL = stencil(40, 40, path("M 0 40", "L 40 0"))
COUPLER = stencil(
    120,
    40,
    path("M 0 5", "L 20 5", "C 35 5 35 17 50 17", "L 70 17", "C 85 17 85 5 100 5", "L 120 5"),
    path("M 0 35", "L 20 35", "C 35 35 35 23 50 23", "L 70 23", "C 85 23 85 35 100 35", "L 120 35"),
)
DETECTOR = stencil(30, 40, outline=path("M 0 0", "A 30 20 1 30 20", "A 30 20 1 0 40", "Z"))
GAUSSIAN = stencil(
    100, 40, path("M 0 40", "L 10 40", "C 35 40 38 0 50 0", "C 62 0 65 40 90 40", "L 100 40")
)
SQUARE_PULSE = stencil(
    100, 40, path("M 0 40", "L 20 40", "L 20 0", "L 80 0", "L 80 40", "L 100 40")
)
PINS = stencil(
    60,
    60,
    *(path(f"M {p} 0", f"L {p} 10") for p in (18, 26, 34, 42)),
    *(path(f"M {p} 50", f"L {p} 60") for p in (18, 26, 34, 42)),
    *(path(f"M 0 {p}", f"L 10 {p}") for p in (18, 26, 34, 42)),
    *(path(f"M 50 {p}", f"L 60 {p}") for p in (18, 26, 34, 42)),
)
