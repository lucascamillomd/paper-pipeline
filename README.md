# paper-pipeline

Could a colleague reproduce Figure 1 from your repository? Open the project in **Claude Code** or
**Codex** and ask for a read-only assessment. The `reproducible-analysis` skill traces the evidence
in your files and identifies gaps you can address before sharing the study.

The plugin also helps you start a new study, draw an editable schematic, write a LaTeX paper and
respond to reviewers. Start with the task at hand.

## Install in your CLI

<details>
<summary><strong>Claude Code</strong> · Install and enable updates</summary>

Run these commands **inside Claude Code**, one at a time.

```text
/plugin marketplace add lucascamillomd/paper-pipeline
/plugin install paper-pipeline@paper-pipeline
```

Run `/reload-plugins` or start a new session. Type `/paper-pipeline:` to see the plugin's skills.

For automatic updates, open `/plugin`, choose **Marketplaces**, select **paper-pipeline** and choose
**Enable auto-update**. To update manually, run `/plugin marketplace update paper-pipeline` and
reload the plugins.

</details>

<details>
<summary><strong>Codex</strong> · Install and update the plugin</summary>

Run these commands **in your shell**, then start `codex` from the study directory.

```bash
codex plugin marketplace add lucascamillomd/paper-pipeline
codex plugin add paper-pipeline@paper-pipeline
```

Type `$paper-pipeline:` in the Codex prompt to filter the skill picker, or open `/skills` and choose
**List skills**. Codex refreshes Git marketplaces on startup. To refresh this one immediately, run
`codex plugin marketplace upgrade paper-pipeline` in your shell.

</details>

## Try it on your study

In either CLI, describe what you want in ordinary language. For an existing repository, try this
first.

> Assess this repository against paper-pipeline. Trace Figure 1 back to its inputs and tell me which
> steps another researcher could reproduce. Leave the files as they are.

<details>
<summary><strong>Claude Code example</strong> · Assess a repository with a slash command</summary>

In the Claude Code prompt, type the command, press **Tab** to complete the highlighted skill, then
add your question.

```text
/paper-pipeline:reproducible-analysis Assess this repo. Can a colleague reproduce Figure 1?
```

</details>

<details>
<summary><strong>Codex example</strong> · Turn the Methods into a schematic</summary>

In the Codex prompt, type `$paper-pipeline:nature-schematic`. Press **Enter** in the picker to
insert the skill, then describe the figure.

```text
$paper-pipeline:nature-schematic Draw the cohort selection workflow from the Methods.
```

</details>

## Choose a skill

For analysis, one question picks the skill: **will a paper, a reported result or a declared pipeline
output rely on this work?**

- **No:** use `scratch-analysis`. A plot for a lab meeting, talk or poster counts as scratch.
- **Yes:** use `reproducible-analysis`, even for an analysis you call exploratory or post hoc. It
  also promotes a scratch result, which means rebuilding it before a paper, reported result or
  declared output relies on it.

If you are unsure, start with `reproducible-analysis`. It passes a quick look on to
`scratch-analysis`.

| When you want to…                                                                                   | Use                                                              |
| --------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Take a quick look or run a sweep that no reported result or declared output relies on               | [`scratch-analysis`](skills/scratch-analysis/SKILL.md)           |
| Run or change an analysis, or use a scratch result, for a paper, reported result or declared output | [`reproducible-analysis`](skills/reproducible-analysis/SKILL.md) |
| Assess any study repository, adopt the standard, or maintain one that follows it                    | [`reproducible-analysis`](skills/reproducible-analysis/SKILL.md) |
| Start a new study repository                                                                        | [`research-setup`](skills/research-setup/SKILL.md)               |
| Make a multi-panel figure for a paper, from contract to final-size checks                           | [`multipanel-figure`](skills/multipanel-figure/SKILL.md)         |
| Draw a pathway, mechanism or study workflow as editable vector art                                  | [`nature-schematic`](skills/nature-schematic/SKILL.md)           |
| Be examined on your own study until you can defend every detail of it                               | [`viva-me`](skills/viva-me/SKILL.md)                             |
| Turn figures and results into a LaTeX manuscript, one paragraph at a time                           | [`cowrite-manuscript`](skills/cowrite-manuscript/SKILL.md)       |
| Address reviewer comments and prepare a response letter and marked copy                             | [`revise-manuscript`](skills/revise-manuscript/SKILL.md)         |
| Get independent reviews or a debated consensus from three models                                    | [`council`](skills/council/SKILL.md)                             |

<details>
<summary><strong>Example prompts</strong> · From study design to peer review</summary>

**Set up a study.** “Bootstrap a reproducible repository for our longitudinal cohort study. We have
annual visits and a baseline questionnaire. What do we need to decide before scaffolding the
analysis?”

**Draw a schematic.** “Use the Methods to draw our recruitment and follow-up workflow. Show where
participants enter the imaging substudy. Keep the labels editable.”

**Learn your own study.** “Viva me on this study before we write it up. Start with the primary
result and Figure 2.” The examiner asks one question at a time, checks each answer against the files
and changes nothing.

**Write the paper.** “Let's write up our cohort study as a Nature Aging Article. Read Figures 1–3
and the underlying results, then propose an outline for the Results section.” The manuscript lives
in `docs/manuscript/`.

**Work through the reviews.** “The reviews are in. Use the submitted commit and the comments in
reviews.txt to plan the response. Start with Reviewer 1's question about loss to follow-up.” The
revision skill helps prepare `response.tex` and a marked copy against the submitted version.

</details>

<details>
<summary><strong>Browse the guidelines</strong> · Reference guides, visual examples and templates</summary>

Each skill bundles its own reference guides and visual examples. Open any file directly:

**`reproducible-analysis`**

- [Bootstrap](skills/reproducible-analysis/references/bootstrap.md) — light set-up, project
  scaffold, Python/`uv`, Snakemake, Make, CI, logging, generated README and the deferred pipeline
- [Governance](skills/reproducible-analysis/references/governance.md) — adoption assessments, lab
  notebook records, authorization, output replacement, finalization and code review
- [Prerequisites](skills/reproducible-analysis/references/prerequisites.md) — companion skills, host
  profile setup, legacy-artifact checks and smoke tests
- [Configuration](skills/reproducible-analysis/references/configuration.md) — concern-split YAML,
  strict schemas, override guards and provenance manifests
- [Data](skills/reproducible-analysis/references/data.md) — dataset registry, validation boundaries
  and machine-readable data dictionaries
- [Analysis](skills/reproducible-analysis/references/analysis.md) — analysis plans, inference
  reporting, leakage prevention and independent scientific critique
- [Promotion](skills/reproducible-analysis/references/promotion.md) — turning a scratch result into
  a declared, regenerated one before a finding relies on it
- [Figures](skills/reproducible-analysis/references/figures.md) — scratch vs. publication scope,
  paths and schematic records

**`scratch-analysis`**

- [Skill](skills/scratch-analysis/SKILL.md) — quick looks and sweeps: where artifacts go, the safety
  limits that still apply, scratch plots, and when to hand over to `reproducible-analysis`

**`multipanel-figure`**

- [Skill](skills/multipanel-figure/SKILL.md) — figure contract, size and encoding tables, figure
  data, assembly, editable exports and QA
- [Figure style](skills/multipanel-figure/references/style.md) — layout, plot forms, type, colour,
  axes, labels, schematic panels and the empty-space check
- [Figure exemplars](skills/multipanel-figure/assets/figure-exemplars/) — 15 bundled multi-panel
  reference figures
- [Layout check](skills/multipanel-figure/scripts/layout_check.py) — measures blank area and panel
  gaps at print size

**`nature-schematic`**

- [Style record](skills/nature-schematic/references/style.md) — composition, palette, typography,
  line weights and connectors
- [Reviewer briefs](skills/nature-schematic/references/reviewer.md) — object sheet, picker, critic
  and judge review prompts
- [Schematic examples](skills/nature-schematic/assets/examples/) — 6 bundled published Nature
  schematics

**`viva-me`**

- [Skill](skills/viva-me/SKILL.md) — a viva on your own repository: topics traced from its claims,
  grading against the files, problems found on the way, and the brief for the write-up

**`cowrite-manuscript` and `revise-manuscript`**

- [Writing rules](skills/cowrite-manuscript/references/writing.md) — section structure, paragraph
  flow, abbreviations, outcomes and callouts
- [`build.sh`](skills/cowrite-manuscript/assets/build.sh) and
  [`marked-copy.sh`](skills/revise-manuscript/assets/marked-copy.sh) — LaTeX build and `latexdiff`
  marked-copy helpers copied into `docs/manuscript/`

**Code simplifier**

- [`research-code-simplifier.md`](agents/research-code-simplifier.md) — canonical host-neutral
  simplifier profile

</details>

<details>
<summary><strong>Host integration and prerequisites</strong> · Companion skills and the code simplifier</summary>

Some tasks call for companion skills, such as statistical review or citation checking. The
[prerequisites guide](skills/reproducible-analysis/references/prerequisites.md) lists them by task
and explains how to check that the host can find and invoke the expected skill.

Claude Code supplies the `paper-pipeline:research-code-simplifier` agent through the plugin. For
Codex, the host agent derives `.codex/agents/research-code-simplifier.toml` in the governed
repository from the plugin's [canonical profile](agents/research-code-simplifier.md). The guide also
covers legacy artifact detection and the explicit authorization needed to change existing customized
files.

</details>

The six published Nature schematics included as style examples for `nature-schematic` remain their
publishers' copyright.

`viva-me` adapts the method of Jane Street's
[`socratic-tutor`](https://github.com/janestreet/agent_skills/blob/master/socratic-tutor/SKILL.md)
skill (MIT licence) to a research repository.
