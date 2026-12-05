---
name: research-explore
description:
  Use in a repository that follows `research-standard` when the user wants a quick look, experiment
  or sweep that no declared output, finding or manuscript relies on, such as "try a quick plot". Not
  for strict work (use `research-standard`), relying on an exploratory result (use
  `research-promote`), or a numbered figure (use `multipanel-figure`).
---

# Explore

Exploring is a look, experiment or sweep that no declared output, stated finding or manuscript
relies on. The request authorizes it. It needs no specification, plan, independent critique,
simplifier review, pipeline rule, CI job or configuration manifest, and no design or planning skill.

This page is all exploring work needs. `research-standard` owns strict work and promotion, and is
loaded only at the hand-over below. Intended use decides the stage, and calling work exploring does
not make it so. When the intended use is unclear, ask.

## Limits

These limits restate `research-standard`'s safety floor, which governs if they differ. Explicit user
instructions and legal, institutional and data-use requirements take precedence.

- Never modify anything under `data/raw/`. Write derived data to a new file.
- Never skip, disable or loosen a check to get a result. Report the failure.
- Label every exploratory artifact and observation, and never state one as a finding.
- Report missingness before excluding or imputing.
- Record the effective settings with the run, and the seed whenever randomness is used.

## Do the work

Write artifacts under `results/exploratory/<name>/`, label them exploratory, and reuse validated
inputs. Save the command or runnable script with them. An isolated script takes its settings as
explicit arguments recorded with the run; a governed entry point keeps its configuration owner and
override guards. Exploring work may call shared code. Importable code shared by exploring work lives
under `src/<package_name>/exploratory/`, and a repository that keeps a `scripts/` folder puts
exploring scripts under `scripts/exploratory/`.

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

Stop and invoke `research-repo-standard:research-standard` before any part of the request that
changes code, configuration, defaults or inputs that strict work consumes. Do the same before a
declared output, stated finding, manuscript, supplement or reply relies on an exploratory value,
artifact or choice made after inspecting results. That part follows its gates and its promotion
rule. The exploring part still follows this page.

## Other repositories

In a repository that does not follow the standard, do the request by the repository's own
conventions. Keep the limits above, create no standard folders or notebook, and start no adoption.
Offer an adoption assessment only if the user asked for the standard's workflow.
