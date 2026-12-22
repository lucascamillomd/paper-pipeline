---
name: multipanel-figure
description:
  Use when making, revising or reviewing a numbered figure for a paper, preprint or grant, such as
  "make figure 2" or an Extended Data figure, usually with several panels. Covers the figure
  contract, panel sizing and layout, visual style, figure data, assembly, exports and final-size
  checks. Not for a quick scratch plot (use `scratch-analysis`), or for a schematic alone (use
  `nature-schematic`).
---

# Multi-panel figures

Plan, draw, assemble and check a publication figure. This skill owns the figure contract, panel
naming, figure data, assembly, publication exports and rendered-output QA.
[references/style.md](references/style.md) owns visual style.

In a repository that follows the paper-pipeline standard, `reproducible-analysis` governs scientific
choices through its gates, and its `references/figures.md` owns paths, code location and records. A
result under `results/exploratory/` is promoted through that skill before a numbered figure uses it.
Elsewhere follow the project's layout. Where it has none, write exports to
`figures/<figure_id>/<format>/`, figure data to `figure_data/<figure_id>/` and the contract to
`docs/FIGURE_CONTRACT.md`.

## Before plotting

Resolve `nature-figure` and `nature-schematic` by exact name when their step comes. If one is
missing, say so and continue with every other step, the exemplars and the style reference included.
In a repository that follows the standard, follow the `references/prerequisites.md` of
`reproducible-analysis` instead.

Invoke `nature-figure` for figure strategy, backend and technical checks. After invoking
`nature-figure`, view all [bundled exemplars](assets/figure-exemplars/) and infer their visual style
as additional guidance. If the host cannot view images, mention that and continue without the
exemplars. Then read [references/style.md](references/style.md) in full and apply it to every panel
and figure.

## Contract

Record this contract in `docs/FIGURE_CONTRACT.md` before plotting. Reuse an approved contract or
supplied decisions; obtain approval only for unresolved material choices:

```text
Figure identifier:
Core conclusion:
Scientific role:
Figure archetype:
Target journal or output:
Backend:
Final size:
Panel map:
Size table:
Encoding table:
Evidence hierarchy:
Statistics needed:
Figure data needed:
Image-integrity notes:
Reviewer risk:
Required export formats:
```

The core conclusion is one sentence with a verb. Every panel provides unique evidence; remove or
merge a panel when hiding it would not weaken the argument. Classify the figure as a quantitative
grid, schematic-led composite, image plate plus quantification, or asymmetric mixed-modality figure.
A main figure with more than one panel includes at least one schematic panel. Size each panel to its
content, and let a panel span rows or columns where it needs the room. Vary data representations
across figures and panels rather than defaulting to bar and scatter plots; choose informative forms
suited to the data, such as butterfly, volcano, or genotype plots, or diagrams mixed with plots.

The panel map identifies atomic panels by asset name and may record provisional manuscript letters
separately. The size table gives each panel's question, plot form, rows, mm per row and plot size,
within the ranges of `references/style.md` §1. The encoding table gives the color, marker, line and
icon of every condition, cohort, method and subject in the paper (§4).

Where panels show the same individual units, keep them in one order or give them a common
identifier, so a reader can follow a unit across panels. Record in the contract how a displayed
example was selected from the plotted data, and identify that example wherever its unit appears in
another panel.

## Layout proof

Before polishing any panel, build the final-size mock-up of `references/style.md` §1 and measure it:

```text
python scripts/layout_check.py mockup.png --width-mm 183 --panels panels.json
```

The script applies the empty-space check of §9. It prints the blank area a 10 mm and a 15 mm square
fit, each panel's blank share and the gap between neighbouring panels, and exits non-zero over a
limit. `panels.json` lists each panel's ink bounds in mm. It needs numpy and Pillow. Run it again on
the first assembly and on the final figure, and record each output in the figure record. A figure
with no recorded mock-up measurement is reported as unproofed, never as passing.

Once the mock-up passes, make every panel look better than a plain correct plot: refine alignment,
spacing, line weights, color and labels to the finish of the exemplars, within
`references/style.md`. Polish adds no mark, text or decoration that the data or the contract does
not support.

## Atomic panels and naming

Figure identifiers are `main_figure_<n>`, `extended_data_figure_<n>`, and
`supplementary_figure_<n>`. Atomic asset stems are the identifier's initials and number plus a
descriptive name: `mf1_{short_descriptive_name}`, `edf1_{short_descriptive_name}`,
`sf1_{short_descriptive_name}`. Each panel:

- has an explicit function or specification;
- reads a declared, validated input;
- reproduces on its own, without state from an earlier plotting session;
- exposes the statistics shown and maps to a figure-data file;
- omits manuscript panel letters from its filename and rendered plot; and
- uses the same atomic stem for its figure-data file and for every requested export format.

```text
main_figure_1/
├── svg/mf1_hazard_ratio_distribution.svg
├── pdf/mf1_hazard_ratio_distribution.pdf
├── tiff/mf1_hazard_ratio_distribution.tiff
└── png/mf1_hazard_ratio_distribution.png
```

## Figure data

Each quantitative panel exports its figure data as tidy CSV or TSV under `figure_data/<figure_id>/`.
The data recreate every quantitative mark. For a bar, box, violin, or mean with error bars, they
include the individual observations, not the summary alone. A model-estimate mark carries the
estimate, its uncertainty, and `n`. When a data-use restriction forbids releasing observations,
record the restriction in the figure record and export the finest permitted aggregate. Add a
`README.md` when columns, units, or derivation need explanation. Build the journal's "Source Data"
submission from these files in whatever container it requires.

## Schematic panels

Invoke `nature-schematic` for each schematic panel, in place of `nature-figure`'s schematic and
image-generation routes. Give every reviewer it starts the Type and Schematic panels sections of
`references/style.md`; they override its style record where the two differ. The panel gets its cell
from the size table and is tested in the mock-up before its rounds (§1, §7).

## Exports

For each atomic panel and assembled figure, export editable SVG and PDF, 600 dpi TIFF, and a PNG
preview, with text still editable in SVG and PDF. Each format has its own directory named by
lowercase extension, `<figure_id>/<format>/<asset>.<format>`; never place exports directly in the
figure's folder. A journal may add delivery formats; it never removes the editable exports.

## Assembly

Assemble when the panel map places more than one atomic panel in a figure and the contract records
no polish deferral. Assembly runs after all atomic panel exporters and after the panels pass
validation. It reuses the exported panels and never redraws them or changes their scientific
encoding. Export the assembled figure in the same four formats and per-format directories, with the
figure identifier as stem, for example `main_figure_1/svg/main_figure_1.svg`.

Panel letters are applied only at assembly and never change an asset name or its content.

## Cross-figure encoding

The same condition, method, cohort, control, and statistical meaning keeps the same color, marker,
line, and ordering across panels and figures, as the encoding table records. Document any compelling
exception in the figure record before implementing it. Write no sentence on a panel that explains
its encoding or says what is labelled; that belongs in the figure legend.

## QA checklist

Open and visually inspect the actual renderings and verify the data behind every quantitative mark.
Inspect both rendered SVG and rendered PDF at final physical size, run the visual self-check of
`references/style.md` §9, and record the outcome in `docs/FIGURE_CONTRACT.md`. File existence, a
successful export call, or a PNG preview alone is not evidence of correct editable exports. An
inaccessible renderer remains an explicit QA boundary, never an inferred pass.

- the one-sentence conclusion and panel evidence map still hold;
- final physical dimensions are correct, and each panel's plot size matches the size table;
- the layout measurements for the mock-up, the first assembly and the final figure are recorded;
- text is readable, selectable, and editable where expected;
- fonts, colors, line widths, and method encodings are consistent;
- labels, legends, annotations, and error bars do not overlap or clip;
- atomic panels contain no manuscript panel letter;
- assembled panel letters are correct and consistently placed;
- axes that invite comparison use defensible scales;
- red/green is never the only distinction and the figure still reads in grayscale where needed;
- `n`, replicate definitions, center, spread, tests, corrections, and comparisons are documented;
- figure-data files reproduce every quantitative mark;
- raster resolution is sufficient and TIFF output is 600 dpi;
- image panels have calibrated scale bars where applicable;
- crop, contrast, gamma, pseudo-color, stitching, and image reuse are documented; and
- a skeptical reviewer's most likely challenge has been addressed or disclosed.
