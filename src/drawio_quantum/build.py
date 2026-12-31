"""Build the library files and the example gallery."""

from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

from drawio_quantum.catalog.elements import circuit_elements
from drawio_quantum.catalog.gates import multi_qubit_gates, single_qubit_gates
from drawio_quantum.catalog.hardware import hardware_shapes
from drawio_quantum.catalog.states import state_shapes
from drawio_quantum.catalog.templates import circuit_templates
from drawio_quantum.model import Drawing, Library, Shape
from drawio_quantum.style import TEXT
from drawio_quantum.theme import Theme
from drawio_quantum.typesetting import Typesetting

PROJECT = Path(__file__).resolve().parents[2]
PAGE_WIDTH = 1100


def topic_libraries() -> list[Library]:
    """Return one library per topic."""
    gates = single_qubit_gates() + multi_qubit_gates()
    return [
        Library(name="quantum-gates", title="Gates", shapes=gates),
        Library(name="quantum-elements", title="Circuit elements", shapes=circuit_elements()),
        Library(name="quantum-circuits", title="Circuit templates", shapes=circuit_templates()),
        Library(name="quantum-states", title="States and notation", shapes=state_shapes()),
        Library(name="quantum-hardware", title="Hardware", shapes=hardware_shapes()),
    ]


def themed_libraries(theme: Theme, typesetting: Typesetting = Typesetting.TEXT) -> list[Library]:
    """Return the topic libraries and the combined one in a given edition."""
    suffix = theme.value + ("-latex" if typesetting is Typesetting.LATEX else "")
    topics = topic_libraries()
    everything = [shape for library in topics for shape in library.shapes]
    combined = Library(name="quantum-all", title="Everything", shapes=everything)
    return [
        Library(
            name=f"{library.name}-{suffix}",
            title=library.title,
            shapes=[
                shape.model_copy(update={"drawing": typesetting.apply(theme.apply(shape.drawing))})
                for shape in library.shapes
            ],
        )
        for library in [*topics, combined]
    ]


def gallery_page(shapes: list[Shape]) -> Drawing:
    """Arrange captioned shapes in rows."""
    page = Drawing()
    x = y = 40.0
    row_height = 0.0
    for shape in shapes:
        slot = max(shape.width, 120)
        if x + slot > PAGE_WIDTH:
            x, y, row_height = 40.0, y + row_height + 70, 0.0
        page.place(shape.drawing, x + (slot - shape.width) / 2, y)
        caption = {**TEXT, "fontSize": 10, "whiteSpace": "wrap", "verticalAlign": "top"}
        page.vertex(x, y + shape.height + 18, slot, 30, shape.title, base="text", style=caption)
        x += slot + 30
        row_height = max(row_height, shape.height)
    return page


def gallery(theme: Theme, typesetting: Typesetting = Typesetting.TEXT) -> str:
    """Return a draw.io file with one page per topic library."""
    file = ET.Element("mxfile")
    for library in themed_libraries(theme, typesetting)[:-1]:
        diagram = ET.SubElement(file, "diagram", {"id": library.name, "name": library.title})
        diagram.append(
            gallery_page(library.shapes).to_element(math=typesetting is Typesetting.LATEX)
        )
    ET.indent(file)
    return ET.tostring(file, encoding="unicode") + "\n"


def outputs() -> dict[Path, str]:
    """Return the content of every generated file, keyed by relative path."""
    files = {}
    for theme, typesetting in product(Theme, Typesetting):
        latex = typesetting is Typesetting.LATEX
        edition = f"{theme.value}-latex" if latex else theme.value
        for library in themed_libraries(theme, typesetting):
            files[Path("libraries") / edition / f"{library.name}.xml"] = library.to_xml()
        files[Path("examples") / f"gallery-{edition}.drawio"] = gallery(theme, typesetting)
    return files


def main() -> None:
    """Write all generated files into the project."""
    for relative, content in outputs().items():
        destination = PROJECT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
        print(f"{relative} ({len(content) // 1024} KiB)")


if __name__ == "__main__":
    main()
