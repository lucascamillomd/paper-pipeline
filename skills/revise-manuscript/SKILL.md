---
name: revise-manuscript
description:
  Use when the user is working through reviewer or coauthor comments on a LaTeX manuscript,
  including edits, replies or a marked copy, such as "the reviews are in" or "help me with the
  response letter". Takes one comment at a time with the user in `docs/manuscript/`. Not for writing
  a new manuscript.
---

# Revise a manuscript

The user is the author. Take one comment at a time with them.

[`cowrite-manuscript`](../cowrite-manuscript/SKILL.md) owns the `docs/manuscript/` layout, the rules
for numbers, references and author details, and the
[writing rules](../cowrite-manuscript/references/writing.md). Apply its rules for facts to every
scientific statement in a reply, and the writing rules to manuscript prose. In a repository that
follows the paper-pipeline standard, a new analysis, claim or figure goes through
`reproducible-analysis` first, and a result under `results/exploratory/` is promoted there before a
reply or the manuscript relies on it.

## Start

Ask for the reviewer comments, and have the user confirm which version was submitted, as a commit or
a directory of the submitted sources. Without one, continue the revision and report the marked copy
as blocked.

Read the journal's current instructions for a revised submission. A requirement you could not read
is unverified. Say so.

## Plan

Show each comment word for word, with its reviewer and comment number, and propose one line for it:
an edit and where, a new analysis, or a reply without an edit. Write the comments into
`response.tex` once the user approves the plan, and edit nothing before that.

## Layout

After the plan is approved, add what is missing under `docs/manuscript/` and leave existing files
alone.

```text
docs/manuscript/
├── response.tex                 the comments and the replies; compiles on its own
├── marked-copy.sh               copy of this skill's assets/marked-copy.sh
└── revision-<date>-<time>/      output of one run of the script
```

## Replies

Take one comment per turn, in the approved order. Read the files again first, because the user edits
them too.

- For an edit, change the manuscript, then write the reply. Give the location of the change, and
  copy any quoted passage from the current manuscript.
- For a new analysis, check its result before drafting the reply.
- For a reply without an edit, explain why the manuscript stands.

Show the reply, then stop. Stay on the comment until the user accepts it or moves on.

## Checks

Before you call the revision done:

- Check that every comment has a reply.
- After all edits, check each reviewer comment against the original and each quoted passage against
  the current manuscript.
- Run `./marked-copy.sh` with the submitted commit or directory to build `revision-<date>-<time>/`.
  A file that the manuscript reads by its full path is read as it is now, also for
  `main-as-submitted.pdf`.
- The script does not check the marked copy, and `latexdiff` marks text only. Compare
  `main-as-submitted.pdf`, `main.pdf` and `main-marked.pdf` at each scientific change, and the PDFs
  of a supplement that both versions have, and tell the user what the marked copy does not show,
  such as a change in the preamble, a macro, a figure, a file of data or the bibliography.
- Read `changed-files.txt` in that folder, and check by hand every changed file that is not text of
  the manuscript.
- The `*-as-submitted.pdf` files and `changed-files.txt` are for these checks and do not go to the
  journal.
- Run the checks of `cowrite-manuscript`.

List every to-do left. If `latexdiff` or the TeX engine is missing, or the script cannot build the
marked copy, show the user the error and report the marked copy as not built.
