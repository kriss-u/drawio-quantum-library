"""Pydantic models for draw.io cells, drawings and shape libraries."""

import json
from typing import Literal
from urllib.parse import quote
from xml.etree import ElementTree as ET

from pydantic import BaseModel, ConfigDict, Field, NonNegativeFloat

ROOT = "1"

StyleValue = str | int | float
Point = tuple[float, float]


def web_font(family: str, variants: str = "") -> dict[str, StyleValue]:
    """Return the style entries that load a font from Google Fonts."""
    source = f"https://fonts.googleapis.com/css?family={family.replace(' ', '+')}{variants}"
    return {"fontFamily": family, "fontSource": quote(source, safe="")}


# Written on every cell so each property is visible and editable in draw.io.
INK: dict[str, StyleValue] = {
    "html": 1,
    "strokeColor": "#000000",
    "fontColor": "#000000",
    **web_font("STIX Two Text", ":400,400i"),
}


def _number(value: float) -> str:
    """Format a coordinate without a trailing ``.0``."""
    return f"{value:g}"


class Cell(BaseModel):
    """A single draw.io vertex or edge, positioned relative to its parent."""

    model_config = ConfigDict(frozen=True)

    id: str
    kind: Literal["vertex", "edge"]
    parent: str = ROOT
    value: str = ""
    base: str = ""
    style: dict[str, StyleValue] = Field(default_factory=dict)
    x: float = 0
    y: float = 0
    width: NonNegativeFloat = 0
    height: NonNegativeFloat = 0
    source: str | None = None
    target: str | None = None
    start: Point | None = None
    end: Point | None = None
    waypoints: tuple[Point, ...] = ()
    connectable: bool = True

    def style_string(self) -> str:
        """Serialise the style in draw.io's ``key=value;`` notation."""
        base = f"{self.base};" if self.base else ""
        return base + "".join(f"{key}={value};" for key, value in self.style.items())

    def to_element(self) -> ET.Element:
        """Return the ``mxCell`` element for this cell."""
        attributes = {
            "id": self.id,
            "value": self.value,
            "style": self.style_string(),
            self.kind: "1",
            "parent": self.parent,
        }
        if not self.connectable:
            attributes["connectable"] = "0"
        if self.source:
            attributes["source"] = self.source
        if self.target:
            attributes["target"] = self.target
        cell = ET.Element("mxCell", attributes)
        if self.kind == "vertex":
            geometry = {
                "x": _number(self.x),
                "y": _number(self.y),
                "width": _number(self.width),
                "height": _number(self.height),
                "as": "geometry",
            }
            ET.SubElement(cell, "mxGeometry", geometry)
            return cell
        node = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
        for name, point in (("sourcePoint", self.start), ("targetPoint", self.end)):
            if point:
                attributes = {"x": _number(point[0]), "y": _number(point[1]), "as": name}
                ET.SubElement(node, "mxPoint", attributes)
        if self.waypoints:
            array = ET.SubElement(node, "Array", {"as": "points"})
            for x, y in self.waypoints:
                ET.SubElement(array, "mxPoint", {"x": _number(x), "y": _number(y)})
        return cell

    def moved(self, dx: float, dy: float) -> "Cell":
        """Return a copy translated by ``(dx, dy)``."""

        def shift(point: Point) -> Point:
            """Translate one point."""
            return point[0] + dx, point[1] + dy

        return self.model_copy(
            update={
                "x": self.x + dx,
                "y": self.y + dy,
                "start": shift(self.start) if self.start else None,
                "end": shift(self.end) if self.end else None,
                "waypoints": tuple(shift(point) for point in self.waypoints),
            }
        )


class Drawing(BaseModel):
    """An ordered collection of cells; later cells are painted on top."""

    cells: list[Cell] = Field(default_factory=list)
    next_id: int = 2

    def reserve_id(self) -> str:
        """Allocate an id, so an edge can be painted before the cells it joins."""
        identifier = str(self.next_id)
        self.next_id += 1
        return identifier

    def vertex(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        value: str = "",
        *,
        base: str = "",
        style: dict[str, StyleValue] | None = None,
        parent: str = ROOT,
        id: str | None = None,
        connectable: bool = True,
    ) -> str:
        """Append a vertex and return its id."""
        cell = Cell(
            id=id or self.reserve_id(),
            kind="vertex",
            x=x,
            y=y,
            width=width,
            height=height,
            value=value,
            base=base,
            style=INK | {"fillColor": "none"} | (style or {}),
            parent=parent,
            connectable=connectable,
        )
        self.cells.append(cell)
        return cell.id

    def edge(
        self,
        start: Point | None = None,
        end: Point | None = None,
        *,
        source: str | None = None,
        target: str | None = None,
        waypoints: tuple[Point, ...] = (),
        value: str = "",
        style: dict[str, StyleValue] | None = None,
        parent: str = ROOT,
    ) -> str:
        """Append an edge given by free end points or by the cells it joins."""
        cell = Cell(
            id=self.reserve_id(),
            kind="edge",
            start=start,
            end=end,
            source=source,
            target=target,
            waypoints=waypoints,
            value=value,
            style=INK | {"endArrow": "none", "rounded": 0} | (style or {}),
            parent=parent,
        )
        self.cells.append(cell)
        return cell.id

    def place(self, other: "Drawing", x: float, y: float) -> None:
        """Copy another drawing into this one at the given offset."""
        ids = {cell.id: self.reserve_id() for cell in other.cells}
        for cell in other.cells:
            moved = cell.moved(x, y) if cell.parent == ROOT else cell
            self.cells.append(
                moved.model_copy(
                    update={
                        "id": ids[cell.id],
                        "parent": ids.get(cell.parent, ROOT),
                        "source": ids.get(cell.source),
                        "target": ids.get(cell.target),
                    }
                )
            )

    def to_element(self, *, math: bool = False) -> ET.Element:
        """Return the ``mxGraphModel`` element, optionally with MathJax switched on."""
        model = ET.Element("mxGraphModel", {"math": "1"} if math else {})
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", {"id": "0"})
        ET.SubElement(root, "mxCell", {"id": ROOT, "parent": "0"})
        root.extend(cell.to_element() for cell in self.cells)
        return model


class Shape(BaseModel):
    """A titled library entry."""

    title: str = Field(min_length=1)
    width: float = Field(gt=0)
    height: float = Field(gt=0)
    drawing: Drawing

    def to_entry(self) -> dict[str, str | float]:
        """Return the JSON object draw.io stores for a library entry."""
        return {
            "xml": ET.tostring(self.drawing.to_element(), encoding="unicode"),
            "w": self.width,
            "h": self.height,
            "aspect": "fixed",
            "title": self.title,
        }


class Library(BaseModel):
    """A draw.io custom library file."""

    name: str = Field(pattern=r"^[a-z0-9-]+$")
    title: str
    shapes: list[Shape] = Field(min_length=1)

    def to_xml(self) -> str:
        """Serialise to the ``mxlibrary`` format, one entry per line."""
        entries = [json.dumps(s.to_entry(), ensure_ascii=False) for s in self.shapes]
        element = ET.Element("mxlibrary")
        element.text = "[\n" + ",\n".join(entries) + "\n]"
        return ET.tostring(element, encoding="unicode") + "\n"
