"""Shared dimensions, colours and style fragments."""

from enum import Enum

from drawio_quantum.model import StyleValue

BLACK = "#000000"
WHITE = "#ffffff"

GATE = 24
PITCH = 40
MARGIN = GATE / 2
DOT = 6
TARGET = 12
CROSS = 8
LABEL_SIZE = 12


class Tone(Enum):
    """Fill and stroke pairs taken from draw.io's standard palette."""

    PLAIN = (WHITE, BLACK)
    BLUE = ("#dae8fc", "#6c8ebf")
    GREEN = ("#d5e8d4", "#82b366")
    ORANGE = ("#ffe6cc", "#d79b00")
    YELLOW = ("#fff2cc", "#d6b656")
    RED = ("#f8cecc", "#b85450")
    CRIMSON = ("#f19c99", "#b85450")
    PURPLE = ("#e1d5e7", "#9673a6")
    GREY = ("#f5f5f5", "#666666")

    @property
    def style(self) -> dict[str, StyleValue]:
        """Return the style entries for this tone."""
        fill, stroke = self.value
        return {"fillColor": fill, "strokeColor": stroke}


SOLID: dict[str, StyleValue] = {"fillColor": BLACK, "strokeColor": BLACK}
TEXT: dict[str, StyleValue] = {
    "align": "center",
    "verticalAlign": "middle",
    "strokeColor": "none",
    "fillColor": "none",
    "fontSize": 14,
}
CLASSICAL: dict[str, StyleValue] = {"shape": "link", "width": 3}
DASHED: dict[str, StyleValue] = {"dashed": 1}
CENTRED: dict[str, StyleValue] = {
    "exitX": 0.5,
    "exitY": 0.5,
    "exitPerimeter": 0,
    "entryX": 0.5,
    "entryY": 0.5,
    "entryPerimeter": 0,
}


def ports(fractions: list[float]) -> str:
    """Return left and right connection points at the given relative heights."""
    points = [f"[{side},{fraction:.4g},0]" for fraction in fractions for side in (0, 1)]
    return "[" + ",".join(points) + "]"


def ket(label: str) -> str:
    """Wrap a label in ket notation."""
    return f"|{label}⟩"
