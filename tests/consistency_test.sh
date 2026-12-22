#!/usr/bin/env bash
# Structural and semantic-presence checks, not a substitute for blind behavioral evaluation.
# RRS_TEST_ROOT is used only by isolated source-snapshot mutation tests.
set -u
ROOT="${RRS_TEST_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"
FAILS=0
pass() { printf 'ok: %s\n' "$1"; }
fail() { printf 'FAIL: %s\n' "$1"; FAILS=$((FAILS + 1)); }
# The plugin keeps the skill in its own directory; checks name its files as the skill does.
SKILL_DIR=skills/reproducible-analysis
SCHEMATIC=skills/nature-schematic
COWRITE=skills/cowrite-manuscript
REVISE=skills/revise-manuscript
COUNCIL=skills/council
FIGURE=skills/multipanel-figure
SETUP=skills/research-setup
SCRATCH=skills/scratch-analysis
VIVA=skills/viva-me
src() {
  case "$1" in
    SKILL.md | references/*) printf '%s/%s\n' "$SKILL_DIR" "$1" ;;
    *) printf '%s\n' "$1" ;;
  esac
}
flat() { tr '\n' ' ' < "$ROOT/$(src "$1")" | tr -s '[:space:]' ' '; }
require() {
  local id="$1" file="$2" body pattern matched=1
  shift 2
  if [[ ! -f "$ROOT/$(src "$file")" ]]; then fail "$id (missing $file)"; return; fi
  body="$(flat "$file")"
  for pattern in "$@"; do
    if ! grep -Eqi -- "$pattern" <<< "$body"; then
      printf '  missing meaning anchor in %s: %s\n' "$file" "$pattern"
      matched=0
    fi
  done
  if ((matched)); then pass "$id"; else fail "$id"; fi
}
forbid() {
  local id="$1" file="$2" pattern="$3"
  if grep -Eqi -- "$pattern" <<< "$(flat "$file")"; then fail "$id"; else pass "$id"; fi
}
# An owner can route to another procedure without duplicating its detailed grammar.
owned() {
  local id="$1" owner="$2" pattern="$3" file duplicates=0
  for file in AGENTS.md README.md "$SKILL_DIR"/SKILL.md "$SKILL_DIR"/references/*.md agents/*.md \
    "$SCHEMATIC"/SKILL.md "$SCHEMATIC"/references/*.md "$COWRITE"/SKILL.md \
    "$COWRITE"/references/*.md "$REVISE"/SKILL.md "$COUNCIL"/SKILL.md \
    "$FIGURE"/SKILL.md "$FIGURE"/references/*.md \
    "$SETUP"/SKILL.md "$SCRATCH"/SKILL.md "$VIVA"/SKILL.md; do
    [[ -f "$file" ]] || continue
    [[ "$file" == "$(src "$owner")" ]] && continue
    if grep -Eqi -- "$pattern" <<< "$(flat "$file")"; then duplicates=1; fi
  done
  if ((duplicates)); then fail "$id"; else pass "$id"; fi
}
cd "$ROOT" || exit 1

# Structural checks pin identities and valid resources, never prose headings or line counts.
require skill-identity SKILL.md 'name: reproducible-analysis' 'description:'
require profile-identity agents/research-code-simplifier.md 'name: research-code-simplifier' 'description:'
links_ok=1
while IFS= read -r path; do
  if [[ ! -f "$ROOT/$(src "$path")" ]]; then fail "missing-resource: $path"; links_ok=0; fi
done < <(grep -Eho 'references/[a-z-]+\.md|agents/research-code-simplifier\.md' \
  "$SKILL_DIR"/SKILL.md "$SKILL_DIR"/references/*.md | sort -u)
for file in AGENTS.md README.md "$SKILL_DIR"/SKILL.md "$SKILL_DIR"/references/*.md \
  "$SCHEMATIC"/SKILL.md "$SCHEMATIC"/references/*.md "$COWRITE"/SKILL.md \
  "$COWRITE"/references/*.md "$REVISE"/SKILL.md "$COUNCIL"/SKILL.md \
  "$FIGURE"/SKILL.md "$FIGURE"/references/*.md agents/*.md \
  "$SETUP"/SKILL.md "$SCRATCH"/SKILL.md "$VIVA"/SKILL.md; do
  [[ -f "$file" ]] || continue
  dir="$(dirname "$file")"
  while IFS= read -r target; do
    [[ -z "$target" ]] && continue
    case "$target" in http://* | https://* | mailto:* | \#* | *\<* ) continue ;; esac
    clean="${target%%#*}"
    [[ -z "$clean" ]] && continue
    if [[ "$clean" == /* || ! -e "$ROOT/$dir/$clean" ]]; then
      fail "missing-link-target: $file -> $target"
      links_ok=0
    fi
  done < <(awk '/^```/ { fence = !fence; next } !fence { print }' "$file" | \
    grep -Eo '\]\([^()[:space:]]+\)' | sed 's/^\](\(.*\))$/\1/' | sort -u)
done
while IFS= read -r path; do
  if [[ ! -f "$ROOT/$path" ]]; then fail "missing-blob-target: $path"; links_ok=0; fi
done < <(grep -Eho 'paper-pipeline/blob/main/[A-Za-z0-9/._-]+' \
  ./*.md "$SKILL_DIR"/SKILL.md "$SKILL_DIR"/references/*.md | sed 's|paper-pipeline/blob/main/||' | sort -u)
((links_ok)) && pass valid-reference-targets
for retired in vendor.sh adapters tests/vendor_test.sh tests/adapter_test.sh; do
  if [[ -e "$ROOT/$retired" ]]; then fail "retired-integration: $retired"; fi
done
if grep -ERqi 'post-vendor|standard_version|adapters/|profile-installer|agents/code-simplifier\.(md|toml)|source_data|results/reports' \
  AGENTS.md README.md Makefile skills agents; then
  fail retired-production-integration
else pass retired-production-integration; fi
if grep -ERqi 'research-(standard|explore|promote)([^a-z]|$)' AGENTS.md README.md Makefile skills agents \
  .claude-plugin; then
  fail retired-skill-names
else pass retired-skill-names; fi

# Discovery and routing; the references own detailed procedures.
describes() {
  local id="$1" dir="$2" text pattern matched=1
  shift 2
  text="$(awk '
    /^description:/ { capture = 1; sub(/^description:[[:space:]]*/, ""); print; next }
    capture && (/^---$/ || /^[a-zA-Z_]+:/) { exit }
    capture { print }
  ' "$dir"/SKILL.md | tr '\n' ' ' | tr -s '[:space:]' ' ')"
  for pattern in "$@"; do
    if ! grep -Eqi -- "$pattern" <<< "$text"; then
      printf '  missing from the description of %s: %s\n' "$dir" "$pattern"
      matched=0
    fi
  done
  if ((matched)); then pass "$id"; else fail "$id"; fi
}
# One question divides the two analysis skills: does anything reported or declared rely on the work?
# A reported analysis stays strict when it is exploratory, in the descriptions and in both pages.
describes strict-discovery "$SKILL_DIR" 'follows the paper-pipeline standard' \
  '(that|which) (a|any) (paper|manuscript)[^.]{0,40}declared (pipeline )?outputs? rel(y|ies) on' \
  'includ(es|ing)[^.]{0,20}(exploratory|post hoc)[^.]{0,40}reported' \
  '(and|or|for|,) (using|promoting) a scratch result[^.]{0,20}choice[^.]{0,40}(paper|reported|declared)' \
  'maintain[^.]{0,60}(code|dependencies|tests)[^.]{0,30}[ ,]CI[ ,.]' 'clean[^.]{0,30}release' 'assess[^.]{0,60}reproducib' 'adopt' \
  'not for[^.]{0,60}`scratch-analysis`'
describes scratch-discovery "$SCRATCH" 'follows the paper-pipeline standard' \
  'no (paper|manuscript)[^.]{0,40}declared (pipeline )?outputs? rel(y|ies) on' \
  'includ(es|ing)[^.]{0,30}only[^.]{0,30}(talk|poster)' \
  'not for[^.]{0,40}(reported[^.]{0,40}(exploratory|post hoc)|(exploratory|post hoc)[^.]{0,40}reported)' \
  'not for[^.]{0,160}scratch result[^.]{0,20}choice[^.]{0,40}(paper|reported|declared)[^.]{0,80}`reproducible-analysis`'
for file in SKILL.md "$SCRATCH"/SKILL.md; do
  require "reported-is-strict: $file" "$file" \
    '((exploratory|post hoc)[^.]{0,40}reported|reported[^.]{0,20}(exploratory|post hoc)[^.]{0,20}) (is|are) strict'
done
require scope-boundary SKILL.md 'ordinary task.*ungoverned.*does not.*adoption' \
  'user instructions|explicit user' 'precedence|take precedence'
require proactive-questions SKILL.md '(ask|question).*understand' '(assum|overlook|blind spot)' \
  '(ask|question).*proactiv' '(even if|even when|without).*(proceed|block)'
owned proactive-questions-owner SKILL.md '(ask|question).*proactiv.*(proceed|block)'
require contextual-routing SKILL.md 'relevant|applicable' 'section' \
  'references/governance\.md' 'references/prerequisites\.md' 'references/bootstrap\.md' \
  'references/configuration\.md' 'references/data\.md' 'references/analysis\.md' 'references/figures\.md'
forbid no-whole-reference-reading SKILL.md 'read it completely|read every.*reference completely'
require source-maintenance AGENTS.md 'source repository|source-repository' 'SKILL\.md.*maintained product' \
  '\.claude-plugin/' 'omit.*version|version.*(omit|leave out|out of)' \
  'test-first' 'meaning' 'blind.*scenario' 'hidden.*rubric' 'passing baseline' 'GREEN' \
  'make format' 'make test' 'git diff --check' 'non-normative'
require scientific-safety SKILL.md 'raw data.*immutable' 'data/raw/' \
  '(remov|disabl|skip|loosen).*check.*weaken' 'covering tests' \
  'estimand.*authoriz' 'exploratory.*confirmatory' 'complete-case' 'missingness.*before' 'criteria.*code'
require transactional-output SKILL.md 'temporar.*validat.*replac' 'failed run.*preserv.*existing' \
  '(no|never).*partial output'
require configuration-floor SKILL.md 'result-affecting setting.*one.*owner' \
  'fail.*before.*comput' '(never|not).*hidden.*default' 'nondeterminis' 'deterministic'
require four-impact-paths SKILL.md 'full gate' 'standard gate' 'light path' 'no gate' \
  'scientific.*(meaning|impact)' 'estimand' 'study design' 'inclusion' 'missing-data policy' \
  'data contract' 'pipeline structure' 'claim scope' '(uncertain|unsure).*full gate'
require full-gate SKILL.md 'superpowers:brainstorming' 'specification.*commit|commit.*specification' \
  'superpowers:writing-plans' '(not implement until.*plan|plan.*before.*implement)'
require authorized-proportionate-work SKILL.md '(existing authorization|already authorized)' \
  'standard gate.*authoriz' 'docs/LAB_NOTEBOOK\.md' 'test' \
  '(no|without).*specification.*plan' 'light path.*simplifier' \
  '(delet|disabl|skip|loosen|relax).*never.*light path' 'unchanged.*approv'
require adoption-assessment references/governance.md 'adoption' 'read-only' 'complian' 'gap' \
  '(each|every|item).*evidence' 'migration' 'references/configuration\.md' 'legacy'
require current-state-text SKILL.md 'LAB_NOTEBOOK\.md.{0,30}only.{0,40}histor' \
  'every other file.{0,120}as it is now' 'earlier versions' 'legacy' \
  'no notebook entry.{0,40}no history note' '(exploratory|post hoc).{0,60}current.{0,40}stay' \
  'unrelated files.{0,20}follow-up'
owned project-history-owner SKILL.md 'only file that records.{0,20}histor'
require inspected-completion SKILL.md 'format.*lint.*test' 'inspect.*artifact' 'exit code' \
  'git status' 'raw' 'unrelated work' 'boundar' 'waived|waiver' 'whole task'

# Governance: authorization carries forward; scientific forks and destruction remain explicit.
require governance-authorization references/governance.md 'routine.*implementation' \
  '(already authorized|existing authorization|preserve that authorization)' 'scientific meaning' 'declared contract' 'scope' \
  'external' 'destruct' '(consult|ask)' 'independent work'
require scientific-record references/governance.md 'docs/LAB_NOTEBOOK\.md' \
  'decision.*rationale.*authorization.*affected.*superseded' \
  'committed, pushed, or shared' 'docs/ANALYSIS_PLAN\.md' 'post hoc'
require destruction-boundary references/governance.md 'explicit authorization' \
  '(destruction|destructive|deletion)' 'target' 'recoverab' \
  'authorized regeneration.*covers.*replacement.*declared outputs' '(another|additional|second).*confirmation'
require coherent-review references/governance.md 'research-code-simplifier' \
  'coherent (unit|batch|change)' 'profile.*(owns|limits|supported)' 're-?run.*covering (tests|checks)' \
  'self-(pass|review).*(never|not|cannot).*substitut' \
  'adds or rewrites about 50 lines of logic or more' 'promotes scratch code' \
  'need none.{0,60}small fixes' 'tests alone' 'related plan tasks count as one change'
forbid no-per-task-ceremony references/governance.md 'after (each|every) (completed )?plan task.*before.*next'
require scoped-waiver references/governance.md 'scientific critique' 'simplifier' \
  'only the user waives or defers' '(deadline|silence).{0,80}not a waiver' \
  'never suggest one to save time' 'fails in this session.{0,120}dependent work waits' \
  'explicit' 'scope' 'completion report' \
  'docs/LAB_NOTEBOOK\.md' 'smoke test' '(never|not).*validation'
require bounded-cleanup references/governance.md '(pre-existing|unrelated) (bug|defect)' 'follow-up' \
  'temporary checks' 'commit' 'tests.*(only|where|risk|behavior|contract)'
owned notebook-field-owner references/governance.md 'decision, rationale,.*authorization.*superseded'

# Host contracts: first-use provenance, conditional capabilities, and actual endpoint evidence.
require conditional-resolution references/prerequisites.md '(before|when).*depends on|dependent work' \
  'superpowers:brainstorming' 'superpowers:writing-plans' 'scientific-critical-thinking' 'nature-figure' \
  'host.*native' 'exact.*name' 'provenance' 'invocation' 'first use|first-use' \
  'file.*(not|never).*resol' 'not silently install.*imitate.*substitute' \
  'missing.*blocks only.*depends'
forbid no-unconditional-preflight references/prerequisites.md 'resolve.*before a bootstrap interview|superpowers.*whole package'
require authorized-recovery references/prerequisites.md 'authoriz.*(installation|recovery)' \
  'global agent configuration.*authoriz' 'resolver tried' \
  'https://github.com/obra/superpowers' 'scientific-agent-skills' 'nature-skills' \
  'restart.*session' '(not repeat|resume).*design|resume from.*blocked'
require delegated-resolution references/prerequisites.md 'delegat.*resolv' \
  'parent.*(not|never).*infer|never infer.*parent' 'governance\.md'
require canonical-installation references/prerequisites.md 'agent writes.*profile' \
  'provenance-verified.*(source|plugin)' 'agents/research-code-simplifier\.md' \
  'plugin.{0,80}paper-pipeline:research-code-simplifier.{0,120}no (repository )?copy' \
  '\.codex/agents/research-code-simplifier\.toml' \
  'same name, description, and body' 'only the selected host' 'none when no host' \
  'never.*(create|modify).*target.*AGENTS\.md.*CLAUDE\.md.*CODEX\.md' \
  'never overwrite.*customized.*explicit authorization'
require legacy-detection references/prerequisites.md 'detect.*earlier integration' \
  'resolves to.*customized' 'leave.*unchanged' 'legacy policy' 'alias' 'generic simplifier' \
  'Claude Code.{0,120}repository copy.{0,80}generic simplifier'
require plugin-resolution references/prerequisites.md 'plugin' 'marketplace' \
  'paper-pipeline:reproducible-analysis' 'lucascamillomd/paper-pipeline'
require real-host-proof references/prerequisites.md 'real smoke test' \
  '`reproducible-analysis` from the expected provenance' 'research-code-simplifier.*profile path' \
  'launch.*profile.*delegated.*resolved and invoked' \
  'unavailable.*manual.*boundar.*not.*simulat' 'unavailable.*recovery'
require readonly-target-policy AGENTS.md '(never|not).*copies.*AGENTS\.md.*README\.md.*SKILL\.md' \
  '(never|not).*creates or modifies.*target.*AGENTS\.md.*CLAUDE\.md.*CODEX\.md' \
  'host agent, never a shell script'
require readme-integration README.md 'paper-pipeline' 'references/prerequisites\.md' \
  '/plugin marketplace add lucascamillomd/paper-pipeline' \
  '/plugin install paper-pipeline@paper-pipeline' 'Enable auto-update' \
  'codex plugin marketplace add lucascamillomd/paper-pipeline' \
  'paper-pipeline:research-code-simplifier' '\.codex/agents/research-code-simplifier\.toml' \
  'legacy' 'explicit authorization'
forbid host-neutral-profile agents/research-code-simplifier.md \
  'model:|\.claude/agents|Claude Code|Anthropic|Codex|OpenAI'
require simplifier-supported-use agents/research-code-simplifier.md \
  'explicitly delegates' '`reproducible-analysis` skill' 'supported' 'callers.*wrappers' 'private' 'unsupported' \
  'public' 'scientific' 'behavior difference' '(unknown|uncertain).*leave|leave.*(unknown|uncertain)' \
  'tests.*behavioral contract before editing' 'without weakening' 'rerun covering tests' 'no justified edit succeeds'
forbid simplifier-single-pass agents/research-code-simplifier.md '/simplify|built-in simplification'
require simplifier-current-comments agents/research-code-simplifier.md \
  'comments that.{0,60}earlier versions'
require attributed-examples agents/research-code-simplifier.md 'requests \(Apache-2.0\)' 'PSF license'
forbid profile-defers-domain-grammar agents/research-code-simplifier.md \
  'config/analysis\.yaml|random_seed:|datasets\.yaml|mf1_|edf1_|sf1_'

# Bootstrap retains the concrete workflow contract while using supplied design decisions.
require contextual-bootstrap references/bootstrap.md 'supplied|already.*provided|existing.*answers' \
  'research question' 'claim' 'exploratory' 'host' 'license' 'dataset' 'randomness' \
  'external runtime' 'journal' 'CI' 'boundar' 'critique' 'no.figure' \
  'specification' 'implementation plan' 'references/prerequisites\.md' \
  'not silently choose.*scientific claim.*license.*host integration' \
  'only version control.*path.*specification' 'no host selected.*write no profile'
require bootstrap-scaffold references/bootstrap.md 'only.*approved' 'workflow/Snakefile' 'rule all' \
  'configfile' 'input:' 'output:' 'log:' 'params:' 'body.*single call' 'no scientific logic' \
  'src/<package_name>/' 'schemas/' 'no R.*unless|no.*runtime support unless'
require python-default-and-lock references/bootstrap.md 'latest stable Python minor' 'default' \
  'approved.*(compatibility|version|constraint)|compatibility.*approved' '.python-version' 'project.requires-python' \
  'uv init --package --build-backend hatch' 'never hand-edit' 'uv lock' 'uv sync --locked' \
  'compatibility bounds' 'exact.*version.*(demonstrated|constraint)' 'isolated environment.*approved'
require bootstrap-configuration-routing references/bootstrap.md 'references/configuration\.md' \
  '\.env.example.*only when.*environment variables' 'safe variable names.*placeholders'
require tools-and-hooks references/bootstrap.md 'line-length = 100' 'target-version' 'python-version' \
  'stable rules only' 'safe automatic fixes' 'per-file type exceptions' 'pre-commit install' \
  'private keys' 'large-file guard' 'local hooks' 'locked Ruff version' 'not run pytest in pre-commit'
require ci-contract references/bootstrap.md 'ci.yml' 'every push and pull request' \
  'uv lock --check.*uv sync --locked.*pre-commit run.*ty check.*make test' \
  '--frozen.*not enough' 'permitted fixture|permitted.*checkpoint' 'CI never reads.*data/raw/'
require ignore-contract references/bootstrap.md '\.gitignore.*\.env.*tmp/.*logs/.*\.venv/.*\.snakemake/.*data/' \
  'explicit negation' 'config/datasets\.yaml' 'large-file guard' '(LFS|DVC).*approved design' \
  'results/.*not ignored'
require logging-contract references/bootstrap.md 'configures no sink at import time' \
  'one console sink and one file sink' 'params.log_level' 'never source logging verbosity from the environment' \
  'logs resolved parameters.*inputs.*outputs.*failed' \
  'log_appender\(appender_tee\(log_path\)\)' 'log_threshold\(log_level\)'
require make-and-raw-safety references/bootstrap.md 'Make.*public workflow interface' 'Snakemake.*pipeline engine' \
  'DEFAULT_GOAL := help' 'setup:' 'test:' 'pipeline:' 'verify-results:' \
  'phony one-line wrappers' 'snakemake --cores all' 'do not use.*snakemake --delete-all-output' \
  'cleanup.*cannot reach.*data/raw/'
require external-runtime-boundary references/bootstrap.md 'R container.*only when.*approved design' \
  'renv.lock' 'CRAN' 'Bioconductor' 'checked-in wrapper' 'mount only required' 'testthat' \
  'not create an R package by default'
require generated-readme references/bootstrap.md 'project README records' 'research question' 'analysis status' \
  'prerequisites.*pinned Python' 'required skills.*separated.*packages' 'source and provenance' \
  'recovery' 'make pipeline' 'expected tables.*figures.*provenance' 'licensing.*manual.*boundar'

# Configuration's non-obvious Snakemake and provenance invariants remain exact operational contracts.
require setting-ownership references/configuration.md 'first matching bucket' 'mutually exclusive' \
  'credentials.*secrets.*absolute roots.*GPU selection.*environment' \
  'derived.*computed, never configured' 'paths.py' 'never.*duplicate|not duplicate' \
  'registry.*config/datasets.yaml' 'researcher-editable.*config/analysis/' 'named Python constant'
require declared-seed-default references/configuration.md 'random_seed' '42' 'default' \
  'approved.*seed|seed.*approved' 'propagat.*every stochastic' 'not add.*seed.*deterministic'
require config-loading references/configuration.md 'one .configfile:. per concern file' \
  'snakemake.utils.validate' 'additionalProperties: false' 'unknown fields.*missing required.*invalid' \
  'before any job runs' 'functions never receive or read.*config'
require explicit-rule-params references/configuration.md 'result-affecting value.*params:.*explicit typed function arguments' \
  'rules never read.*config.*inside rule bodies' 'never narrow.*--rerun-triggers.*params.*code'
require override-rejection references/configuration.md '--config.*--configfile.*banned' \
  'parse time.*before the DAG' 're-reads.*YAML.*fails.*effective.*diverges' \
  'environment variables never override scientific settings' 'never reads.*os.environ.*result-affecting'
require config-containment references/configuration.md 'containment checks.*raw-data protections' \
  'no configuration may redirect.*outside' 'never credentials' 'never.*secret values|without recording secret values'
require manifest-provenance references/configuration.md 'manifest rule.*every configuration file as (an )?input' \
  'SHA-256.*validated effective values' 'redacted presence, never by value' \
  'every result-producing rule.*manifest as an.*ancient\(\).*input' \
  'manifest exists before any result job' 'mtime.*invalidating unchanged' 'separate versioned.*computed'
require config-granularity references/configuration.md 'one file per.*concern' \
  'one top-level key matching its file name' 'by concern, never by file length' 'never.*file per setting' \
  'concern that defines it.*params:' 'never copy or interpolate' \
  'own JSON Schema' 'not declared or has no schema.*schema has no file' 'top-level key other than its own'
require config-migration references/configuration.md 'not bulk-migrate' 'adoption-mode' \
  'tests before relocating' 'must not change any effective value' 'gate.*SKILL.md' 'docs/LAB_NOTEBOOK.md'
require config-integration-tests references/configuration.md 'integration tests.*execute Snakemake' \
  'parallel scheduling' 'unchanged settings not invalidating unrelated work' 'hidden result-affecting Python defaults' \
  'precedence collisions' 'provenance failure'
owned configuration-bucket-owner references/configuration.md 'first matching bucket|bucket-5 constants'
owned skill-source-owner references/prerequisites.md 'github.com/(obra/superpowers|k-dense-ai/scientific-agent-skills|Yuan1z0825/nature-skills)'

# Data and scientific inference retain their complete validation and reporting boundaries.
require data-registry references/data.md 'config/datasets.yaml.*mandatory' 'received-form description' \
  'acquisition method' 'source version' 'row grain' 'data-use restrictions' 'machine-readable data dictionary' \
  'optional SHA-256' 'published digest' 'local raw data never needs a checksum' \
  'per-dataset.*README.md.*optional'
require correction-free-validation references/data.md 'validate every dataset before analysis' \
  'required and unexpected columns' 'dtypes.*category.*units' 'ranges.*cross-field' \
  'identifier uniqueness' 'nullability.*sentinel' 'join cardinality.*unmatched-key' 'ordering invariants' \
  'absent checksum is not a validation failure' 'dataset identifier.*violated rule' \
  'validation makes no implicit correction' 'downstream stages.*new outputs'
require shared-data-dictionary references/data.md 'every analysis-ready dataset.*machine-readable' \
  'scientific meaning.*type.*unit.*missing-value.*provenance.*derivation' 'validation read the same.*definitions'
require analysis-plan references/analysis.md \
  'before implementing a confirmatory analysis,? or an? (exploratory (one|analysis) at the full gate|full-gate exploratory (one|analysis))' \
  'docs/ANALYSIS_PLAN.md' 'estimand and unit' 'inclusion and exclusion' 'missing-data policy' \
  'multiplicity' 'sensitivity and subgroup' 'post hoc.*before presenting'
require inference-reporting references/analysis.md 'effect estimate and unit.*uncertainty.*sample size' \
  'exact test or model.*assumptions.*diagnostics.*multiplicity' 'p-value alone is insufficient' \
  'missingness and attrition' 'technical or biological'
require training-leakage references/analysis.md \
  'preprocessing.*normalization.*imputation.*feature selection.*tuning.*only the data permitted by the training design' \
  'metrics with uncertainty.*external-validation boundary'
# Critique runs on a draft specification and at promotion, and nowhere else.
require independent-science references/analysis.md 'independent critique at two points' \
  'other work needs none.{0,80}standard-gate' 'draft specification.{0,120}before the user reviews' \
  'cannot change the values analyzed.{0,120}what data a model sees' \
  'promoted design, before it is implemented' 'scientific decision outside the reviewed scope' \
  'coherent batch' 'independent agent, separate from the implementing agent' \
  'scientific-critical-thinking' 'without implementing the task' 'dependent decisions wait' \
  'material finding.*recorded rationale' 'governance.md' 'guidance, not evidence'
owned critique-trigger-owner references/analysis.md 'critique at two points'
require critique-gates SKILL.md 'commit the specification, obtain the critique that .references/analysis\.md. requires' \
  'no separate specification or plan is required, and it needs no critique' 'correction for one participant' \
  'after results are known' 'cutoff that decides who or what is analyzed is an inclusion rule' \
  'chosen because of the results it gave needs promotion' \
  'supports no stated finding is standard gate, including any summary it computes' \
  'numerical correction that restores the approved computation'
require critique-record references/governance.md \
  'whether results had been inspected and why the choice changes no full-gate item'

# Stage: scratch work is light, strict work keeps its gates, and promotion is explicit.
NOT_RELIED_ON='scratch[* a-z]{0,10} is [^.]{0,40}that no [^.]{0,40}declared output[^.]{0,50}rel(y|ies) on'
# A talk or poster shows scratch work without making it strict; a paper relies on it.
SHOWN='(talk|poster)[^.]{0,60}(not make it strict|(is|are|stays?)( still)? scratch)'
require stage SKILL.md 'intended use determines the stage' "$NOT_RELIED_ON" "$SHOWN" \
  'resolve and invoke `scratch-analysis`' 'items 1, 2, 4, 5 and 6 bind scratch work' \
  'takes the applicable strict gate' \
  'calling work scratch or exploratory never moves it out of a gate' 'work as strict' \
  'choice made after inspecting results' 'settings selected from a sweep' 'reviewer replies' \
  'only the user authorizes promotion' 'references/promotion\.md' \
  'complete promotion of scratch results before relying on them as findings' \
  '(keep|retain)[^.]{0,40}post hoc status[^.]{0,20}(reported[^.]{0,15}promoted|promoted[^.]{0,15}reported)'
owned stage-owner SKILL.md 'intended use determines the stage'
require promotion references/promotion.md 'promote nothing from memory' \
  'never copy a file out of .results/exploratory/' 'clean checkout in the locked environment' \
  'compare the regenerated values' 'post hoc' 'never makes an analysis prespecified' \
  'independent critique' 'simplifier review that .references/governance\.md. requires' \
  'preserve the scratch artifacts' 'turns scratch work into strict work' \
  'resume[^.]{0,40}(figure|manuscript|reply)'
require promotion-ungoverned references/promotion.md 'does not follow the standard' \
  'no strict work to promote into' 'stop[^.]{0,40}offer an adoption assessment'
owned promotion-owner references/promotion.md 'never copy a file out of'
require stage-code-location SKILL.md 'never import or read anything under an exploratory path' 'holds scratch work only'
# The scratch skill owns how scratch work is done and restates the floor items that bind it.
require scratch-skill "$SCRATCH"/SKILL.md 'name: scratch-analysis' 'description:' "$NOT_RELIED_ON" "$SHOWN" \
  '(write|save|keep)[^.]{0,30}results/exploratory/<name>/' \
  'no specification, plan, independent critique, simplifier review' \
  'no design or planning skill' 'save the command or runnable script' \
  'explicit arguments recorded with the run' 'entry may cover a coherent sweep' \
  'src/<package_name>/exploratory/' 'calling work scratch or exploratory does not make it so' \
  'all scratch work needs' 'loaded only at the hand-over' 'label them exploratory' \
  'unavailable,? treat[^.]{0,20}strict'
owned scratch-owner "$SCRATCH"/SKILL.md 'save the command or runnable script'
# Naming a scripts/ folder makes agents create one; only finalization still looks for old files there.
for file in "$SKILL_DIR"/SKILL.md "$SKILL_DIR"/references/{analysis,configuration,data,figures,promotion}.md \
  "$SCRATCH"/SKILL.md "$SETUP"/SKILL.md; do
  forbid "no-scripts-folder: $file" "$file" '(^|[^a-z/_])scripts/'
done
require scripts-placement references/bootstrap.md \
  'standalone Python tools.{0,80}live there too' 'do not create a top-level .scripts/. folder'
require scripts-finalization references/governance.md 'scripts/exploratory/. where'
require scratch-limits "$SCRATCH"/SKILL.md 'restate.{0,60}safety floor.{0,30}governs if they differ' \
  'take precedence' 'never modify anything under .data/raw/' \
  'never skip, disable or loosen a check' 'label every artifact and observation exploratory' \
  'never state one as a finding' 'missingness before excluding or imputing' \
  'seed whenever randomness is used'
require scratch-plots "$SCRATCH"/SKILL.md 'requested artifact' 'only the requested formats' \
  'data behind every quantitative mark.{0,80}tidy CSV or TSV' 'starts with .fig_.' \
  'visually inspect the actual rendering' 'QA boundary' 'invent a conclusion'
require scratch-handover "$SCRATCH"/SKILL.md \
  'invoke `paper-pipeline:reproducible-analysis` before[^.]*analysis that will be reported' \
  'strict work consumes' \
  'choice made after inspecting results' 'scratch part still follows this page'
require scratch-ungoverned "$SCRATCH"/SKILL.md 'does not follow the standard' 'own conventions' \
  'create no standard folders' 'no adoption' 'only if the user asked'
require scratch-capability references/prerequisites.md 'paper-pipeline:scratch-analysis'
# Light set-up: an exploratory project that declares no output scaffolds without the full gate.
require light-setup references/bootstrap.md 'scratch work and declares no output.{0,40}not a full gate' \
  'data-use limits' 'remote or to public CI' 'request and these answers authorize the scaffold' \
  'README and the first .docs/LAB_NOTEBOOK\.md. entry' 'no specification, implementation plan' \
  'profile and smoke test wait' \
  'full gate comes before the first strict work that declares an output' \
  'declares an output.{0,60}takes the full gate'
owned light-setup-owner references/bootstrap.md 'request and these answers authorize the scaffold'
require stage-import-test references/bootstrap.md 'src/<package_name>/.{0,40}exploratory/' \
  'test.{0,160}fails when.{0,200}<package_name>\.exploratory'
require finalization references/governance.md 'only the user starts it' \
  'whether a promotion or a recorded post hoc choice cites it' 'remove only the items the user names' \
  'no in-tree archive' 'commit that last holds' 'clean checkout'
owned finalization-owner references/governance.md 'no in-tree archive'
require promotion-code references/promotion.md 'outside .exploratory/.' 'disposition at finalization'
require deferred-pipeline references/bootstrap.md 'scratch work and declares no output.{0,20}defer the pipeline' \
  'config/analysis/' 'manifest rule' 'lint, pre-commit and CI are created at set-up' \
  'add the deferred parts before the first strict work that declares an output.{0,40}first promotion' \
  'lock again and run CI' \
  'pipeline is not built yet'
owned deferred-pipeline-owner references/bootstrap.md 'first strict work that declares an output'
require promotion-deferred references/promotion.md 'where set-up deferred the pipeline'
# The entry skill names a moment, invokes reproducible-analysis first and owns no rule.
require entry-setup "$SETUP"/SKILL.md 'name: research-setup' 'description:' \
  'entry point' 'owns every rule' \
  'resolve and invoke `paper-pipeline:reproducible-analysis`' \
  'does not resolve.{0,40}stop'
forbid entry-setup-no-rules "$SETUP"/SKILL.md \
  '\.\./|data/raw|results/exploratory|lab_notebook|full gate|standard gate|light path|clean checkout|specification|simplifier'
require entry-setup-owner "$SETUP"/SKILL.md 'references/bootstrap\.md' 'design and interview' \
  'does not apply to an existing repository'
forbid entry-routing-one-way SKILL.md 'research-setup'
require entry-readme README.md 'skills/reproducible-analysis/SKILL\.md' 'skills/scratch-analysis/SKILL\.md' \
  'skills/research-setup/SKILL\.md' 'no:[*]* use `scratch-analysis`' 'promotes? a scratch result' \
  '(talk|poster)[^.]{0,40}(counts? as|is|are) scratch' \
  'yes:[*]* use `reproducible-analysis`,? even for[^.]{0,40}(exploratory|post hoc)' \
  'will (a|any) (paper|manuscript)[^.?]{0,40}declared (pipeline )?outputs? rely on [^.?]+[?]'
require entry-source-ownership AGENTS.md 'scratch-analysis.{0,40}owns scratch work' \
  'research-setup.{0,120}owns no rule'
require stage-pointers references/governance.md 'scratch work.{0,60}needs no simplifier review' \
  'retained scientific experiments follow'
require stage-critique references/analysis.md 'needs none.{0,80}scratch work under SKILL\.md'
require stage-manifest references/configuration.md 'scratch work writes no manifest'
require stage-figure-path references/figures.md 'invoke `scratch-analysis`'
require stage-scaffold references/bootstrap.md 'exploratory/'
require standard-name SKILL.md 'holds the paper-pipeline standard'
for file in "$SCRATCH" "$COWRITE" "$REVISE" "$FIGURE" "$SCHEMATIC" "$VIVA"; do
  require "standard-name: $file" "$file"/SKILL.md 'follows the paper-pipeline standard' '`(paper-pipeline:)?reproducible-analysis`'
done
# Stage alone says when a request already authorizes promotion, so the manuscript skill points there.
require stage-manuscript "$COWRITE"/SKILL.md 'results/exploratory/[^.]{0,20} (is|must be) promoted[^.]{0,40}before the manuscript' \
  'stage section[^.]{0,60}authoriz'
require stage-revision "$REVISE"/SKILL.md 'results/exploratory/[^.]{0,20} (is|must be) promoted[^.]{0,40}before a reply'
require stage-publication-figure "$FIGURE"/SKILL.md \
  'results/exploratory/[^.]{0,40} (is|must be) promoted[^.]{0,60}before'

# Scratch work keeps traceability and observed QA; publication keeps editable delivery.
require scoped-figures references/figures.md 'scratch delivery' 'publication delivery' \
  'invoke `multipanel-figure`' 'PNG' \
  'Python.*default|default.*Python' 'approved.*backend|backend.*approved'
require slow-commands SKILL.md 'run every (test|check).{0,60}(normally|usually)' \
  '(parts|pieces) (that are )?independent|independent parts' 'at the same time|in parallel' \
  'never.{0,60}(changing|change|reducing|reduce).{0,30}declared setting' \
  '(never|do not|not).{0,160}write the same (file|output)'
owned slow-commands-owner "$SKILL_DIR"/SKILL.md 'about a minute.{0,60}reliable'
require figure-polish "$FIGURE"/SKILL.md 'look better' 'polish.{0,60}(adds|add) no (mark|text)'
require schematic-polish "$SCHEMATIC"/SKILL.md 'look better' \
  'polish.{0,60}(adds|add) no (entity|label|mark)' 'options stay rough'
require publication-figure-contract "$FIGURE"/SKILL.md 'docs/FIGURE_CONTRACT.md' 'core conclusion' \
  'evidence hierarchy' 'panel map' 'image-integrity' 'reviewer risk' 'required export formats' \
  'editable SVG and PDF.*600 dpi TIFF.*PNG' 'journal.*never removes.*editable' \
  'visually inspect.*rendered SVG.*rendered PDF' 'file existence.*not evidence|existence.*not evidence'
require figure-data "$FIGURE"/SKILL.md 'figure_data/<figure_id>/' 'tidy CSV or TSV' \
  'individual observations, not the summary alone' 'estimate.*uncertainty.*`n`' \
  'restriction.*finest permitted aggregate' 'every quantitative mark'
require figure-naming-and-assembly "$FIGURE"/SKILL.md 'main_figure_<n>' 'extended_data_figure_<n>' \
  'supplementary_figure_<n>' 'mf1_\{short_descriptive_name\}' 'edf1_\{short_descriptive_name\}' \
  'sf1_\{short_descriptive_name\}' '<figure_id>/<format>/' 'same atomic stem' 'after all atomic panel' \
  'never redraws' 'figure identifier as stem' 'panel letters are applied only at assembly'
# The repository reference keeps the paths, the name of a figure without a slot and the code location.
require figure-repository-paths references/figures.md 'fig_<short_descriptive_name>' 'slot.*rename' \
  'results/figures/<figure_id>/<format>/' 'results/figure_data/<figure_id>/' 'docs/FIGURE_CONTRACT.md' \
  'thin orchestration' 'src/<package_name>/figures/<figure_id>/'
owned figure-exploratory-name-owner references/figures.md 'fig_<short_descriptive_name>'
require figure-encoding-and-qa "$FIGURE"/SKILL.md 'same.*color.*marker.*ordering' \
  'overlap or clip' 'defensible scales' 'replicate definitions' 'scale bars' 'gamma.*stitching.*reuse'
owned figure-grammar-owner "$FIGURE"/SKILL.md 'mf[0-9]+_|edf[0-9]+_|sf[0-9]+_|\{short_descriptive_name\}|hazard_ratio_distribution'
require figure-exemplars "$FIGURE"/SKILL.md 'after invoking `nature-figure`, view all' \
  'assets/figure-exemplars/' 'infer their visual style' 'as additional guidance' \
  'cannot view images, mention.*continue without the exemplars'
owned figure-exemplar-owner "$FIGURE"/SKILL.md 'infer their visual style'
require figure-unit-link "$FIGURE"/SKILL.md 'same individual units.{0,80}(order|identifier)' \
  'example.{0,45}(select|chos).{0,45}plotted data' \
  'identify (it|that example).{0,60}(unit|panel)'
owned figure-unit-link-owner "$FIGURE"/SKILL.md 'example.{0,45}(select|chos).{0,45}plotted data'
require figure-composition "$FIGURE"/SKILL.md \
  'main figure.{0,40}(more than one|several|multiple) panels? (includes|has|holds|needs|must (include|have)) at least one schematic' \
  'siz(e|ed|ing).{0,30}panels?.{0,20}(to|by) (its|their) content|panels?.{0,30}siz(e|ed).{0,20}(to|by) (its|their) content' \
  '(let|allow) a panel (to )?span.{0,20}rows or columns|panel may span.{0,20}rows or columns' \
  'sentences?.{0,80}(explain|describ).{0,40}encodings?' \
  'sentences?.{0,120}(what is labell?ed|which.{0,30}labell?ed|label selection)' \
  '(no|never) sentence.{0,160}legend|sentences?.{0,160}legend only'
forbid figure-composition-span-allowed "$FIGURE"/SKILL.md \
  '(never|not|do not) (let|allow) a panel (to )?span'
owned figure-composition-owner "$FIGURE"/SKILL.md 'at least one schematic panel'
require figure-representations "$FIGURE"/SKILL.md \
  '((vary|diversify).{0,25}(data )?representations?|(different|varied|diverse).{0,25}(data )?(representations?|plot types?)).{0,35}(figures?.{0,15}panels?|panels?.{0,15}figures?)' \
  '(rather than|instead of|not (just|only)|do not (default to|use only|stick to)|never (default to|use only|stick to)|avoid).{0,35}(bar.{0,20}scatter|scatter.{0,20}bar)' \
  '(^|[^[:alnum:]])(suit(ed)? to|fit(ting)?|match(ing)?).{0,15}(the )?data' \
  'butterfl(y|ies)' 'volcano(es|s)?' 'genotype' \
  '((mix(ed|ing)?|combin(ed|ing)?|integrat(ed|ing)?|pair(ed|ing)?)[[:space:]]+diagrams?[[:space:]]+(with|and)[[:space:]]+plots?|diagrams?[[:space:]]+(mix(ed|ing)?|combin(ed|ing)?|integrat(ed|ing)?|pair(ed|ing)?|alongside)[[:space:]]+(with[[:space:]]+)?plots?|plots?[[:space:]]+(mix(ed|ing)?|combin(ed|ing)?|integrat(ed|ing)?|pair(ed|ing)?|alongside)[[:space:]]+(with[[:space:]]+)?diagrams?)'
if flat "$FIGURE"/SKILL.md | tr '[:upper:]' '[:lower:]' | \
  sed -E "s/(do not|never|not|don't)[[:space:]]+(stick to|limit to|use only)//g" | \
  grep -Eq -- '(stick to|limit to|use only).{0,25}(bar.{0,20}scatter|scatter.{0,20}bar)'; then
  fail figure-representations-not-uniform
else pass figure-representations-not-uniform; fi
forbid figure-representations-not-weakened "$FIGURE"/SKILL.md \
  '(never|not|do not|don'\''t|avoid|optional(ly)?)[^.]{0,15}(vary|varying|diversify)|(never|not|do not|don'\''t|avoid)[[:space:]]+(mix|combin|integrat|pair)[[:alpha:]]*[[:space:]]+diagrams?|diagrams?[[:space:]]+(never|not)[[:space:]]+(mix|combin|integrat|pair)|(bar.{0,20}scatter|scatter.{0,20}bar).{0,25}(preferred|default|recommended|enough|sufficient)|(unsuited|not suited|even when decorative)'
owned figure-representations-owner "$FIGURE"/SKILL.md \
  '((vary|diversify).{0,25}(data )?representations?|(different|varied|diverse).{0,25}(data )?(representations?|plot types?)).{0,35}(figures?.{0,15}panels?|panels?.{0,15}figures?)|(rather than|instead of|not (just|only)|avoid).{0,35}(bar.{0,20}scatter|scatter.{0,20}bar)'

# The figure skill: identity, what it owns, the style reference and the layout check.
require figure-skill "$FIGURE"/SKILL.md 'name: multipanel-figure' 'description:' \
  'not for a quick scratch plot.{0,10}`scratch-analysis`' 'references/figures\.md.{0,10} owns paths' \
  'read \[references/style\.md\]\(references/style\.md\) in full' \
  'size table' 'encoding table' 'final-size mock-up' 'scripts/layout_check\.py' \
  'before polishing any panel' 'unproofed' \
  'invoke `nature-schematic`' 'type and schematic panels sections' 'override its style record'
owned figure-layout-proof-owner "$FIGURE"/SKILL.md 'reported as unproofed'
require figure-style "$FIGURE"/references/style.md '183 mm' 'wins on visual style' 'size table' \
  'mm per labelled row' 'final-size mock-up' 'never a placeholder box' '6 pt body' 'bold 8 pt' \
  '#175797' '#B44F23' 'encoding table' 'never .jet., .rainbow.' 'icon beside its text label' \
  'no measured, fitted, selected or tested value' 'morphological opening' '20% of the figure' \
  '5% for blank area a 15 mm square fits'
owned figure-style-palette-owner "$FIGURE"/references/style.md '#175797'
owned figure-style-blank-owner "$FIGURE"/references/style.md 'morphological opening'
require figure-capability references/prerequisites.md 'paper-pipeline:multipanel-figure'

# Schematic panels: a relation table as figure data, code-drawn shapes, and gated generated imagery.
require schematic-contract references/figures.md 'schematic panel.*plots no data' \
  'invoke `nature-schematic`' 'relation table' \
  'endpoints.*relation type.*certainty.*source locator' 'draws nothing the table lacks' \
  'drawn in code.*source, licen[cs]e, and credit line' \
  'generative model.*only after the user authorizes' 'eligibility separately from'
owned generated-image-owner references/figures.md 'generative model.*only after the user authorizes'
require schematic-capability references/prerequisites.md 'paper-pipeline:nature-schematic'
require figure-companion references/prerequisites.md '`nature-shared`' 'nature-figure nature-shared' \
  'nature-figure.{0,80} loads?|loads?.{0,60}nature-shared' 'never invoke'
require cowrite-skill "$COWRITE"/SKILL.md 'name: cowrite-manuscript' 'description:' \
  'which journal and which article type' 'unverified' 'docs/manuscript/' 'main\.tex' 'methods\.tex' \
  'declarations\.tex' 'supplementary\.tex' 'preamble\.tex' 'references\.bib' 'figures/' 'tables/' \
  'bundle/.{0,80}ignored|ignored.{0,80}bundle/' 'TODO\.md' 'one line per paragraph' 'one paragraph (per|at a) t' \
  'never draft ahead' 'legends.{0,80}last|last.{0,80}legends' 'results file' 'leave (their|the user.s) wording' \
  'nature-writing' 'nature-polishing' 'nature-statistics' 'nature-citation' 'nature-ref-verifier' \
  'nature-data' 'nature-reviewer' 'references/prerequisites\.md'
require cowrite-claim "$COWRITE"/SKILL.md 'first outline.{0,60}central claim' \
  'result that materially limits' 'approved claim.{0,40}TODO\.md'
owned cowrite-claim-owner "$COWRITE"/SKILL.md 'result that materially limits'
require cowrite-trace "$COWRITE"/SKILL.md \
  '(numerical|quantitative) central claim.{0,80}run.{0,30}(population|cohort)' 'denominator' \
  '(flag|report|state|say).{0,40}(could not|cannot|unable to) (verify|trace|confirm)'
owned cowrite-trace-owner "$COWRITE"/SKILL.md 'run.{0,30}(population|cohort) behind the estimate'
require writing-rules "$COWRITE"/references/writing.md \
  '(each|every) main figure.{0,40}one results section' '(refer|point)s? back' 'open.{0,40}thesis' \
  'close.{0,60}(shows|implies|implication|conclusion)' 'first use.{0,60}short form' \
  'abstract[^.]{0,30}stands? alone[^.]{0,40}(define|defining)[^.]{0,60}uses? (it )?again[^.]{0,60}((introduc|defin)(e|ing)|add(ing)?) none' \
  '(figure.{0,15}table|table.{0,15}figure).{0,20}legends?[^.]{0,40}(may|can) (re)?use[^.]{0,60}main[- ]text[^.]{0,60}(without (re)?defining|without defining.{0,15}again)' \
  '(every|each|all) outcomes?.{0,40}methods' \
  'every panel.{0,60}(every|each) table.{0,40}at least once'
forbid writing-legends-not-standalone "$COWRITE"/references/writing.md \
  'legends?[^.]{0,30}stands? alone|(figure|table)[^.]{0,25}legends?[^.]{0,80}(must|should)[[:space:]]+(re)?define|(^|[[:space:]])(never|do not|don'\''t|no|avoid|forbid|ban)[[:space:]]+[^.]{0,20}abbreviations?[^.]{0,30}legends?|(figure|table)[^.]{0,25}legends?[^.]{0,30}(may not|cannot|can'\''t|must not|should not|never)[[:space:]]+(re)?use[^.]{0,40}abbreviations?'
require writing-rules-use "$COWRITE"/SKILL.md 'references/writing\.md\)?.{0,12}outlines?' \
  'departure from the writing rules' 'each abbreviation.{0,60}defined' 'results section.{0,30}figure' \
  'panel and table.{0,40}cited' 'methods outcome.{0,40}(without|lacking|with no) a? ?result'
owned writing-rules-owner "$COWRITE"/references/writing.md '(each|every) main figure.{0,40}one results section'
precision_priority='precision (comes before|takes precedence over|outweighs) (variety|variation)'
require writing-word-choice "$COWRITE"/references/writing.md "$precision_priority" \
  'most precise in this context' 'most common word' 'vary the vocabulary' \
  'technical terms.{0,80}stay the same' 'measurement or a statistic.{0,120}technical terms'
owned writing-word-choice-owner "$COWRITE"/references/writing.md "$precision_priority"
forbid writing-mandatory-thesaurus "$COWRITE"/references/writing.md \
  'for (each|every) (noun|content word|word)[^.]{0,120}thesaurus|thesaurus[^.]{0,60}for (each|every) (content )?word'
owned writing-abbreviation-owner "$COWRITE"/references/writing.md \
  'abstract[^.]{0,30}stands? alone|legends?[^.]{0,40}(may|can) (re)?use[^.]{0,50}abbreviations?[^.]{0,40}main[- ]text|legends?[^.]{0,40}(may|can) (re)?use[^.]{0,30}main[- ]text[^.]{0,30}abbreviations?'
require revise-skill "$REVISE"/SKILL.md 'name: revise-manuscript' 'description:' \
  'user confirm.{0,40}(submitted|submission)' 'marked copy.{0,40}blocked' \
  '(word for word|verbatim|exactly as written)' \
  'response\.tex' '(one|a single|each) comment (per|each) turn.{0,30}approved order' \
  'until the user accepts' 'reply without an edit' 'copy.{0,30}quoted passage.{0,30}current manuscript' \
  'new analysis.{0,40}(check|verify).{0,30}result.{0,40}before.{0,30}reply' \
  'after all edits.{0,120}quoted passage against' 'marked-copy\.sh' \
  'changed-files\.txt.{0,200}by hand' 'after the plan is approved' \
  'full path.{0,60}as it is now' \
  'compare.{0,40}as-submitted.{0,40}(main\.pdf|clean).{0,40}marked.{0,80}scientific change.{0,160}(tell|report|show).{0,10}the user' \
  'as-submitted.{0,60}changed-files.{0,80}(do|does) not go to the journal' \
  'cannot build the marked copy.{0,80}not built'
owned revise-quote-owner "$REVISE"/SKILL.md 'quot.{0,60}current manuscript'
require revise-capability references/prerequisites.md 'paper-pipeline:revise-manuscript'
require revise-routing SKILL.md 'reviewer.{0,80}revise-manuscript'
require cowrite-capability references/prerequisites.md 'paper-pipeline:cowrite-manuscript' \
  'nature-writing' 'nature-polishing' 'nature-statistics' 'nature-citation' 'nature-ref-verifier' \
  'nature-data' 'nature-reviewer'
require council-skill "$COUNCIL"/SKILL.md 'name: council' 'description:' 'explicitly invokes council' \
  'never substitute' 'orchestrator' 'own name for the level.{0,40}ultrathink' 'same blind.{0,40}brief' \
  'omit your verdict' 'read-only' 'anonymized positions' 'after 3 rounds' 'fixed snapshot' 'council review'
require council-default-panel "$COUNCIL"/SKILL.md \
  'latest astra, opus,? and neon by default' 'resolve the latest general astra, opus,? and neon'
require council-fallbacks "$COUNCIL"/SKILL.md \
  '(^|[^[:alnum:]])(sol[^[:alnum:]].{0,25}astra|astra[^[:alnum:]].{0,25}sol)([^[:alnum:]]|$)' \
  '(^|[^[:alnum:]])(fable (for|replaces|in place of) opus|opus (falls back )?to fable)([^[:alnum:]]|$)' \
  '(^|[^[:alnum:]])(hydrogen[^[:alnum:]].{0,25}neon|neon[^[:alnum:]].{0,25}hydrogen)([^[:alnum:]]|$)'
require council-runtime-fallback "$COUNCIL"/SKILL.md \
  '(fails|failed|failure|errors).{0,80}fall back'
owned council-panel-owner "$COUNCIL"/SKILL.md 'never substitute.{0,20}unavailable member'
owned council-fallbacks-owner "$COUNCIL"/SKILL.md \
  '(^|[^[:alnum:]])(sol[^[:alnum:]].{0,25}astra|astra[^[:alnum:]].{0,25}sol)([^[:alnum:]]|$)'
require cowrite-routing SKILL.md 'manuscript.{0,80}cowrite-manuscript'
require cowrite-scaffold references/bootstrap.md 'manuscript/.{0,80}cowrite-manuscript'
require schematic-skill "$SCHEMATIC"/SKILL.md 'name: nature-schematic' 'description:' \
  'no image-generation model' 'drawn in code' 'before drawing, write `brief\.md`' \
  'place in the source' 'entities it runs from and acts on' 'three options' 'three pickers' 'up to five' 'a critic gets' 'a judge gets' \
  'blocker.{0,40}delivery a draft' 'text.*still text' 'references/figures\.md.*owns' \
  'view the six .{0,60}examples.{0,60} before drawing' 'assets/examples/' \
  'give the examples to every reviewer' 'never their artwork'
require schematic-shape-source "$SCHEMATIC"/SKILL.md 'shape.{0,40}conveys a scientific detail' \
  'source and the feature' 'cannot verify.{0,60}generic symbol'
owned schematic-shape-source-owner "$SCHEMATIC"/SKILL.md 'conveys a scientific detail'
require schematic-reviewers "$SCHEMATIC"/references/reviewer.md 'picker' 'critic' 'judge' \
  'before reading the brief' 'blocker needs evidence' 'settled' 'style record.{0,60}examples' \
  'object sheet' 'composition failure' 'brief does not excuse' 'never a key row' \
  'count against a render' 'smaller than an object off the main path' \
  'long or crossing connectors'
require schematic-style "$SCHEMATIC"/references/style.md 'never under 5 pt' 'flat bar'
# Composition: a lead object with a size floor, real objects, and content cut before sizes.
require schematic-composition "$SCHEMATIC"/references/style.md 'lead object' 'at least 15 mm' \
  'at least 6 mm' 'one structure carries' \
  'no stock pictogram' 'invented data'
owned schematic-composition-owner "$SCHEMATIC"/references/style.md 'at least 15 mm'
require schematic-composition-steps "$SCHEMATIC"/SKILL.md 'the lead object' \
  'cell its figure gives' 'cut content.{0,40}never the sizes' \
  'objects\..{0,200}alone on one sheet' 'no two look alike' \
  'removing or redrawing before adding' 'in the examples at the same print scale' \
  'keep or discard it by the compare rule' \
  'width and height in mm'
for file in SKILL.md references/style.md references/reviewer.md; do
  forbid "schematic-no-image-generation: $file" "$SCHEMATIC/$file" \
    'imagegen|image_gen|gpt-image|OPENAI_API_KEY|vtracer'
done

# Viva: an examiner that reads the repository, changes nothing and hands problems to their owners.
require viva-skill "$VIVA"/SKILL.md 'name: viva-me' 'description:' 'viva me' \
  '(explain|answer).{0,80}no viva' 'trace.{0,40}backward' \
  '(ask|test) nothing you have not (located|found)' 'one question (per|each|a) (message|turn)' \
  'teach nothing until' 'false statement.{0,80}say so' '(do not|never) flatter' 'final defence' \
  'not a review of the repository' 'brief the user can take to .cowrite-manuscript.' 'start writing only when the user asks'
require viva-limits "$VIVA"/SKILL.md 'change nothing' 'only commands that read|read-only' \
  '(write|create) no file' '(never|not).{0,20}fix.{0,40}promote' \
  'grade from the files.{0,20}(never|not) from (your own )?memory' 'again before you grade' 'take precedence' \
  'individual-level'
owned viva-limits-owner "$VIVA"/SKILL.md \
  'grade from the files.{0,20}(never|not) from (your own )?memory'
require viva-opening "$VIVA"/SKILL.md 'first message.{0,200}asks the first' \
  'ask about scope only when' 'during placement.{0,80}(no|without) verdict'
require viva-run "$VIVA"/SKILL.md 'run that produced the result' \
  'cannot tie a result to its run[^.]{0,60}ungraded' \
  'does not hold its topic below (4|the target)'
require viva-levels "$VIVA"/SKILL.md 'placement.{0,30}(at most|no more than) 3' \
  'two checks on different facts.{0,80}from memory in a later turn' \
  'every fact.{0,40}(asked|examined)' 'lower the level'
owned viva-levels-owner "$VIVA"/SKILL.md 'placement.{0,30}(at most|no more than) 3'
require viva-narrowing "$VIVA"/SKILL.md 'without giving the answer' \
  'narrower question[^.]{0,60}(never|not) the whole question'
require viva-numbers "$VIVA"/SKILL.md \
  'headline number.{0,120}from memory.{0,40}exact.{0,80}interval.{0,40}number analysed' \
  'secondary or supplementary number.{0,80}direction.{0,40}rough size.{0,40}file that holds it'
owned viva-numbers-owner "$VIVA"/SKILL.md 'headline number.{0,120}from memory.{0,40}exact'
require viva-problems "$VIVA"/SKILL.md 'fault in the repository' 'hides[^.]{0,40}post hoc' 'never mark the user down' \
  'trick question' '(either|any) of two conflicting sources.{0,30}not wrong' \
  'void a claim in scope.{0,40}as soon as you find it' \
  '(hold back|withhold).{0,30}value.{0,30}under test' \
  'fix is never part of the viva' 'invoke `paper-pipeline:reproducible-analysis`.{0,120}scratch result'
require viva-state "$VIVA"/SKILL.md 'save state.{0,120}block in your reply' 'the commit' \
  'read again what changed' 'test again every topic the changes touch'
# Catches an instruction at the start of a sentence, list item or clause only; viva-limits and
# viva-state carry the invariant.
forbid viva-no-state-file "$VIVA"/SKILL.md \
  '(^|[.:;,-] )((you )?(may|can|should|must) )?(also |then |and )?(save|write|store|keep)( (a|the|this|its|your|viva(-me)?|current|paused|session))* (state|progress|block|map)( block| file)? (to|in|into|on) (a |the )?(local )?((file|disk|repository)([ .,;:)]|$)|`?[./a-z_-]*[./][a-z_./-]+)'
require viva-ungoverned "$VIVA"/SKILL.md 'project.s equivalents' 'create no standard file' \
  'start no adoption' 'do not say what the standard would require'
for file in "$SKILL_DIR"/SKILL.md "$SKILL_DIR"/references/*.md "$COWRITE"/SKILL.md \
  "$COWRITE"/references/*.md; do
  forbid "viva-stand-alone: $file" "$file" 'viva-me'
done
require viva-readme README.md 'skills/viva-me/SKILL\.md'
require viva-source-ownership AGENTS.md 'viva-me.{0,20}owns the viva'

# Evidence provenance stays inspectable; scenario names, numbering, and record layout may evolve.
require pressure-evidence tests/skill_pressure_scenarios.md 'rubric.*hidden|hidden.*rubric' \
  '[0-9]+/[0-9]+' 'RED|baseline' 'manual verification boundar' \
  'blob/[0-9a-f]{40}/tests/skill_pressure_scenarios.md' 'Snakemake' '--config' \
  'environment' 'skip-mark' 'whole task' 'exploratory' 'GREEN'

if ((FAILS)); then printf '%s test(s) failed\n' "$FAILS"; exit 1; fi
printf 'all consistency tests passed\n'
