# research-repo-standard

A Claude Code and Codex plugin for reproducible research repositories, schematics, and manuscripts.

`research-repo-standard` bundles four skills and a host-neutral code simplifier profile. It helps
researchers set up or assess a research repository, draw editable vector schematics in code,
co-write a manuscript one paragraph at a time, and manage peer-review revisions with a marked copy.

## Skills

Both hosts expose these skills under the `research-repo-standard:` prefix.

| Skill                | Purpose                                                                                      |
| -------------------- | -------------------------------------------------------------------------------------------- |
| `research-repo`      | Bootstrap reproducible research repositories, assess adoption, and maintain contracts.       |
| `nature-schematic`   | Draw scientific schematics as editable vector art in code (no image-generation model).       |
| `cowrite-manuscript` | Co-write a LaTeX manuscript one paragraph at a time in `docs/manuscript/`.                   |
| `revise-manuscript`  | Work through reviewer comments one at a time, draft `response.tex`, and build a marked copy. |

The five style examples of `nature-schematic` are published Nature schematics and remain their
publishers' copyright.

## Install

### Claude Code

In a Claude Code session, add the marketplace and install the plugin:

```text
/plugin marketplace add lucascamillomd/research-repo-standard
/plugin install research-repo-standard@research-repo-standard
```

To turn on auto-update, run `/plugin`, open **Marketplaces**, select `research-repo-standard`, and
choose **Enable auto-update**, then run `/reload-plugins` or start a new session. The plugin
provides the `research-repo-standard:research-code-simplifier` agent directly, so governed
repositories need no local copy. To update by hand, run
`/plugin marketplace update research-repo-standard`.

### Codex

From a shell, add the marketplace and install the plugin, then start a new session:

```bash
codex plugin marketplace add lucascamillomd/research-repo-standard
codex plugin add research-repo-standard@research-repo-standard
```

Codex refreshes Git marketplaces on startup;
`codex plugin marketplace upgrade research-repo-standard` updates at once. Codex plugins cannot
supply agents, so the host agent derives `<target-repo>/.codex/agents/research-code-simplifier.toml`
from `agents/research-code-simplifier.md` for each governed repository, and derives it again when
that profile changes.

For either host, `skills/research-repo/references/prerequisites.md` owns host integration,
legacy-artifact detection (leaving existing files unchanged without explicit authorization), and the
host smoke test.

## Use

- **Set up or assess a repository:** "Bootstrap a reproducible research repository for this study"
  or "Assess this repository against `research-repo-standard`."
- **Draw a schematic:** "Draw a two-column schematic of the signaling pathway in Section 2."
- **Write or revise a manuscript:** "Let's write up the paper." Once reviews arrive: "The reviews
  are in; help me with the response letter."

## Develop

`Makefile` provides the source-repository targets (`make help`, `make format`, `make format-check`,
and `make test`). Tests need Make, Bash 3.2+, and Python 3.9+ (standard library); formatting uses
Prettier 3.9.6 via `npx`. Source maintenance rules live in `AGENTS.md`.

```bash
make format
make test
git diff --check
```

Deterministic contract, manifest, and script tests live in `tests/`; blind pressure scenarios and
recorded evaluations live in `tests/skill_pressure_scenarios.md` and `tests/evidence/`.
`python3 tests/behavioral_fixture.py --help` describes the fixtures of the executed scenarios.

```text
.claude-plugin/                     plugin and marketplace manifests
skills/research-repo/               core skill, references, and figure exemplars
skills/nature-schematic/            schematic skill, style/reviewer references, and examples
skills/cowrite-manuscript/          manuscript co-writing skill, writing rules, and build.sh
skills/revise-manuscript/           manuscript revision skill and marked-copy.sh
agents/research-code-simplifier.md  canonical host-neutral simplifier profile
Makefile                            source formatting and test targets
tests/                              contract tests, pressure scenarios, and evidence
```
