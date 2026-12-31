"""Colour editions derived from the base drawings."""

from collections.abc import Callable
from enum import Enum

from drawio_quantum.model import Cell, Drawing, StyleValue
from drawio_quantum.style import BLACK, WHITE, Tone

VIVID = {
    Tone.BLUE: ("#0072b2", "#004c78"),
    Tone.GREEN: ("#00795a", "#00523d"),
    Tone.ORANGE: ("#b84a00", "#7d3200"),
    Tone.YELLOW: ("#8a6500", "#5c4300"),
    Tone.RED: ("#b3263a", "#7a1827"),
    Tone.CRIMSON: ("#b3263a", "#7a1827"),
    Tone.PURPLE: ("#7b4fa3", "#523370"),
    Tone.GREY: ("#5f6368", "#3c4043"),
}
VIVID_FILLS = {tone.value[0]: fill for tone, (fill, _) in VIVID.items()}
VIVID_LINES = {tone.value[1]: line for tone, (_, line) in VIVID.items()}


def plain(cell: Cell) -> Cell:
    """Reduce a cell to pure black and white."""
    style = {key: value for key, value in cell.style.items() if key != "opacity"}
    for key in ("strokeColor", "fontColor"):
        if style.get(key, "none") != "none":
            style[key] = BLACK
    fill = style.get("fillColor", "none")
    # X spiders become solid so they stay distinguishable from Z spiders without colour.
    if fill in (BLACK, Tone.CRIMSON.value[0]):
        style |= {"fillColor": BLACK, "fontColor": WHITE}
    elif fill != "none":
        style["fillColor"] = WHITE
    return cell.model_copy(update={"style": style})


def color(cell: Cell) -> Cell:
    """Keep the pastel base colours."""
    return cell


def vivid(cell: Cell) -> Cell:
    """Use saturated fills with white text."""
    style: dict[str, StyleValue] = dict(cell.style)
    fill, line = str(style.get("fillColor")), str(style.get("strokeColor"))
    font = str(style.get("fontColor"))
    if fill in VIVID_FILLS:
        style["fillColor"] = VIVID_FILLS[fill]
        style["fontColor"] = WHITE
    style["strokeColor"] = VIVID_LINES.get(line, line)
    if font in VIVID_LINES:
        style["fontColor"] = VIVID_LINES[font]
    return cell.model_copy(update={"style": style})


class Theme(Enum):
    """The published editions of every library."""

    PLAIN = "plain"
    COLOR = "color"
    VIVID = "vivid"

    @property
    def restyle(self) -> Callable[[Cell], Cell]:
        """Return the function that converts a base cell to this edition."""
        return {Theme.PLAIN: plain, Theme.COLOR: color, Theme.VIVID: vivid}[self]

    def apply(self, drawing: Drawing) -> Drawing:
        """Return a drawing in this edition."""
        cells = [self.restyle(cell) for cell in drawing.cells]
        return Drawing(cells=cells, next_id=drawing.next_id)
