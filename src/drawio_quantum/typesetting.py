"""Label typesetting."""

import re

from drawio_quantum.model import Drawing

VARIABLE = re.compile(r"[α-ω]|(?<![A-Za-z</&])[a-z](?![A-Za-z>])")


def to_italic(label: str) -> str:
    """Set the variables in a label in italics."""
    return VARIABLE.sub(lambda match: f"<i>{match.group()}</i>", label)


def italicise(drawing: Drawing) -> Drawing:
    """Return a drawing whose labels have italic variables."""
    cells = [cell.model_copy(update={"value": to_italic(cell.value)}) for cell in drawing.cells]
    return Drawing(cells=cells, next_id=drawing.next_id)
