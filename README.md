# Quantum computing library for draw.io

146 editable shapes for drawing quantum circuits, states and hardware in
[draw.io](https://app.diagrams.net) (diagrams.net). Every shape comes in three color editions:

| Edition | Look | Try it |
| --- | --- | --- |
| **plain** | Pure black and white, for papers | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fplain%2Fquantum-all-plain.xml) |
| **color** | Pastel fills with dark text | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fcolor%2Fquantum-all-color.xml) |
| **vivid** | Saturated fills with white text, for slides and posters | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fvivid%2Fquantum-all-vivid.xml) |

Labels are set in STIX Two, the Times-like typeface used by many journals. Each edition also has
a `-latex` version, such as `libraries/plain-latex/`, whose labels are LaTeX source that draw.io
typesets with MathJax. See [LaTeX labels](#latex-labels).

The links work once this repository is public on GitHub.

![Circuit templates, plain edition](docs/circuits-plain.png)

![Circuit templates, plain LaTeX edition](docs/circuits-plain-latex.png)

![Circuit templates, color edition](docs/circuits-color.png)

## Install

1. On GitHub, open a file in [`libraries/`](libraries), such as
   `libraries/plain/quantum-all-plain.xml`, and click **Download raw file**.
2. In draw.io, choose **File > Open library from > Device...**, then **Choose a file...**, and
   pick the downloaded file.
3. The shapes appear as a new section in the left sidebar. Drag them onto the canvas.

You can also drag the downloaded file from your computer onto the draw.io canvas.

If you see XML text instead of shapes, the file's contents were pasted into the diagram or the
file was opened in a browser. Undo, then follow the steps above. **File > Open from** does not
work either, because it expects a diagram and not a library.

Use `quantum-all-*.xml` for everything, or only the topics you need:

| Library | Contents |
| --- | --- |
| `quantum-gates` | Single-qubit, controlled, two-qubit and multi-qubit gates, unitary blocks, QFT, oracle |
| `quantum-elements` | Wires, registers, kets, controls, measurement (meter and script ℳ), reset, delay, barrier |
| `quantum-circuits` | Bell, GHZ, teleportation, superdense coding, Deutsch–Jozsa, Grover, QFT, phase estimation, Hadamard and SWAP tests, VQE ansatz, bit-flip code |
| `quantum-states` | Bloch spheres, energy levels, histograms, pulses, ZX-calculus |
| `quantum-hardware` | Superconducting, photonic, ion and atom devices, coupling maps, surface code, refrigerator, system blocks |

To see every shape, open a gallery from [`examples/`](examples) in draw.io.

## Draw a circuit

- Wires are 60 px apart and gates are 40 px high, so shapes snap to the default 10 px grid.
- Drop a register, then place gates on top of its wires. If a wire covers a gate, select the
  wire and choose **Arrange > To Back**.
- You can also join gates through the connection points on their left and right edges.

## Edit a shape

Each shape is made of native draw.io cells, not images. Fill, line and text colors, line width,
font and labels can all be changed in the Format panel.

Some symbols, such as CNOT and the meter, are groups. Click once to select the group, then click
a part to select only that part. **Arrange > Ungroup** separates them for good.

## LaTeX labels

1. Open a library from one of the `-latex` folders.
2. Turn on **Settings > Mathematical typesetting** (the **Extras** menu in the classic layout).
   This is a setting of each diagram; until it is on, labels show as source, such as `\(H\)`.
3. Double-click a label to edit its LaTeX. Inline math goes between `\(` and `\)`.

Math then appears in MathJax's LaTeX-style font and ordinary words stay in STIX Two. The
`-latex` galleries in `examples/` already have the setting on, so a copy of one is a quick start.

## Export for a paper

Use the plain edition and choose **File > Export as > PDF** with **Crop** enabled, then include
the PDF with `\includegraphics`. The result stays vector.

STIX Two loads from Google Fonts, so draw.io needs a network connection to show it unless the
font is installed on your computer.

## Develop

The files in `libraries/` and `examples/` are generated. Change the definitions in
`src/drawio_quantum/catalog/`, then rebuild and test with [uv](https://docs.astral.sh/uv/):

```sh
uv run drawio-quantum
uv run pytest
uv run ruff check
```

The tests simulate circuit templates (Bell, GHZ, teleportation, superdense coding, Grover, QFT
and bit-flip syndromes) and check that the plain edition contains only `#000000` and `#ffffff`.
