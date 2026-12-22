#!/usr/bin/env python3
"""Test documentation guards against isolated source snapshots, never target repositories.

These tests prove that selected safeguard removals are detected and harmless formatting
is accepted. They do not execute a research workflow or certify agent behavior.
"""

import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import textwrap
import unittest


SOURCE = Path(__file__).resolve().parents[1]
CHECKER = SOURCE / "tests" / "consistency_test.sh"
SKILL = "skills/reproducible-analysis/"
SCHEMATIC = "skills/nature-schematic/SKILL.md"
COWRITE = "skills/cowrite-manuscript/SKILL.md"
WRITING = "skills/cowrite-manuscript/references/writing.md"
REVISE = "skills/revise-manuscript/SKILL.md"
COUNCIL = "skills/council/SKILL.md"
FIGURE = "skills/multipanel-figure/SKILL.md"
FIGURE_STYLE = "skills/multipanel-figure/references/style.md"
SETUP = "skills/research-setup/SKILL.md"
SCRATCH = "skills/scratch-analysis/SKILL.md"
VIVA = "skills/viva-me/SKILL.md"


class ConsistencyMutations(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="rrs-source-snapshot-")
        self.addCleanup(self.temporary.cleanup)
        self.snapshot = Path(self.temporary.name) / "source"
        shutil.copytree(
            SOURCE,
            self.snapshot,
            ignore=shutil.ignore_patterns(
                ".git", ".venv", "node_modules", "__pycache__", ".superpowers"
            ),
        )

    def run_checker(self):
        environment = os.environ.copy()
        environment["RRS_TEST_ROOT"] = str(self.snapshot)
        return subprocess.run(
            ["/bin/bash", str(CHECKER)],
            env=environment,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

    def remove_paragraph(self, relative_path, marker):
        path = self.snapshot / relative_path
        blocks = re.split(r"(\n\s*\n)", path.read_text())
        matches = [index for index in range(0, len(blocks), 2) if marker in blocks[index]]
        self.assertEqual(len(matches), 1, f"Expected one paragraph containing {marker!r}")
        blocks[matches[0]] = ""
        path.write_text("".join(blocks))

    def remove_phrase(self, relative_path, pattern):
        path = self.snapshot / relative_path
        changed, count = re.subn(pattern, "", path.read_text(), flags=re.DOTALL)
        self.assertEqual(count, 1, f"Expected one occurrence of {pattern!r}")
        path.write_text(changed)

    def assert_rejected_by(self, contract):
        result = self.run_checker()
        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"FAIL: {contract}", result.stdout, result.stdout + result.stderr)

    def test_current_source_passes(self):
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_heading_renames_and_prose_reflow_are_accepted(self):
        # Preserve YAML frontmatter and fenced code; rename headings without retaining titles.
        # Reflow body paragraphs to a substantially different width, without changing words.
        paths = list(self.snapshot.glob("*.md"))
        # The schematic reviewer briefs are addressed by section name, so their headings stay.
        skills = [SKILL, SKILL + "references", "skills/nature-schematic", "skills/revise-manuscript"]
        skills += ["skills/cowrite-manuscript", "skills/cowrite-manuscript/references", "skills/council"]
        skills += ["skills/viva-me", "skills/scratch-analysis", "skills/research-setup"]
        skills += ["skills/multipanel-figure"]
        for directory in (*skills, "agents", "tests"):
            paths.extend((self.snapshot / directory).glob("*.md"))
        for path in paths:
            source = path.read_text()
            frontmatter = ""
            if source.startswith("---\n"):
                _, frontmatter_body, source = source.split("---", 2)
                frontmatter = "---" + frontmatter_body + "---"
            blocks = re.split(r"(```.*?```)", source, flags=re.DOTALL)
            for index in range(0, len(blocks), 2):
                blocks[index] = re.sub(r"^#{1,6} .*", "## Renamed section", blocks[index], flags=re.M)
                paragraphs = re.split(r"(\n\s*\n)", blocks[index])
                for item in range(0, len(paragraphs), 2):
                    paragraph = paragraphs[item]
                    if not paragraph.lstrip().startswith(("#", "|", "-", ">")) and not re.search(
                        r"^\s*\d+\.", paragraph, re.M
                    ):
                        paragraphs[item] = textwrap.fill(
                            " ".join(paragraph.split()), width=57,
                            break_long_words=False, break_on_hyphens=False,
                        )
                blocks[index] = "".join(paragraphs)
            path.write_text(frontmatter + "".join(blocks))
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_council_member_substitution_is_rejected(self):
        self.remove_phrase(COUNCIL, r"Never\s+substitute any other unavailable member;\s+")
        self.assert_rejected_by("council-skill")

    def test_council_fallback_sol_removal_is_rejected(self):
        self.remove_phrase(COUNCIL, r"Sol for Astra,\s+")
        self.assert_rejected_by("council-fallbacks")

    def test_council_default_fable_is_rejected(self):
        self.replace_phrase(
            COUNCIL, r"latest\s+general\s+Astra,\s+Opus,", "latest general Astra, Fable,"
        )
        self.assert_rejected_by("council-default-panel")

    def test_council_fallback_fable_removal_is_rejected(self):
        self.remove_phrase(COUNCIL, r"Fable\s+for\s+Opus,\s+")
        self.assert_rejected_by("council-fallbacks")

    def test_council_fallback_reversal_is_rejected(self):
        self.replace_phrase(COUNCIL, r"Fable\s+for\s+Opus", "Opus for Fable")
        self.assert_rejected_by("council-fallbacks")

    def test_council_fallback_hydrogen_removal_is_rejected(self):
        self.remove_phrase(COUNCIL, r"and Hydrogen for Neon")
        self.assert_rejected_by("council-fallbacks")

    def test_council_runtime_fallback_removal_is_rejected(self):
        self.remove_phrase(COUNCIL, r"\s+or\s+its\s+run\s+fails")
        self.assert_rejected_by("council-runtime-fallback")

    def test_council_fallbacks_paraphrase_is_accepted(self):
        self.replace_phrase(
            COUNCIL,
            r"If a default family is unavailable.*?same\s+exclusions, and report the swap\.",
            "When a default member is missing or errors, fall back: Sol replaces Astra, Fable "
            "replaces Opus, and Hydrogen replaces Neon, applying the same exclusions.",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_slow_command_check_retention_removal_is_rejected(self):
        self.remove_phrase(
            SKILL + "SKILL.md", r"still\s+run\s+every\s+check\s+you\s+normally\s+would,\s+and\s+"
        )
        self.assert_rejected_by("slow-commands")

    def test_schematic_polish_boundary_removal_is_rejected(self):
        self.remove_phrase(SCHEMATIC, r"Polish\s+adds\s+no\s+entity,.*?brief\s+lacks\.")
        self.assert_rejected_by("schematic-polish")

    def test_figure_polish_boundary_removal_is_rejected(self):
        self.remove_phrase(FIGURE, r"Polish\s+adds\s+no\s+mark,.*?not\s+support\.")
        self.assert_rejected_by("figure-polish")

    def test_broad_discovery_is_not_hidden_by_body_scope(self):
        limit = r"\s+in\s+a\s+repository\s+that\s+follows\s+the\s+paper-pipeline\s+standard"
        self.remove_phrase(SKILL + "SKILL.md", limit)
        self.assert_rejected_by("strict-discovery")
        self.remove_phrase(SCRATCH, limit)
        self.assert_rejected_by("scratch-discovery")

    def test_readme_broken_relative_link_is_rejected(self):
        self.replace_phrase(
            "README.md",
            r"skills/cowrite-manuscript/references/writing\.md",
            "skills/cowrite-manuscript/references/missing.md",
        )
        self.assert_rejected_by(
            "missing-link-target: README.md -> skills/cowrite-manuscript/references/missing.md"
        )

    def test_raw_immutability_removal(self):
        self.remove_phrase(SKILL + "SKILL.md", r"\*\*Raw data is immutable\.\*\*")
        self.assert_rejected_by("scientific-safety")

    def test_transactional_replacement_removal(self):
        self.remove_phrase(SKILL + "SKILL.md", r"A failed run preserves.*?declared destination\.")
        self.assert_rejected_by("transactional-output")

    def test_rule_parameter_invalidation_removal(self):
        self.remove_paragraph(SKILL + "references/configuration.md", "Package functions never")
        self.assert_rejected_by("explicit-rule-params")

    def test_effective_configuration_guard_removal(self):
        self.remove_paragraph(SKILL + "references/configuration.md", "`--config` and `--configfile`")
        self.assert_rejected_by("override-rejection")

    def test_manifest_ordering_and_ancient_edge_removal(self):
        self.remove_paragraph(SKILL + "references/configuration.md", "A manifest rule takes")
        self.assert_rejected_by("manifest-provenance")

    def test_configuration_granularity_removal(self):
        self.remove_paragraph(SKILL + "references/configuration.md", "Draw file boundaries by concern")
        self.assert_rejected_by("config-granularity")

    def test_implicit_data_correction_boundary_removal(self):
        self.remove_phrase(SKILL + "references/data.md", r"Validation makes no implicit correction\.")
        self.assert_rejected_by("correction-free-validation")

    def test_training_leakage_boundary_removal(self):
        self.remove_paragraph(SKILL + "references/analysis.md", "For predictive work")
        self.assert_rejected_by("training-leakage")

    def test_publication_editable_delivery_removal(self):
        self.remove_paragraph(FIGURE, "export editable SVG and PDF")
        self.assert_rejected_by("publication-figure-contract")

    def test_figure_exemplar_viewing_removal(self):
        self.remove_phrase(
            FIGURE,
            r"After\s+invoking\s+`nature-figure`,\s+view\s+all\s+\[bundled\s+exemplars\]"
            r"\(assets/figure-exemplars/\)\s+and\s+infer\s+their\s+visual\s+style\s+as\s+"
            r"additional\s+guidance\.\s+",
        )
        self.assert_rejected_by("figure-exemplars")

    def test_figure_exemplar_disclosure_removal(self):
        self.remove_phrase(FIGURE, r"mention\s+that\s+and\s+")
        self.assert_rejected_by("figure-exemplars")

    def test_figure_exemplar_guidance_status_removal(self):
        self.remove_phrase(FIGURE, r"as\s+additional\s+guidance")
        self.assert_rejected_by("figure-exemplars")

    def test_publication_route_to_figure_skill_removal(self):
        self.remove_phrase(
            SKILL + "references/figures.md", r"Resolve\s+and\s+invoke\s+`multipanel-figure`"
        )
        self.assert_rejected_by("scoped-figures")

    def test_scratch_figure_data_removal(self):
        self.remove_phrase(
            SCRATCH, r"and\s+the\s+data\s+behind\s+every\s+quantitative\s+mark"
        )
        self.assert_rejected_by("scratch-plots")

    def test_scratch_limit_removal(self):
        self.remove_phrase(SCRATCH, r"Never\s+skip,\s+disable\s+or\s+loosen\s+a\s+check[^.]*\.")
        self.assert_rejected_by("scratch-limits")

    def test_scratch_handover_removal(self):
        self.remove_phrase(
            SCRATCH, r"invoke\s+`paper-pipeline:reproducible-analysis`\s+before"
        )
        self.assert_rejected_by("scratch-handover")

    def test_stage_route_to_scratch_removal(self):
        self.remove_phrase(SKILL + "SKILL.md", r"Resolve\s+and\s+invoke\s+`scratch-analysis`")
        self.assert_rejected_by("stage")

    def test_reported_exploratory_analysis_rule_reversal(self):
        for path, name in ((SKILL + "SKILL.md", "SKILL.md"), (SCRATCH, SCRATCH)):
            with self.subTest(name):
                self.replace_phrase(path, r"(will\s+be\s+reported\s+is)\s+strict", r"\1 not strict")
                self.assert_rejected_by(f"reported-is-strict: {name}")

    def test_description_reversals_are_rejected(self):
        strict, scratch = (SKILL + "SKILL.md", "strict-discovery"), (SCRATCH, "scratch-discovery")
        # The two contracts fail independently, so one checker run can test a change to each.
        for changes in (
            (
                (strict, r"that\s+a\s+paper", "that no paper"),
                (scratch, r"Not\s+for\s+an\s+analysis", "Also for an analysis"),
            ),
            (
                (strict, r"This\s+includes\s+exploratory", "This excludes exploratory"),
                (scratch, r"\s+in\s+a\s+paper,\s+reported\s+result\s+or\s+declared\s+output", ""),
            ),
            (
                (strict, r"and\s+using\s+a\s+scratch", "and not using a scratch"),
                (scratch, r",\s+reported\s+result\s+or\s+declared\s+pipeline\s+output\s+relies", " relies"),
            ),
            ((strict, r",\s+reported\s+result\s+or\s+declared\s+pipeline\s+output\s+relies", " relies"),),
            ((strict, r",\s+including\s+its\s+code,[^.]*?\s+CI,", ","),),
        ):
            originals = {path: (self.snapshot / path).read_text() for (path, _), _, _ in changes}
            for (path, _), pattern, new_text in changes:
                self.replace_phrase(path, pattern, new_text)
            result = self.run_checker()
            for (path, contract), pattern, _ in changes:
                with self.subTest(pattern):
                    self.assertIn(f"FAIL: {contract}\n", result.stdout)
                (self.snapshot / path).write_text(originals[path])

    def test_division_paraphrase_is_accepted(self):
        self.replace_phrase(
            SKILL + "SKILL.md",
            r"An\s+exploratory\s+or\s+post\s+hoc\s+analysis\s+that\s+will\s+be\s+reported\s+is\s+strict:[^.]*\.",
            "Reported exploratory and post hoc analyses are strict. Those labels do not set the stage.",
        )
        self.replace_phrase(
            SKILL + "SKILL.md",
            r"This\s+includes\s+exploratory\s+and\s+post\s+hoc\s+analyses\s+that\s+will\s+be\s+reported,",
            "Including any post hoc or exploratory analysis to be reported,",
        )
        self.replace_phrase(SKILL + "SKILL.md", r"and\s+keep\s+their\s+exploratory", "and retain their exploratory")
        self.replace_phrase(
            SKILL + "SKILL.md",
            r"Showing\s+it\s+in\s+a\s+lab\s+meeting,\s+talk\s+or\s+poster\s+does\s+not\s+make\s+it\s+strict;",
            "A plot on a poster or in a talk is still scratch;",
        )
        reported = "- an analysis that will be reported\n"
        self.replace_phrase(SCRATCH, rf"{reported}(- a change to code.*?results\n)", rf"\1{reported}")
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_scratch_handover_of_a_new_reported_analysis_removal(self):
        self.remove_phrase(SCRATCH, r"(?m)^- an\s+analysis\s+that\s+will\s+be\s+reported\n")
        self.assert_rejected_by("scratch-handover")

    def test_promotion_relocated_instructions_removal(self):
        promotion = SKILL + "references/promotion.md"
        self.replace_phrase(promotion, r"Stop,\s+say\s+so,\s+and\s+offer", "Continue, and offer")
        self.assert_rejected_by("promotion-ungoverned")
        self.remove_phrase(promotion, r"Then\s+resume\s+the\s+figure[^.]*\.")
        self.assert_rejected_by("promotion")

    def test_division_reversals_are_rejected(self):
        for path, pattern, reversed_text in (
            (SKILL + "SKILL.md", r"sweep\s+that\s+no\s+declared", "sweep that any declared"),
            (SCRATCH, r"sweep\s+that\s+no\s+declared", "sweep that any declared"),
            (FIGURE, r"is\s+promoted\s+through\s+that\s+skill\s+before", "is not promoted before"),
            ("README.md", r"(\*\*No:\*\*\s+use\s+`)scratch-analysis", r"\1reproducible-analysis"),
        ):
            self.replace_phrase(path, pattern, reversed_text)
        result = self.run_checker()
        for contract in ("stage", "scratch-skill", "stage-publication-figure", "entry-readme"):
            self.assertIn(f"FAIL: {contract}\n", result.stdout)
        for pattern, reversed_text in (
            (r"even\s+for\s+an\s+analysis\s+you", "but not for an analysis you"),
            (r"will\s+a\s+paper,[^?]*\?", "is this a look that nothing relies on?"),
        ):
            shutil.copy(SOURCE / "README.md", self.snapshot / "README.md")
            self.replace_phrase("README.md", pattern, reversed_text)
            self.assert_rejected_by("entry-readme")

    def test_talk_and_poster_reversals_are_rejected(self):
        shown = r"poster\s+does\s+not\s+make\s+it\s+strict"
        for path, pattern, reversed_text in (
            (SKILL + "SKILL.md", shown, "poster makes it strict"),
            (SCRATCH, shown, "poster makes it strict"),
            (SCRATCH, r"This\s+includes\s+work\s+shown", "This excludes work shown"),
            ("README.md", r"poster\s+counts\s+as\s+scratch", "poster counts as strict"),
        ):
            self.replace_phrase(path, pattern, reversed_text)
        result = self.run_checker()
        for contract in ("stage", "scratch-skill", "scratch-discovery", "entry-readme"):
            with self.subTest(contract):
                self.assertIn(f"FAIL: {contract}\n", result.stdout)

    def test_manuscript_promotion_reversals_are_rejected(self):
        for path in (COWRITE, REVISE):
            self.replace_phrase(path, r"is\s+promoted", "need not be promoted")
        result = self.run_checker()
        for contract in ("stage-manuscript", "stage-revision"):
            with self.subTest(contract):
                self.assertIn(f"FAIL: {contract}\n", result.stdout)
        shutil.copy(SOURCE / COWRITE, self.snapshot / COWRITE)
        self.remove_phrase(COWRITE, r"That\s+skill's\s+Stage\s+section[^.]*\.")
        self.assert_rejected_by("stage-manuscript")

    def test_description_reported_exploratory_removal(self):
        for path, contract in ((SKILL + "SKILL.md", "strict-discovery"), (SCRATCH, "scratch-discovery")):
            with self.subTest(contract):
                front, separator, body = (self.snapshot / path).read_text().partition("\n---\n")
                (self.snapshot / path).write_text(
                    re.sub(r"exploratory|post\s+hoc", "other", front) + separator + body
                )
                self.assert_rejected_by(contract)

    def test_retired_skill_name_is_rejected(self):
        path = self.snapshot / COWRITE
        path.write_text(path.read_text() + "\nTo rely on the result, invoke `research-promote`.\n")
        self.assert_rejected_by("retired-skill-names")

    def test_light_setup_authorization_removal(self):
        self.remove_phrase(
            SKILL + "references/bootstrap.md",
            r"The\s+request\s+and\s+these\s+answers\s+authorize\s+the\s+scaffold\.",
        )
        self.assert_rejected_by("light-setup")

    def test_stage_promotion_authority_removal(self):
        self.remove_phrase(SKILL + "SKILL.md", r"Only\s+the\s+user\s+authorizes\s+promotion\.")
        self.assert_rejected_by("stage")

    def test_stage_relabel_guard_removal(self):
        self.remove_phrase(
            SKILL + "SKILL.md",
            r"Calling\s+work\s+scratch\s+or\s+exploratory\s+never\s+moves\s+it\s+out\s+of\s+a\s+gate[^.]*\.",
        )
        self.assert_rejected_by("stage")

    def test_stage_reliance_removal(self):
        self.remove_phrase(
            SKILL + "SKILL.md", r"Complete\s+promotion\s+of\s+scratch\s+results\s+before\s+relying\s+on\s+them\s+as\s+findings\."
        )
        self.assert_rejected_by("stage")

    def test_reported_exploratory_status_removal(self):
        self.replace_phrase(SKILL + "SKILL.md", r"when\s+they\s+are\s+reported\s+or\s+promoted", "when they are promoted")
        self.assert_rejected_by("stage")

    def test_exploratory_plan_requirement_reversal(self):
        self.replace_phrase(
            SKILL + "references/analysis.md",
            r",\s+or\s+an\s+exploratory\s+one\s+at\s+the\s+full\s+gate,",
            " (not an exploratory one at the full gate),",
        )
        self.assert_rejected_by("analysis-plan")

    def test_stage_strict_import_ban_removal(self):
        self.remove_phrase(
            SKILL + "SKILL.md",
            r"Strict\s+code,[^.]*never\s+import\s+or\s+read\s+anything\s+under\s+an\s+exploratory\s+path[^.]*\.",
        )
        self.assert_rejected_by("stage-code-location")

    def test_finalization_archive_ban_removal(self):
        self.remove_phrase(SKILL + "references/governance.md", r"Add\s+no\s+in-tree\s+archive[^.]*\.")
        self.assert_rejected_by("finalization")

    def test_finalization_named_removal_only(self):
        self.remove_phrase(
            SKILL + "references/governance.md", r"Remove\s+only\s+the\s+items\s+the\s+user\s+names[^.]*\."
        )
        self.assert_rejected_by("finalization")

    def test_deferred_pipeline_trigger_removal(self):
        self.remove_phrase(
            SKILL + "references/bootstrap.md",
            r"Add\s+the\s+deferred\s+parts\s+before\s+the\s+first\s+strict\s+work[^.]*\.",
        )
        self.assert_rejected_by("deferred-pipeline")

    def test_deferred_pipeline_keeps_ci(self):
        self.remove_phrase(
            SKILL + "references/bootstrap.md",
            r"lint,\s+pre-commit\s+and\s+CI\s+are\s+created\s+at\s+set-up",
        )
        self.assert_rejected_by("deferred-pipeline")

    def test_entry_invocation_removal(self):
        self.remove_phrase(SETUP, r"Resolve\s+and\s+invoke\s+`paper-pipeline:reproducible-analysis`")
        self.assert_rejected_by("entry-setup")

    def test_entry_rule_copied_into_entry(self):
        path = self.snapshot / SETUP
        path.write_text(path.read_text() + "\nWrite artifacts under `results/exploratory/<name>/`.\n")
        self.assert_rejected_by("entry-setup-no-rules")

    def test_viva_write_ban_removal(self):
        self.remove_phrase(VIVA, r"Write\s+no\s+file,\s+and\s+")
        self.assert_rejected_by("viva-limits")

    def test_viva_limits_paraphrase_is_accepted(self):
        self.replace_phrase(
            VIVA,
            r"Change nothing\. Run only commands that read\. Write no file, and never fix,\s+rerun,"
            r"\s+record\s+or\s+promote anything during the viva\.",
            "Change nothing and create no file. Every operation is read-only, so do not fix, rerun, "
            "record or promote anything while the viva runs.",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_viva_fix_inside_the_viva_is_rejected(self):
        self.remove_phrase(VIVA, r"A\s+fix\s+is\s+never\s+part\s+of\s+the\s+viva,[^.]*\.")
        self.assert_rejected_by("viva-problems")

    def test_viva_headline_number_bar_removal(self):
        self.remove_phrase(VIVA, r"A\s+headline\s+number,[^.]*\.")
        self.assert_rejected_by("viva-numbers")

    def test_viva_whole_question_repeat_ban_removal(self):
        self.remove_phrase(VIVA, r":\s+one\s+part\s+of\s+what\s+is\s+missing,\s+never\s+the\s+whole\s+question\s+again")
        self.assert_rejected_by("viva-narrowing")

    def test_viva_level_inflation_is_rejected(self):
        self.remove_phrase(VIVA, r"on\s+different\s+facts\s+of\s+the\s+topic")
        self.assert_rejected_by("viva-levels")

    def test_viva_untied_result_graded_is_rejected(self):
        self.remove_phrase(VIVA, r"say\s+so\s+and\s+leave\s+what\s+produced\s+it\s+ungraded")
        self.assert_rejected_by("viva-run")

    def test_viva_state_written_to_a_file_is_rejected(self):
        for sentence in (
            "Also save the state block to a file named `.viva-state`.",
            "- Write the state block to .viva-state.",
            "On pause, write the state block to `.viva/state.md`.",
            "You may save the state block to a file.",
            "- Save progress in docs/viva.md after each topic.",
            "Write a state file to disk.",
        ):
            with self.subTest(sentence=sentence):
                path = self.snapshot / VIVA
                original = path.read_text()
                path.write_text(original + "\n" + sentence + "\n")
                self.assert_rejected_by("viva-no-state-file")
                path.write_text(original)

    def test_viva_state_file_ban_is_accepted(self):
        for sentence in (
            "Never save the state block to a file.",
            "Write the state block in the reply and never to a file.",
            "Keep the map in your reply, never in a file.",
            "Write no state block to a file.",
            "Never fix it, and keep the map in the repository's own words.",
        ):
            with self.subTest(sentence=sentence):
                path = self.snapshot / VIVA
                original = path.read_text()
                path.write_text(original + "\n" + sentence + "\n")
                result = self.run_checker()
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                path.write_text(original)

    def test_viva_ungoverned_removal(self):
        self.remove_phrase(VIVA, r"Create\s+no\s+standard\s+file,\s+start\s+no\s+adoption,\s+and\s+")
        self.assert_rejected_by("viva-ungoverned")

    def test_viva_routed_from_reproducible_analysis_is_rejected(self):
        path = self.snapshot / (SKILL + "SKILL.md")
        path.write_text(path.read_text() + "\nBefore writing, invoke `viva-me`.\n")
        self.assert_rejected_by("viva-stand-alone: skills/reproducible-analysis/SKILL.md")

    def test_scratch_ungoverned_removal(self):
        self.remove_phrase(SCRATCH, r"create\s+no\s+standard\s+folders\s+or\s+notebook,")
        self.assert_rejected_by("scratch-ungoverned")

    def test_promotion_ungoverned_removal(self):
        self.remove_phrase(
            SKILL + "references/promotion.md",
            r"there\s+is\s+no\s+strict\s+work\s+to\s+promote\s+into",
        )
        self.assert_rejected_by("promotion-ungoverned")

    def test_entry_routing_back_from_reproducible_analysis(self):
        path = self.snapshot / (SKILL + "SKILL.md")
        path.write_text(path.read_text() + "\nFor a new repository, invoke `research-setup`.\n")
        self.assert_rejected_by("entry-routing-one-way")

    def test_promotion_copy_ban_removal(self):
        self.remove_phrase(
            SKILL + "references/promotion.md",
            r"Never\s+copy\s+a\s+file\s+out\s+of\s+`results/exploratory/`\.",
        )
        self.assert_rejected_by("promotion")

    def test_promotion_comparison_removal(self):
        self.remove_phrase(
            SKILL + "references/promotion.md", r"Compare\s+the\s+regenerated\s+values[^.]*\."
        )
        self.assert_rejected_by("promotion")

    def test_figure_style_reading_removal(self):
        self.remove_phrase(
            FIGURE, r"Then\s+read\s+\[references/style\.md\]\(references/style\.md\)\s+in\s+full"
        )
        self.assert_rejected_by("figure-skill")

    def test_figure_layout_proof_removal(self):
        self.remove_paragraph(FIGURE, "Before polishing any panel")
        self.assert_rejected_by("figure-skill")

    def test_figure_unproofed_report_removal(self):
        self.remove_phrase(
            FIGURE, r"A\s+figure\s+with\s+no\s+recorded\s+mock-up.*?never\s+as\s+passing\."
        )
        self.assert_rejected_by("figure-skill")

    def test_schematic_reviewer_style_sections_removal(self):
        self.remove_phrase(FIGURE, r"Give\s+every\s+reviewer\s+it\s+starts.*?two\s+differ\.")
        self.assert_rejected_by("figure-skill")

    def test_figure_style_blank_limit_removal(self):
        self.remove_phrase(FIGURE_STYLE, r"Limits:\s+20%\s+of\s+the\s+figure;")
        self.assert_rejected_by("figure-style")

    def test_figure_style_palette_has_one_owner(self):
        path = self.snapshot / FIGURE
        path.write_text(path.read_text() + "\nCohorts use blue `#175797` first.\n")
        self.assert_rejected_by("figure-style-palette-owner")

    def test_generated_image_authorization_removal(self):
        self.remove_phrase(
            SKILL + "references/figures.md", r"only\s+after\s+the\s+user\s+authorizes\s+it"
        )
        self.assert_rejected_by("schematic-contract")

    def test_schematic_relation_table_removal(self):
        self.remove_paragraph(SKILL + "references/figures.md", "relation table")
        self.assert_rejected_by("schematic-contract")

    def test_schematic_image_generation_ban_removal(self):
        self.remove_phrase(
            "skills/nature-schematic/SKILL.md", r"No\s+image-generation\s+model\s+takes\s+part"
        )
        self.assert_rejected_by("schematic-skill")

    def test_schematic_example_viewing_removal(self):
        self.remove_phrase(
            "skills/nature-schematic/SKILL.md",
            r"View\s+the\s+six\s+\[[^\]]*\]\([^)]*\)\s+before\s+drawing",
        )
        self.assert_rejected_by("schematic-skill")

    def test_schematic_lead_object_size_removal(self):
        self.remove_phrase(
            "skills/nature-schematic/references/style.md",
            r"is\s+at\s+least\s+15\s+mm\s+on\s+its\s+long\s+side",
        )
        self.assert_rejected_by("schematic-composition")

    def test_schematic_composition_waiver_removal(self):
        self.remove_phrase(
            "skills/nature-schematic/references/reviewer.md",
            r",\s+and\s+a\s+note\s+in\s+the\s+brief\s+does\s+not\s+excuse\s+one",
        )
        self.assert_rejected_by("schematic-reviewers")

    def test_schematic_closing_edit_rule_removal(self):
        self.remove_phrase(
            "skills/nature-schematic/SKILL.md",
            r",\s+and\s+keep\s+or\s+discard\s+it\s+by\s+the\s+Compare\s+rule",
        )
        self.assert_rejected_by("schematic-composition-steps")

    def test_schematic_example_copying_ban_removal(self):
        self.remove_phrase("skills/nature-schematic/SKILL.md", r",\s+never\s+their\s+artwork")
        self.assert_rejected_by("schematic-skill")

    def test_figure_companion_install_removal(self):
        self.remove_phrase(SKILL + "references/prerequisites.md", r"(?<=--skill nature-figure) nature-shared")
        self.assert_rejected_by("figure-companion")

    def test_cowrite_turn_taking_removal(self):
        self.remove_phrase("skills/cowrite-manuscript/SKILL.md", r"Never draft ahead[^.]*\.")
        self.assert_rejected_by("cowrite-skill")

    def test_cowrite_capability_removal(self):
        self.remove_phrase(SKILL + "references/prerequisites.md", r"\| `paper-pipeline:cowrite-manuscript`[^\n]*\n")
        self.assert_rejected_by("cowrite-capability")

    def test_unavailable_host_boundary_removal(self):
        self.remove_paragraph(SKILL + "references/prerequisites.md", "An unavailable host or resolver")
        self.assert_rejected_by("real-host-proof")

    def test_target_policy_prohibition_removal(self):
        self.remove_phrase(
            SKILL + "references/prerequisites.md",
            r"Never\s+create or modify a target `AGENTS\.md`, `CLAUDE\.md`, or `CODEX\.md`\.",
        )
        self.assert_rejected_by("canonical-installation")

    def test_user_only_review_waiver_removal(self):
        self.remove_phrase(
            SKILL + "references/governance.md",
            r"Only the user waives or defers[^.]*\.",
        )
        self.assert_rejected_by("scoped-waiver")

    def test_critique_exemption_boundary_removal(self):
        self.remove_phrase(
            SKILL + "references/analysis.md",
            r"\s+when\s+it\s+cannot\s+change\s+the\s+values\s+analyzed[^.]*",
        )
        self.assert_rejected_by("independent-science")

    def test_results_chosen_setting_boundary_removal(self):
        self.remove_phrase(
            SKILL + "SKILL.md", r"A setting\s+chosen\s+because of the results[^.]*\."
        )
        self.assert_rejected_by("critique-gates")

    def test_descriptive_addition_boundary_removal(self):
        self.remove_phrase(SKILL + "SKILL.md", r"that\s+supports\s+no\s+stated\s+finding")
        self.assert_rejected_by("critique-gates")

    def test_simplifier_size_threshold_removal(self):
        self.remove_phrase(
            SKILL + "references/governance.md",
            r"adds\s+or\s+rewrites\s+about\s+50\s+lines\s+of\s+logic\s+or\s+more",
        )
        self.assert_rejected_by("coherent-review")

    def test_scripts_folder_mention_is_rejected(self):
        path = self.snapshot / SCRATCH
        path.write_text(path.read_text() + "\nPut scratch scripts under `scripts/exploratory/`.\n")
        self.assert_rejected_by(f"no-scripts-folder: {SCRATCH}")

    def test_plugin_supplied_profile_removal(self):
        self.remove_phrase(
            SKILL + "references/prerequisites.md",
            r"- For a Claude Code host, the plugin supplies.*?write no repository copy\.\n",
        )
        self.assert_rejected_by("canonical-installation")

    def test_project_history_boundary_removal(self):
        self.remove_paragraph(SKILL + "SKILL.md", "only file that records")
        self.assert_rejected_by("current-state-text")

    def test_public_api_compatibility_boundary_removal(self):
        self.remove_phrase(
            "agents/research-code-simplifier.md",
            r"If compatibility is unknown, leave the code\s+unchanged and report the boundary\.",
        )
        self.assert_rejected_by("simplifier-supported-use")


    def test_figure_unit_order_removal(self):
        self.remove_phrase(
            FIGURE,
            r"Where panels show the same individual units.*?across panels\.\s",
        )
        self.assert_rejected_by("figure-unit-link")

    def test_figure_example_selection_removal(self):
        self.remove_phrase(
            FIGURE,
            r"Record in the contract how a displayed\s+example.*?another\s+panel\.",
        )
        self.assert_rejected_by("figure-unit-link")

    def test_schematic_shape_source_removal(self):
        self.remove_phrase(SCHEMATIC, r"- each shape whose form conveys.*?you\s+checked\.")
        self.assert_rejected_by("schematic-shape-source")

    def test_schematic_generic_symbol_removal(self):
        self.remove_phrase(SCHEMATIC, r"If\s+you cannot verify the feature.*?in the\s+brief\.")
        self.assert_rejected_by("schematic-shape-source")

    def test_cowrite_trace_removal(self):
        self.remove_phrase(COWRITE, r"When proposing a\s+numerical\s+central\s+claim.*?could\s+not\s+verify\.")
        self.assert_rejected_by("cowrite-trace")

    def replace_phrase(self, relative_path, pattern, replacement):
        path = self.snapshot / relative_path
        changed, count = re.subn(pattern, replacement, path.read_text(), flags=re.DOTALL)
        self.assertEqual(count, 1, f"Expected one occurrence of {pattern!r}")
        path.write_text(changed)

    def test_cowrite_trace_without_the_flag_is_rejected(self):
        self.replace_phrase(COWRITE, r",\s+and\s+flag\s+anything\s+you\s+could\s+not\s+verify\.", ".")
        self.assert_rejected_by("cowrite-trace")

    def test_cowrite_trace_paraphrase_is_accepted(self):
        self.replace_phrase(
            COWRITE,
            r"When proposing a\s+numerical\s+central\s+claim.*?could\s+not\s+verify\.",
            "For a numerical central claim, name the analysis run and cohort behind the estimate "
            "and its denominator if it has one, and say what you cannot confirm.",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_figure_schematic_per_main_figure_removal(self):
        self.remove_phrase(FIGURE, r"A main figure with more than one panel includes at\s+least\s+one\s+schematic\s+panel\.")
        self.assert_rejected_by("figure-composition")

    def test_figure_spanning_panels_removal(self):
        self.remove_phrase(FIGURE, r"Size\s+each\s+panel\s+to\s+its\s+content.*?needs\s+the\s+room\.")
        self.assert_rejected_by("figure-composition")

    def test_figure_no_explaining_sentence_removal(self):
        self.remove_phrase(FIGURE, r"Write no sentence on a panel.*?figure\s+legend\.")
        self.assert_rejected_by("figure-composition")

    def test_figure_schematic_made_optional_is_rejected(self):
        self.replace_phrase(FIGURE, r"includes(\s+at\s+least\s+one\s+schematic\s+panel)", r"may include\1")
        self.assert_rejected_by("figure-composition")

    def test_figure_sizing_by_content_removal(self):
        self.replace_phrase(FIGURE, r"Size\s+each\s+panel\s+to\s+its\s+content,\s+and\s+let", "Let")
        self.assert_rejected_by("figure-composition")

    def test_figure_span_removal(self):
        self.replace_phrase(FIGURE, r",\s+and\s+let\s+a\s+panel\s+span.*?needs\s+the\s+room\.", ".")
        self.assert_rejected_by("figure-composition")

    def test_figure_span_forbidden_is_rejected(self):
        self.replace_phrase(FIGURE, r"and\s+let\s+a\s+panel\s+span", "and never let a panel span")
        self.assert_rejected_by("figure-composition-span-allowed")

    def test_figure_labelling_sentence_removal(self):
        self.replace_phrase(FIGURE, r"\s+or\s+says\s+what\s+is\s+labelled;", ";")
        self.assert_rejected_by("figure-composition")

    def test_figure_composition_paraphrase_is_accepted(self):
        self.replace_phrase(
            FIGURE,
            r"A main figure with more than one panel includes at\s+least\s+one\s+schematic\s+panel\..*?needs\s+the\s+room\.",
            "Every main figure of several panels has at least one schematic panel. Panels are sized by "
            "their content, and a panel may span rows or columns when its content calls for it.",
        )
        self.replace_phrase(
            FIGURE,
            r"Write no sentence on a panel.*?figure\s+legend\.",
            "Put sentences explaining panel encodings or label selection in the figure legend only.",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_figure_representations_removal(self):
        self.remove_phrase(
            FIGURE,
            r"Vary\s+data\s+representations\s+across\s+figures\s+and\s+panels.*?mixed\s+with\s+plots\.",
        )
        self.assert_rejected_by("figure-representations")

    def test_figure_representations_bar_scatter_guard_removal(self):
        self.remove_phrase(
            FIGURE,
            r"\s+rather\s+than\s+defaulting\s+to\s+bar\s+and\s+scatter\s+plots",
        )
        self.assert_rejected_by("figure-representations")

    def test_figure_representations_data_fit_removal(self):
        self.remove_phrase(
            FIGURE,
            r"\s+suited\s+to\s+the\s+data",
        )
        self.assert_rejected_by("figure-representations")

    def test_figure_representations_diagrams_mixed_removal(self):
        self.remove_phrase(
            FIGURE,
            r",\s+or\s+diagrams\s+mixed\s+with\s+plots",
        )
        self.assert_rejected_by("figure-representations")

    def test_figure_representations_uniform_bar_scatter_is_rejected(self):
        self.replace_phrase(
            FIGURE,
            r"rather\s+than\s+defaulting\s+to\s+bar\s+and\s+scatter\s+plots",
            "and stick to bar and scatter plots",
        )
        self.assert_rejected_by("figure-representations-not-uniform")

    def test_figure_representations_negated_vary_is_rejected(self):
        self.replace_phrase(
            FIGURE,
            r"Vary\s+data\s+representations",
            "Never vary data representations",
        )
        self.assert_rejected_by("figure-representations-not-weakened")

    def test_figure_representations_optional_vary_is_rejected(self):
        self.replace_phrase(
            FIGURE,
            r"Vary\s+data\s+representations",
            "Optionally vary data representations",
        )
        self.assert_rejected_by("figure-representations-not-weakened")

    def test_figure_representations_unsuited_data_is_rejected(self):
        self.replace_phrase(
            FIGURE,
            r"suited\s+to\s+the\s+data",
            "unsuited to the data",
        )
        self.assert_rejected_by("figure-representations")

    def test_figure_representations_never_mixed_diagrams_is_rejected(self):
        self.replace_phrase(
            FIGURE,
            r"diagrams\s+mixed\s+with\s+plots",
            "diagrams never mixed with plots",
        )
        self.assert_rejected_by("figure-representations")

    def test_figure_representations_bar_scatter_preferred_is_rejected(self):
        self.replace_phrase(
            FIGURE,
            r"rather\s+than\s+defaulting\s+to\s+bar\s+and\s+scatter\s+plots",
            "rather than defaulting to bar and scatter plots, though bar and scatter plots are preferred",
        )
        self.assert_rejected_by("figure-representations-not-weakened")

    def test_figure_representations_duplicate_owner_without_examples_is_rejected(self):
        path = self.snapshot / SKILL / "SKILL.md"
        path.write_text(
            path.read_text()
            + "\nVary data representations across figures and panels rather than defaulting to "
            "bar and scatter plots; choose informative forms suited to the data.\n"
        )
        self.assert_rejected_by("figure-representations-owner")

    def test_figure_representations_paraphrase_is_accepted(self):
        self.replace_phrase(
            FIGURE,
            r"Vary\s+data\s+representations\s+across\s+figures\s+and\s+panels.*?mixed\s+with\s+plots\.",
            "Use diverse data representations across panels and figures; do not use only "
            "scatter and bar plots, picking forms that fit the data such as butterflies, "
            "volcanos, or genotype plots and combining diagrams with plots.",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cowrite_claim_removal(self):
        self.remove_phrase(COWRITE, r"Open the first outline.*?materially\s+limits\s+it\.")
        self.assert_rejected_by("cowrite-claim")

    def test_cowrite_writing_rules_link_removal(self):
        self.remove_phrase(COWRITE, r"\[references/writing\.md\]\(references/writing\.md\)")
        self.assert_rejected_by("writing-rules-use")

    def test_writing_precision_priority_removal(self):
        self.remove_phrase(WRITING, r"Precision\s+comes\s+before\s+variety")
        self.assert_rejected_by("writing-word-choice")

    def test_writing_precision_duplicate_owner(self):
        with (self.snapshot / REVISE).open("a") as handle:
            handle.write("\nPrecision takes precedence over variation.\n")
        self.assert_rejected_by("writing-word-choice-owner")

    def test_writing_mandatory_thesaurus_reintroduced(self):
        with (self.snapshot / WRITING).open("a") as handle:
            handle.write("\nConsult a thesaurus for every content word.\n")
        self.assert_rejected_by("writing-mandatory-thesaurus")

    def test_writing_figure_section_removal(self):
        self.remove_phrase(WRITING, r"- \*\*One figure, one section\.\*\*.*?already shown\.\n")
        self.assert_rejected_by("writing-rules")

    def test_writing_paragraph_shape_removal(self):
        self.remove_phrase(WRITING, r"- \*\*Thesis, evidence, conclusion\.\*\*.*?approach tests\.\n")
        self.assert_rejected_by("writing-rules")

    def test_writing_abstract_abbreviation_scope_removal(self):
        self.remove_phrase(WRITING, r"The abstract stands alone:.*?does\s+not\.")
        self.assert_rejected_by("writing-rules")

    def test_writing_legend_abbreviation_rule_removal(self):
        self.remove_phrase(WRITING, r"Figure\s+and\s+table\s+legends\s+may\s+use.*?redefining\s+them\.")
        self.assert_rejected_by("writing-rules")

    def test_writing_legends_standalone_reversion_is_rejected(self):
        self.replace_phrase(
            WRITING,
            r"The abstract stands alone:",
            "The abstract and each figure or table legend stand alone:",
        )
        self.assert_rejected_by("writing-legends-not-standalone")

    def test_writing_legends_ban_abbreviations_is_rejected(self):
        self.replace_phrase(
            WRITING,
            r"Figure\s+and\s+table\s+legends\s+may\s+use.*?redefining\s+them\.",
            "Do not use abbreviations in figure and table legends.",
        )
        self.assert_rejected_by("writing-legends-not-standalone")

    def test_writing_legends_redefine_requirement_is_rejected(self):
        self.replace_phrase(
            WRITING,
            r"may\s+use\s+abbreviations\s+already\s+defined\s+in\s+the\s+main\s+text\s+without\s+redefining\s+them",
            "must redefine abbreviations already defined in the main text",
        )
        self.assert_rejected_by("writing-legends-not-standalone")

    def test_writing_abbreviation_owner_duplicate_is_rejected(self):
        path = self.snapshot / COWRITE
        path.write_text(
            path.read_text()
            + "\nFigure and table legends may use abbreviations already defined in the main text without redefining them.\n"
        )
        self.assert_rejected_by("writing-abbreviation-owner")

    def test_writing_paraphrase_is_accepted(self):
        self.replace_phrase(
            WRITING,
            r"Present each main figure in one Results section",
            "Give every main figure to one Results section",
        )
        self.replace_phrase(WRITING, r"Report every outcome the Methods name", "Report each outcome named in the Methods")
        self.replace_phrase(
            WRITING,
            r"The abstract stands alone:.*?does\s+not\.",
            "An abstract stands alone, defining any abbreviation it uses again and adding none that it does not.",
        )
        self.replace_phrase(
            WRITING,
            r"Figure\s+and\s+table\s+legends\s+may\s+use.*?redefining\s+them\.",
            "Table and figure legends can reuse main-text abbreviations without defining them again.",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_cowrite_outcome_sweep_removal(self):
        self.remove_phrase(COWRITE, r"Flag\s+any\s+Methods\s+outcome\s+without\s+a\s+result\s+or\s+an\s+explanation\.")
        self.assert_rejected_by("writing-rules-use")

    def test_cowrite_writing_rules_only_for_paragraphs_is_rejected(self):
        self.replace_phrase(COWRITE, r"in outlines and paragraph\s+suggestions", "in paragraph suggestions")
        self.assert_rejected_by("writing-rules-use")

    def test_revise_new_analysis_reply_removal(self):
        self.remove_phrase(REVISE, r"- For a new analysis, check its result before drafting the reply\.\n")
        self.assert_rejected_by("revise-skill")

    def test_writing_abstract_rule_reversed_is_rejected(self):
        self.replace_phrase(WRITING, r"uses\s+again,\s+and\s+introduce\s+none\s+that\s+it\s+does\s+not", "never uses, and introduce none that it does")
        self.assert_rejected_by("writing-rules")

    def test_revise_comparison_without_the_clean_pdf_is_rejected(self):
        self.replace_phrase(REVISE, r"`main-as-submitted\.pdf`,\s+`main\.pdf`\s+and\s+`main-marked\.pdf`", "`main-as-submitted.pdf` and `main-marked.pdf`")
        self.assert_rejected_by("revise-skill")

    def test_revise_changed_files_may_not_go_to_the_journal(self):
        self.replace_phrase(REVISE, r"- The `\*-as-submitted\.pdf` files and `changed-files\.txt` are", "- The `*-as-submitted.pdf` files are")
        self.assert_rejected_by("revise-skill")

    def test_revise_internal_files_removal(self):
        self.remove_phrase(REVISE, r"- The `\*-as-submitted\.pdf` files.*?journal\.\n")
        self.assert_rejected_by("revise-skill")

    def test_revise_comparison_paraphrase_is_accepted(self):
        self.replace_phrase(
            REVISE,
            r"Compare\s+`main-as-submitted\.pdf`.*?the bibliography\.",
            "Compare the as-submitted, clean and marked PDFs at every scientific change and "
            "report to the user whatever the marked copy leaves out.",
        )
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_writing_outcomes_removal(self):
        self.remove_phrase(WRITING, r"- \*\*Outcomes\.\*\*.*?and why\.\n")
        self.assert_rejected_by("writing-rules")

    def test_writing_callouts_removal(self):
        self.remove_phrase(WRITING, r"- \*\*Callouts\.\*\*.*?in the\s+text\.\n")
        self.assert_rejected_by("writing-rules")

    def test_revise_submission_confirmation_removal(self):
        self.remove_phrase(REVISE, r"have the user confirm which version was\s+submitted")
        self.assert_rejected_by("revise-skill")

    def test_revise_stop_and_wait_removal(self):
        self.remove_phrase(REVISE, r"Stay on the comment until the user accepts it or\s+moves\s+on\.")
        self.assert_rejected_by("revise-skill")

    def test_revise_turn_taking_paraphrase_is_accepted(self):
        path = self.snapshot / REVISE
        source = path.read_text()
        self.assertIn("Take one comment per turn", source)
        path.write_text(source.replace("Take one comment per turn", "Handle a single comment each turn"))
        result = self.run_checker()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_revise_changed_files_check_removal(self):
        self.remove_phrase(REVISE, r"- Read `changed-files\.txt`.*?of\s+the\s+manuscript\.\n")
        self.assert_rejected_by("revise-skill")

    def test_revise_full_path_limit_removal(self):
        self.remove_phrase(REVISE, r"A file that the\s+manuscript\s+reads by its full path.*?also for\s+`main-as-submitted\.pdf`\.")
        self.assert_rejected_by("revise-skill")

    def test_revise_three_pdf_comparison_removal(self):
        self.remove_phrase(REVISE, r"Compare\s+`main-as-submitted\.pdf`.*?the bibliography\.")
        self.assert_rejected_by("revise-skill")

    def test_revise_all_comments_in_one_turn_is_rejected(self):
        path = self.snapshot / REVISE
        source = path.read_text()
        self.assertIn("Take one comment per turn", source)
        path.write_text(source.replace("Take one comment per turn", "Resolve every comment in one turn"))
        self.assert_rejected_by("revise-skill")

    def test_revise_quote_from_manuscript_removal(self):
        self.remove_phrase(REVISE, r"copy any quoted passage from the\s+current\s+manuscript")
        self.assert_rejected_by("revise-skill")

    def test_revise_requote_after_edits_removal(self):
        self.remove_phrase(REVISE, r"After all edits, check each reviewer comment.*?current\s+manuscript\.")
        self.assert_rejected_by("revise-skill")


if __name__ == "__main__":
    unittest.main(verbosity=2)
