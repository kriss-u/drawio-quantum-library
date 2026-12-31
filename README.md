# Quantum computing library for draw.io

144 editable shapes for drawing quantum circuits, states and hardware in
[draw.io](https://app.diagrams.net) (diagrams.net). Every shape comes in three editions:

| Edition | Look | Try it |
| --- | --- | --- |
| **plain** | Pure black and white, for papers | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fplain%2Fquantum-all-plain.xml) |
| **color** | Pastel fills with dark text | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fcolor%2Fquantum-all-color.xml) |
| **vivid** | Saturated fills with white text, for slides and posters | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fvivid%2Fquantum-all-vivid.xml) |

The links work once this repository is public on GitHub.

![Circuit templates, plain edition](docs/circuits-plain.png)

![Circuit templates, color edition](docs/circuits-color.png)

## Install

1. Download a file from [`libraries/`](libraries).
2. In draw.io, choose **File > Open Library from > Device** and pick the file.

Use `quantum-all-*.xml` for everything, or only the topics you need:

| Library | Contents |
| --- | --- |
| `quantum-gates` | Single-qubit, controlled, two-qubit and multi-qubit gates, unitary blocks, QFT, oracle |
| `quantum-elements` | Wires, registers, kets, controls, measurement, reset, delay, barrier |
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

## Export for a paper

Use the plain edition and choose **File > Export as > PDF** with **Crop** enabled, then include
the PDF with `\includegraphics`. The result stays vector.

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
