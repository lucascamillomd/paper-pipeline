---
name: reproducible-analysis
description:
  Use in a repository that follows the paper-pipeline standard for analysis, data, configuration or
  pipeline work that a paper, reported result or declared pipeline output relies on, such as "add a
  sensitivity analysis" or "change the exclusion rule". This includes exploratory and post hoc
  analyses that will be reported, and using a scratch result or a choice made from one in a paper,
  reported result or declared output, such as "use last week's clustering for figure 2" or "put that
  number in the paper". Also use to maintain that repository, including its code, dependencies,
  tests and CI, to clean it up for release, to assess whether any study repository is reproducible,
  or to adopt the standard. Not for a look that nothing relies on (use `scratch-analysis`), or for
  drawing a numbered figure (use `multipanel-figure`).
---

# Reproducible analysis

## Scope

This skill holds the paper-pipeline standard. Use it when creating a repository that supports a
scientific analysis, study, paper, or claim; when the user requests adoption or a compliance
assessment; or when maintaining a repository that already follows it. An ordinary task in an
ungoverned scientific repository does not initiate adoption. General-purpose software, teaching
repositories, and one-off projects that will never support a claim or declared output are outside
scope.

Explicit user instructions and legal, institutional, journal, and data-use requirements take
precedence. Report material conflicts and follow the higher-precedence instruction. Project choices
may override the documented seed, Python-version, and plotting-backend defaults; record the choice
in its owning configuration or contract. These conventions are separate from the scientific
invariants below.

Ask questions to understand the task better and catch what you might otherwise assume or overlook.
Ask proactively even if you can proceed without it.

## Stage

Work is **scratch** or **strict**. Intended use determines the stage, and the stage belongs to a
piece of work, never to the repository.

**Scratch** is a look, experiment or sweep that no declared output, stated finding or manuscript
relies on. Showing it in a lab meeting, talk or poster does not make it strict; label it exploratory
there. Resolve and invoke `scratch-analysis` for it, using `references/prerequisites.md`; that skill
owns how scratch work is done. Safety floor items 1, 2, 4, 5 and 6 bind scratch work, and
`scratch-analysis` restates them.

**Strict** is all other work, and the gates below apply to it unchanged. An exploratory or post hoc
analysis that will be reported is strict: those words describe its analysis status, not its stage.

Changing code, defaults or inputs consumed by strict work takes the applicable strict gate, even
when the immediate output goes under `results/exploratory/`. Strict code, pipeline rules and their
tests never import or read anything under an exploratory path, which holds scratch work only.

Calling work scratch or exploratory never moves it out of a gate its intended use requires. When the
intended use is unclear, ask; when the user is unavailable, treat the work as strict.

Before a declared output or stated finding relies on a scratch value, artifact, or choice made after
inspecting results, promote the work. This includes qualitative conclusions, settings selected from
a sweep, supplements and reviewer replies, even when no file is copied. Only the user authorizes
promotion. An explicit request to use a named scratch result for a stated finding or publication
figure authorizes promotion for that use. Propose promotion when reliance begins, and follow
[references/promotion.md](references/promotion.md).

## Change classification

Classify by scientific meaning, not file type. An inclusion rule inside configuration is still a
design decision. Investigate uncertainty before classifying; if scientific impact remains unclear,
use the full gate for dependent work. Existing authorization covers its stated scope: do not ask
again for work the user already authorized.

- **Full gate:** new or changed estimands, study design, statistical methodology, inclusion or
  exclusion rules, missing-data policy, causal interpretation, data contracts, pipeline structure,
  claim scope, or this standard's rules. Resolve and invoke `superpowers:brainstorming`, settle the
  design, write and commit the specification, obtain the critique that `references/analysis.md`
  requires, and obtain user review and approval. Then invoke `superpowers:writing-plans` and write
  the implementation plan before implementing. Reuse completed gates for the same scope in direct or
  delegated work.
- **Standard gate:** result-affecting work within the approved design, including analysis settings,
  figures, and software features. The request can supply authorization. Record the change using
  `references/governance.md` before presenting results and add checks appropriate to what can
  change. No separate specification or plan is required, and it needs no critique. A descriptive
  addition to a figure or table that supports no stated finding is standard gate, including any
  summary it computes. So is a numerical correction that restores the approved computation. A choice
  that would change a full-gate item takes the full gate, even as a correction for one participant
  or after results are known. A cutoff that decides who or what is analyzed is an inclusion rule.
  The covariates, cut-points and multiplicity rule of any model behind a stated finding are
  statistical methodology. A setting chosen because of the results it gave needs promotion under
  Stage.
- **Light path:** requested mechanical changes to documentation, comments, formatting, names, or
  tested cleanup within the simplifier profile's supported-use limits. Proceed without another
  confirmation or design artifacts. Escalate if results, public interfaces, or declared contracts
  may change. Removing, disabling, skipping, or loosening a test or validation constraint is never
  light path; classify by what it guards, with a failing check at standard gate or higher.
- **No gate:** read-only explanation, inspection, diagnosis, or status; also regeneration of
  declared outputs when code and configuration are verified unchanged since approval. Apply the
  replacement boundary in `references/governance.md`. An explanation request alone does not
  authorize edits.

## Safety floor

Stop and report a blocker rather than weakening these requirements.

1. **Raw data is immutable.** Nothing under `data/raw/` is ever modified. Corrections,
   harmonization, exclusions, and derived variables create new files under `data/interim/` or
   `data/processed/`. Cleanup paths are narrow, named, guarded, and cannot reach raw data.
2. **Never weaken a gate to make it pass.** Removing, disabling, skipping, or loosening a check
   weakens it. This includes reproducibility, provenance, validation, and covering tests.
3. **Estimands, inclusion rules, and data contracts change only with authorization.** Record the
   authorized change before presenting results built on it.
4. **Exploratory never silently becomes confirmatory.** Label exploratory observations whenever
   shared, and keep their exploratory or post hoc status when they are reported or promoted.
   Complete promotion of scratch results before relying on them as findings. Record post hoc changes
   and their rationale in `docs/LAB_NOTEBOOK.md` before presenting the result as if it were planned.
5. **No silent complete-case filtering.** Report missingness before exclusions or imputation.
   Inclusion and exclusion criteria are code, not prose.
6. **Randomness is declared, never invented.** When randomness is unavoidable, the seed is explicit
   recorded configuration; `references/configuration.md` owns the seed convention. A deterministic
   workflow gets no seed. Prefer deterministic algorithms when scientifically equivalent, and
   declare nondeterministic boundaries.
7. **Outputs are written transactionally.** Build a temporary artifact, validate it, and only then
   replace the declared destination. A failed run preserves the existing valid output and leaves no
   partial output at the declared destination.
8. **Configuration has one owner.** Every result-affecting setting has exactly one declared owner.
   Unknown, missing, duplicate-owned, or unrecorded result-affecting values fail before computation
   instead of defaulting silently, and a result-affecting value is never hidden in a code default.

## Project history

`docs/LAB_NOTEBOOK.md` is the only file that records project history. Every other file, including
code comments, docstrings, and documentation, describes the repository as it is now. Leave out notes
about earlier versions, replaced methods, removed options, renamed settings, and legacy behavior.
When a change makes text stale, rewrite it to the current state. Record history worth keeping in the
notebook; a change that needs no notebook entry needs no history note, because git keeps the diff.
Exploratory and post hoc labels state the current analysis status and stay. Report stale history in
unrelated files as follow-up.

## Routing

Read the sections relevant to the task and their linked dependencies. Do not load every reference or
repeat unchanged reading solely because a new file is touched. Broaden inspection when a change
crosses a contract boundary. Required capabilities resolve by exact name through the current host;
`references/prerequisites.md` owns resolution evidence, recovery, and host integration.

| Work                                                                                                       | Reference and relevant sections                                                                              |
| ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| New repository                                                                                             | [bootstrap](references/bootstrap.md): light set-up or design and interview, then the scaffold sections       |
| Adoption or reproducibility assessment                                                                     | [governance](references/governance.md): adoption; inspect each applicable contract with evidence             |
| Scientific/result-affecting changes, implementation choices, output replacement, code review, finalization | [governance](references/governance.md): records, consultation, destruction, review and waivers as applicable |
| Capability first use, installation, changed provenance, or host integration                                | [prerequisites](references/prerequisites.md)                                                                 |
| Structure, dependencies, lockfile, tool configuration, logging, CI, workflow, external runtimes            | [bootstrap](references/bootstrap.md): the affected contract only                                             |
| Initial project documentation or README reproduction instructions                                          | [bootstrap](references/bootstrap.md): generated README checklist; a spelling fix needs no scaffold review    |
| Settings, paths, loading, overrides, or provenance                                                         | [configuration](references/configuration.md)                                                                 |
| Data acquisition, registration, preprocessing, validation, or schemas                                      | [data](references/data.md)                                                                                   |
| Scratch work                                                                                               | invoke `scratch-analysis`, resolved through [prerequisites](references/prerequisites.md)                     |
| Relying on a scratch result                                                                                | Stage above; [promotion](references/promotion.md) before a finding relies on it                              |
| Scientific planning, estimands, inclusion, missingness, modeling, interpretation, reporting                | [analysis](references/analysis.md)                                                                           |
| Writing, continuing, or restructuring a manuscript                                                         | invoke `cowrite-manuscript`, resolved through [prerequisites](references/prerequisites.md)                   |
| Working through reviewer or coauthor comments on a manuscript                                              | invoke `revise-manuscript`, resolved through [prerequisites](references/prerequisites.md)                    |
| Figures, plotting, or schematics                                                                           | [figures](references/figures.md): scope and paths, then `scratch-analysis` or `multipanel-figure`            |

## Completion

Complete authorized implementation, required reviews, relevant checks, and artifact inspection
before reporting completion. Continue work independent of a pending question or failed capability. A
long run alone is not a reason to hand back an unfinished authorized task. Resolve routine
implementation choices within the approved design.

When tests, checks or scripts are slow, still run every check you normally would, and make them
finish sooner. Split the work into independent parts and run those at the same time, within the
machine's cores and memory. Write a script that only checks or measures something to finish in about
a minute, unless a reliable answer needs longer. Never save time by changing a declared setting or
sampling the data behind a declared result, and do not run jobs together that write the same file.

Use the repository's applicable formatting, lint, type, test, and verification interfaces. Inspect
generated tables, figures, profiles, and provenance; exit codes alone do not verify artifacts. Check
the diff and git status, preserving raw inputs and unrelated work. Report the whole task: what
changed, what was verified and how, remaining work, and manual or inaccessible boundaries. Never
claim a waived review or unavailable real host check passed.
