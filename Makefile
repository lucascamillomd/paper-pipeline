.DEFAULT_GOAL := help
.PHONY: format format-check help test

PYTHON ?= python3
PRETTIER = npx --yes prettier@3.9.6
SKILL_DIR = skills/research-standard
SCHEMATIC_DIR = skills/nature-schematic
COWRITE_DIR = skills/cowrite-manuscript
REVISE_DIR = skills/revise-manuscript
COUNCIL_DIR = skills/council
FIGURE_DIR = skills/multipanel-figure
VIVA_DIR = skills/viva-me
ENTRY_SKILLS = skills/research-setup/SKILL.md skills/research-explore/SKILL.md \
	skills/research-promote/SKILL.md
MARKDOWN = AGENTS.md README.md $(SKILL_DIR)/SKILL.md $(SKILL_DIR)/references/*.md \
	$(SCHEMATIC_DIR)/SKILL.md $(SCHEMATIC_DIR)/references/*.md $(COWRITE_DIR)/SKILL.md \
	$(COWRITE_DIR)/references/*.md $(REVISE_DIR)/SKILL.md $(COUNCIL_DIR)/SKILL.md \
	$(FIGURE_DIR)/SKILL.md $(FIGURE_DIR)/references/*.md $(VIVA_DIR)/SKILL.md $(ENTRY_SKILLS) \
	agents/*.md \
	tests/*.md

help: ## Show this help
	@grep -E '^[a-z-]+:.*##' Makefile | awk -F':.*## ' '{printf "%-8s %s\n", $$1, $$2}'

format: ## Wrap Markdown files
	$(PRETTIER) --write --prose-wrap always --print-width 100 $(MARKDOWN)

format-check: ## Check Markdown formatting without edits
	$(PRETTIER) --check --prose-wrap always --print-width 100 $(MARKDOWN)

test: ## Run documentation-contract tests
	bash tests/consistency_test.sh
	$(PYTHON) tests/consistency_mutations_test.py
	$(PYTHON) tests/simplifier_examples_test.py
	$(PYTHON) tests/plugin_manifest_test.py
	$(PYTHON) tests/marked_copy_test.py
	$(PYTHON) tests/layout_check_test.py
	$(PYTHON) -B tests/behavioral_fixture_test.py
