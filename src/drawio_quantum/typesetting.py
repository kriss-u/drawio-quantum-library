"""Label conversion to italic STIX text or to LaTeX for draw.io's MathJax support."""

import re
from enum import Enum

from drawio_quantum.model import Drawing

COMMANDS = {
    "†": r"\dagger",
    "⊗": r"\otimes",
    "⟩": r"\rangle",
    "⟨": r"\langle",
    "ℳ": r"\mathcal{M}",
    "ψ": r"\psi",
    "φ": r"\varphi",
    "θ": r"\theta",
    "λ": r"\lambda",
    "α": r"\alpha",
    "β": r"\beta",
    "ω": r"\omega",
    "π": r"\pi",
    "Φ": r"\Phi",
    "−": "-",
}
TAGS = {"<sub>": "_{", "<sup>": "^{", "</sub>": "}", "</sup>": "}"}
OPERATORS = r"iSWAP|SWAP|QFT|ECR|fSim|MS"
QUANTITY = re.compile(r"\d+ m?K")
WORD = re.compile(r"[A-Za-z]{2,}")
KET_OR_GREEK = re.compile(r"[|⟨][^|⟩ ]+[|⟩]|[α-ω]")
VARIABLE = re.compile(r"[α-ω]|(?<![A-Za-z</&])[a-z](?![A-Za-z>])")


def to_math(text: str) -> str:
    """Convert a purely mathematical HTML label to inline LaTeX."""
    text = re.sub(rf"√({OPERATORS}|[A-Z])", r"\\sqrt{\1}", text)
    text = re.sub(rf"(?<![A-Za-z])({OPERATORS})(?![A-Za-z])", r"\\mathrm{\1}", text)
    for tag, replacement in TAGS.items():
        text = text.replace(tag, replacement)
    for symbol, command in COMMANDS.items():
        text = re.sub(f"{symbol}(?=[A-Za-z])", lambda _, c=command: f"{c} ", text)
        text = text.replace(symbol, command)
    return rf"\({text}\)"


def _line_to_latex(line: str) -> str:
    """Convert one line, leaving ordinary words as text."""
    bare = re.sub(rf"<su[bp]>.*</su[bp]>|(?<![A-Za-z])({OPERATORS})(?![A-Za-z])", "", line)
    if WORD.search(bare) or QUANTITY.fullmatch(line):
        return KET_OR_GREEK.sub(lambda match: to_math(match.group()), line)
    return to_math(line)


def to_latex(label: str) -> str:
    """Convert a label to LaTeX, line by line."""
    return "<br>".join(_line_to_latex(line) if line else "" for line in label.split("<br>"))


def to_italic(label: str) -> str:
    """Set the variables in a label in italics."""
    return VARIABLE.sub(lambda match: f"<i>{match.group()}</i>", label)


class Typesetting(Enum):
    """How labels are written."""

    TEXT = "text"
    LATEX = "latex"

    def apply(self, drawing: Drawing) -> Drawing:
        """Return a drawing with converted labels."""
        convert = to_latex if self is Typesetting.LATEX else to_italic
        cells = [cell.model_copy(update={"value": convert(cell.value)}) for cell in drawing.cells]
        return Drawing(cells=cells, next_id=drawing.next_id)
