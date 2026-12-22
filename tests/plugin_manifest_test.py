#!/usr/bin/env python3
"""Check the plugin and marketplace manifests that Claude Code and Codex install from.

These checks pin the layout both hosts read. They do not install the plugin; a real host
install and smoke test remain separate manual checks.
"""

import json
from pathlib import Path
import subprocess
import unittest


SOURCE = Path(__file__).resolve().parents[1]
NAME = "paper-pipeline"
SKILL = "reproducible-analysis"


def load(relative_path):
    return json.loads((SOURCE / relative_path).read_text())


class PluginManifests(unittest.TestCase):
    def test_marketplace_lists_this_repository_as_its_plugin(self):
        marketplace = load(".claude-plugin/marketplace.json")
        self.assertEqual(marketplace["name"], NAME)
        self.assertTrue(marketplace["owner"]["name"])
        entries = marketplace["plugins"]
        self.assertEqual([entry["name"] for entry in entries], [NAME])
        # Both hosts resolve "./" to the marketplace root, so the repository is its own plugin.
        self.assertEqual(entries[0]["source"], "./")

    def test_plugin_manifest_names_the_plugin(self):
        self.assertEqual(load(".claude-plugin/plugin.json")["name"], NAME)

    def test_installs_track_commits(self):
        # A version pins installs until it changes; without one, updates follow new commits.
        self.assertNotIn("version", load(".claude-plugin/plugin.json"))
        for entry in load(".claude-plugin/marketplace.json")["plugins"]:
            self.assertNotIn("version", entry)

    def test_skill_and_profile_sit_where_both_hosts_load_them(self):
        skill = SOURCE / "skills" / SKILL / "SKILL.md"
        self.assertTrue(skill.read_text().startswith(f"---\nname: {SKILL}\n"))
        self.assertTrue((SOURCE / "skills" / SKILL / "references" / "prerequisites.md").is_file())
        self.assertTrue((SOURCE / "agents" / "research-code-simplifier.md").is_file())
        # Codex loads plugin skills only from skills/; a root copy would be a second, stale source.
        self.assertFalse((SOURCE / "SKILL.md").exists())
        self.assertFalse((SOURCE / "references").exists())

    def test_setup_and_scratch_skills_ship_in_the_same_plugin(self):
        for name in ("research-setup", "scratch-analysis"):
            skill = (SOURCE / "skills" / name / "SKILL.md").read_text()
            self.assertTrue(skill.startswith(f"---\nname: {name}\n"))
            # These bundle nothing: reproducible-analysis owns the references.
            self.assertEqual([path.name for path in (SOURCE / "skills" / name).iterdir()], ["SKILL.md"])

    def test_retired_skills_do_not_ship(self):
        # A folder left behind would still load as a second skill for the same work.
        for name in ("research-standard", "research-explore", "research-promote"):
            self.assertFalse((SOURCE / "skills" / name).exists(), name)

    def test_schematic_skill_ships_in_the_same_plugin(self):
        directory = SOURCE / "skills" / "nature-schematic"
        skill = (directory / "SKILL.md").read_text()
        self.assertTrue(skill.startswith("---\nname: nature-schematic\n"))
        for reference in ("style.md", "reviewer.md"):
            self.assertTrue((directory / "references" / reference).is_file())
            self.assertIn(f"references/{reference}", skill)
        # Host rendering of the PNGs is a manual check.
        examples = sorted((directory / "assets" / "examples").glob("*.png"))
        self.assertEqual(len(examples), 6)
        for example in examples:
            self.assertEqual(example.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")

    def test_manuscript_skill_ships_in_the_same_plugin(self):
        directory = SOURCE / "skills" / "cowrite-manuscript"
        skill = (directory / "SKILL.md").read_text()
        self.assertTrue(skill.startswith("---\nname: cowrite-manuscript\n"))
        build = directory / "assets" / "build.sh"
        self.assertTrue(build.read_text().startswith("#!/bin/sh\n"))
        self.assertIn("assets/build.sh", skill)
        self.assertTrue((directory / "references" / "writing.md").is_file())
        self.assertIn("references/writing.md", skill)

    def test_revision_skill_ships_in_the_same_plugin(self):
        directory = SOURCE / "skills" / "revise-manuscript"
        skill = (directory / "SKILL.md").read_text()
        self.assertTrue(skill.startswith("---\nname: revise-manuscript\n"))
        script = directory / "assets" / "marked-copy.sh"
        self.assertTrue(script.read_text().startswith("#!/bin/sh\n"))
        self.assertIn("assets/marked-copy.sh", skill)
        # Syntax only: a real build needs latexdiff and a TeX engine and stays a manual check.
        subprocess.run(["/bin/sh", "-n", str(script)], check=True)

    def test_council_skill_ships_in_the_same_plugin(self):
        skill = (SOURCE / "skills" / "council" / "SKILL.md").read_text()
        self.assertTrue(skill.startswith("---\nname: council\n"))
        # Members run through the host's delegation tool; a live panel is a manual host check.

    def test_viva_skill_ships_in_the_same_plugin(self):
        skill = (SOURCE / "skills" / "viva-me" / "SKILL.md").read_text()
        self.assertTrue(skill.startswith("---\nname: viva-me\n"))
        # The skill is one file: it bundles no script and writes nothing in a target.
        names = [path.name for path in (SOURCE / "skills" / "viva-me").iterdir()]
        self.assertEqual([name for name in names if not name.startswith(".")], ["SKILL.md"])

    def test_figure_skill_ships_in_the_same_plugin(self):
        directory = SOURCE / "skills" / "multipanel-figure"
        skill = (directory / "SKILL.md").read_text()
        self.assertTrue(skill.startswith("---\nname: multipanel-figure\n"))
        self.assertTrue((directory / "references" / "style.md").is_file())
        self.assertIn("references/style.md", skill)
        script = directory / "scripts" / "layout_check.py"
        self.assertIn("scripts/layout_check.py", skill)
        # Syntax only here; tests/layout_check_test.py runs it where numpy and Pillow exist.
        compile(script.read_text(), str(script), "exec")

    def test_figure_exemplars_ship_with_the_skill(self):
        directory = SOURCE / "skills" / "multipanel-figure" / "assets" / "figure-exemplars"
        names = sorted(path.name for path in directory.glob("*.webp"))
        self.assertEqual(names, sorted(f"fig{number}.webp" for number in range(1, 16)))
        for name in names:
            # Check WebP signatures; image decoding and host rendering are verified separately.
            header = (directory / name).read_bytes()[:12]
            self.assertEqual((header[:4], header[8:]), (b"RIFF", b"WEBP"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
