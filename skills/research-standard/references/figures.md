# Reference: plots and figures in the repository

This contract owns figure delivery scope, where figure code, exports, figure data and records live,
and the records a schematic panel keeps. `research-explore` owns how an exploratory plot is made,
saved and checked. `multipanel-figure` owns how a publication figure is planned, styled, named,
assembled, exported, and checked.

## Scope

**Exploratory delivery** is exploring work under SKILL.md's Stage. Resolve and invoke
`research-explore` for it, using `references/prerequisites.md`. It needs no figure contract and no
publication exports.

**Publication delivery** requires the pre-plot contract, figure data, editable exports and
publication QA of `multipanel-figure`. Resolve and invoke `multipanel-figure` for publication figure
strategy or delivery, using `references/prerequisites.md`, and follow it with the paths below.
Promoting an exploratory figure to publication triggers these requirements; calling a publication
deliverable a draft does not waive them.

Choose scope from the requested use and existing project contract. A quick exploratory PNG request
does not require publication exports or the publication figure skill. Existing approved delivery
requirements continue to apply unless the user changes them. Scientific decisions in either scope
follow SKILL.md's gates and `references/analysis.md`; selecting a new exclusion or model is not a
routine styling choice.

## Code and paths

Python is the default plotting backend. Preserve an approved alternative or the user's explicit
backend choice and record it with its runtime and reproduction command. A failed renderer does not
authorize switching backends silently. In Python, implement testable, importable functions under
`src/<package_name>/figures/<figure_id>/` with shared utilities under
`src/<package_name>/figures/common/{style,export,validation}.py`. Centralize palettes, typography,
dimensions, and export defaults in `style.py`. An approved alternative uses its project's tested
modules. Keep Snakemake rules as thin orchestration entry points.

The publication contract and its QA record live in `docs/FIGURE_CONTRACT.md`. Exports go to
`results/figures/<figure_id>/<format>/<asset>.<format>`, one directory per format named by lowercase
extension and never directly in `results/figures/<figure_id>/`. Figure data go to
`results/figure_data/<figure_id>/`.

A figure without a manuscript slot, exploratory ones included, uses `fig_<short_descriptive_name>`
as identifier and stem prefix. When it gets a slot, rename it in the figure record, the
`src/<package_name>/figures/<figure_id>/` package, and the `results/figures/` and
`results/figure_data/` paths together. A promoted plot is regenerated at the publication paths.

## Schematic panels

A schematic panel explains a relation and plots no data. For publication delivery, resolve and
invoke `nature-schematic` for it, using `references/prerequisites.md`.

The panel's figure data is a relation table, `results/figure_data/<figure_id>/<asset>.tsv`, with one
row per drawn relation: both endpoints, the relation type, its certainty, and a source locator.
Before delivery, check that the schematic draws each relation in its table with the right endpoints,
direction, and certainty, and draws nothing the table lacks.

Draft options and review rounds are scratch work under `references/governance.md`, and the delivered
build script is importable code under `src/<package_name>/figures/<figure_id>/`. Record the panel's
claim, the chosen option, the delivered round, and unresolved blockers in the figure record.

Every shape is drawn in code or comes from an asset whose source, licence, and credit line the
figure record names. An image from a generative model, or a trace or redrawing of one, enters a
publication schematic only after the user authorizes it for that panel. Check the target journal's
current policy on generated images and tell the user what it says before they decide. Report
submission eligibility separately from visual quality. Under image-integrity notes, record the
image's origin, the shapes derived from it, and any use of it as a layout guide.
