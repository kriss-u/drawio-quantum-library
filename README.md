# Quantum computing library for draw.io

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25844245.svg)](https://doi.org/10.5281/zenodo.25844245)

147 editable shapes for drawing quantum circuits, states and hardware in
[draw.io](https://app.diagrams.net) (diagrams.net). Every shape comes in three color editions:

| Edition | Look | Try it |
| --- | --- | --- |
| **plain** | Pure black and white, for papers | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fplain%2Fquantum-all-plain.xml) |
| **color** | Pastel fills with dark text | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fcolor%2Fquantum-all-color.xml) |
| **vivid** | Saturated fills with white text, for slides and posters | [Open in draw.io](https://app.diagrams.net/?splash=0&clibs=Uhttps%3A%2F%2Fraw.githubusercontent.com%2Fkriss-u%2Fdrawio-quantum-library%2Fmain%2Flibraries%2Fvivid%2Fquantum-all-vivid.xml) |

Labels are set in STIX Two, the Times-like typeface used by many journals.

![Circuit templates, plain edition](docs/circuits-plain.png)

![Circuit templates, color edition](docs/circuits-color.png)

## Install

1. On GitHub, open a file in [`libraries/`](libraries), such as
   `libraries/plain/quantum-all-plain.xml`, and click **Download raw file**.
2. In draw.io, choose **File > Open library from > Device...**, then **Choose a file...**, and
   pick the downloaded file.
3. The shapes appear in the left sidebar under **Quantum Computing**, or a name such as
   **Quantum Gates** for a single topic. Drag them onto the canvas.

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

- Gates are 24 px high and wires are 40 px apart. Registers and gates share the same offsets, so
  gates dropped on a register line up with its wires on the default 10 px grid.
- Drop a register, then place gates on top of its wires. If a wire covers a gate, select the
  wire and choose **Arrange > To Back**.
- You can also join gates through the connection points on their left and right edges.

## Edit a shape

Each shape is made of native draw.io cells, not images. Fill, line and text colors, line width,
font and labels can all be changed in the Format panel.

Some symbols, such as CNOT and the meter, are groups. Click once to select the group, then click
a part to select only that part. **Arrange > Ungroup** separates them for good.

Subscripts and superscripts are ordinary formatted text. For fractions, matrices and other LaTeX,
turn on **Settings > Mathematical typesetting** and type the source between `\(` and `\)` in any
label.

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

### Releases

Every push to `main` is tested, and then released if it needs a new version. The version comes
from the commit messages:

| Commit message | Next version after 0.1.0 |
| --- | --- |
| `fix: correct the SWAP symbol` | 0.1.1 |
| `feat: add a new gate` | 0.2.0 |
| `docs:`, `ci:`, `test:`, `chore:` | No release |

A release updates the version, citation date and changelog, publishes the libraries on GitHub and
is archived on Zenodo under the same DOI.

## License and citation

Everything here, shapes and code, is under the [MIT license](LICENSE). You can use the shapes in
papers, slides and commercial work, and figures you make with them need no credit line.

If the library helps your work, a citation is welcome. Use **Cite this repository** on GitHub, or
cite the DOI [10.5281/zenodo.25844245](https://doi.org/10.5281/zenodo.25844245), which always leads to the
latest version.
