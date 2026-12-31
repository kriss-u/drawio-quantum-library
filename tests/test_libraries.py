"""Structural checks on the generated files."""

import json
import re
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

import pytest

from drawio_quantum.build import PROJECT, outputs, themed_libraries
from drawio_quantum.catalog.hardware import X_CHECKS, Z_CHECKS
from drawio_quantum.model import Library
from drawio_quantum.theme import Theme
from drawio_quantum.typesetting import Typesetting, to_latex

FILES = outputs()
LIBRARIES = [
    library
    for theme, typesetting in product(Theme, Typesetting)
    for library in themed_libraries(theme, typesetting)
]


def cells_of(text: str) -> list[ET.Element]:
    """Return every cell in a serialised library."""
    entries = json.loads(ET.fromstring(text).text)
    return [cell for entry in entries for cell in ET.fromstring(entry["xml"]).iter("mxCell")]


def style_of(cell: ET.Element) -> dict[str, str]:
    """Parse the key-value part of a cell style."""
    items = [item for item in cell.get("style", "").split(";") if "=" in item]
    return dict(item.split("=", 1) for item in items)


@pytest.mark.parametrize("library", LIBRARIES, ids=lambda library: library.name)
def test_library_is_well_formed(library: Library) -> None:
    """Every entry parses, has unique ids and only valid references."""
    text = library.to_xml()
    # draw.io only treats a file as a library when it starts with exactly this tag.
    assert text.startswith("<mxlibrary>")
    entries = json.loads(ET.fromstring(text).text)
    assert all({"xml", "w", "h", "title"} <= entry.keys() for entry in entries)
    titles = [entry["title"] for entry in entries]
    assert len(titles) == len(set(titles))
    for entry in entries:
        cells = list(ET.fromstring(entry["xml"]).iter("mxCell"))
        ids = [cell.get("id") for cell in cells]
        assert len(ids) == len(set(ids)), entry["title"]
        for cell in cells:
            for key in ("parent", "source", "target"):
                assert cell.get(key) is None or cell.get(key) in ids, entry["title"]


@pytest.mark.parametrize("library", LIBRARIES, ids=lambda library: library.name)
def test_colours_are_explicit(library: Library) -> None:
    """Every cell exposes its line and text colour, and every vertex its fill."""
    for cell in cells_of(library.to_xml()):
        if cell.get("id") in ("0", "1"):
            continue
        style = style_of(cell)
        keys = ["strokeColor", "fontColor"] + (["fillColor"] if cell.get("vertex") else [])
        assert style["fontFamily"].startswith("STIX Two")
        for key in keys:
            assert re.fullmatch(r"none|#[0-9a-f]{6}", style[key])


def test_plain_edition_is_black_and_white() -> None:
    """The plain files contain no colour other than pure black and white."""
    plain = [text for path, text in FILES.items() if "plain" in path.name]
    assert len(plain) == 14
    for text in plain:
        assert set(re.findall(r"#[0-9a-fA-F]{6}\b", text)) == {"#000000", "#ffffff"}
        assert "opacity" not in text


@pytest.mark.parametrize("path", FILES, ids=str)
def test_committed_file_is_current(path: Path) -> None:
    """The files in the repository match the generator."""
    assert (PROJECT / path).read_text(encoding="utf-8") == FILES[path]


def test_files_carry_no_tool_attribution() -> None:
    """Generated files do not name the tools used to write them."""
    for text in FILES.values():
        assert not re.search(r"claude|anthropic|generated (by|with)|co-authored", text, re.I)


def test_surface_code_checks_commute() -> None:
    """Every X check overlaps every Z check on an even number of qubits."""
    assert len(X_CHECKS) + len(Z_CHECKS) == 8
    for x_check in X_CHECKS:
        for z_check in Z_CHECKS:
            assert len(set(x_check) & set(z_check)) % 2 == 0


@pytest.mark.parametrize(
    ("label", "expected"),
    [
        ("R<sub>x</sub>(θ)", r"\(R_{x}(\theta)\)"),
        ("R<sub>xx</sub>(θ)", r"\(R_{xx}(\theta)\)"),
        ("√X<sup>†</sup>", r"\(\sqrt{X}^{\dagger}\)"),
        ("|0⟩<sup>⊗n</sup>", r"\(|0\rangle^{\otimes n}\)"),
        ("√iSWAP", r"\(\sqrt{\mathrm{iSWAP}}\)"),
        ("ℳ", r"\(\mathcal{M}\)"),
        ("Prep |ψ⟩", r"Prep \(|\psi\rangle\)"),
        ("CPU<br>minimise ⟨H⟩", r"CPU<br>minimise \(\langle H\rangle\)"),
        ("Delay", "Delay"),
        ("50 K", "50 K"),
    ],
)
def test_latex_conversion(label: str, expected: str) -> None:
    """Mathematics becomes LaTeX and ordinary words stay text."""
    assert to_latex(label) == expected


def test_latex_labels_have_no_unicode_mathematics() -> None:
    """No label in the LaTeX editions relies on Unicode math symbols."""
    for theme in Theme:
        library = themed_libraries(theme, Typesetting.LATEX)[-1]
        for cell in cells_of(library.to_xml()):
            assert cell.get("value", "").isascii()
