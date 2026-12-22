---
name: scratch-analysis
description:
  Use in a repository that follows the paper-pipeline standard when the user wants a quick look,
  experiment or sweep that no paper, reported result or declared pipeline output relies on, such as
  "try a quick plot" or "put that plot on my poster". This includes work shown only in a lab
  meeting, talk or poster. Not for an analysis that will be reported, even one called exploratory or
  post hoc, or for using a scratch result or a choice made from one in a paper, reported result or
  declared output (use `reproducible-analysis` for both), or for a numbered figure (use
  `multipanel-figure`).
---

# Scratch analysis

Scratch work is a look, experiment or sweep that no declared output, stated finding or manuscript
relies on. Showing it in a lab meeting, talk or poster does not make it strict. The request
authorizes it. It needs no specification, plan, independent critique, simplifier review, pipeline
rule, CI job or configuration manifest, and no design or planning skill.

This page is all scratch work needs. `reproducible-analysis` owns strict work, which is everything
else, and promotion, which turns scratch work into strict work. That skill is loaded only at the
hand-over below. Intended use decides the stage, and calling work scratch or exploratory does not
make it so: an exploratory or post hoc analysis that will be reported is strict. When the intended
use is unclear, ask; when the user is unavailable, treat the work as strict.

## Limits

These limits restate `reproducible-analysis`'s safety floor, which governs if they differ. Explicit
user instructions and legal, institutional and data-use requirements take precedence.

- Never modify anything under `data/raw/`. Write derived data to a new file.
- Never skip, disable or loosen a check to get a result. Report the failure.
- Label every artifact and observation exploratory, also on a slide or poster, and never state one
  as a finding.
- Report missingness before excluding or imputing.
- Record the effective settings with the run, and the seed whenever randomness is used.

## Do the work

Write and keep artifacts under `results/exploratory/<name>/`, label them exploratory, and reuse
validated inputs. Save the command or runnable script with them. An isolated script takes its
settings as explicit arguments recorded with the run; a governed entry point keeps its configuration
owner and override guards. Scratch work may call shared code. Importable code shared by scratch work
lives under `src/<package_name>/exploratory/`.

One `docs/LAB_NOTEBOOK.md` entry may cover a coherent sweep. Record the question, input identifiers,
code revision or saved working copy, effective settings and applicable seeds, output paths, and what
was observed.

## Plots

Produce the requested artifact, such as a single PNG for a lab meeting. Reuse the user's axes, plot
type, inputs and requested output path, and export only the requested formats. Save the rendering
and the data behind every quantitative mark together under one stem that starts with `fig_`. The
data are tidy CSV or TSV, with the individual observations behind any summary unless a data-use
restriction forbids it.

Open and visually inspect the actual rendering. Check the data behind each mark, the units, labels
and statistics, and that nothing overlaps or is clipped. Record the outcome in the notebook entry.
An inaccessible renderer is an explicit QA boundary, never an inferred pass. Do not invent a
conclusion.

## Hand over

Stop and invoke `paper-pipeline:reproducible-analysis` before any strict part of the request:

- an analysis that will be reported
- a change to code, configuration, defaults or inputs that strict work consumes
- a declared output, stated finding, manuscript, supplement or reply that relies on a scratch value,
  artifact or choice made after inspecting results

That part follows its gates and its promotion rule. The scratch part still follows this page.

## Other repositories

In a repository that does not follow the standard, do the request by the repository's own
conventions. Keep the limits above, create no standard folders or notebook, and start no adoption.
Offer an adoption assessment only if the user asked for the standard's workflow.
