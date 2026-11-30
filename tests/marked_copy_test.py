#!/usr/bin/env python3
"""Run revise-manuscript's marked-copy.sh in disposable repositories with stub tools.

The stubs stand in for latexdiff and the TeX engine, so these tests check which sources the script
compares, what it publishes and what it leaves alone. The script does not check the marked copy,
and neither do these tests. The RealTools cases need latexdiff and Tectonic, and run only with
MARKED_COPY_REAL_TOOLS=1.
"""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SOURCE = Path(__file__).resolve().parents[1]
SCRIPT = SOURCE / "skills" / "revise-manuscript" / "assets" / "marked-copy.sh"
OPTIONS = "--flatten--append-textcmd=resizebox,scalebox,rotatebox"
UTILITIES = (
    "sh", "git", "tar", "cp", "rm", "mkdir", "mktemp", "dirname", "basename", "cat", "grep", "sed",
    "date", "perl", "chmod", "find", "readlink",
)
LATEXDIFF = r"""#!/bin/sh
# Stub: record the options and both files, then pass the current file on as the marked copy, with
# a line that tells the stub engine it is marked.
# printf, because echo would read the backslashes of LaTeX commands as escapes.
options=
while [ $# -gt 2 ]; do
  options="$options$1"
  shift
done
printf 'options=%s\nsubmitted=%s\ncurrent=%s\n' "$options" "$(cat "$1")" "$(cat "$2")" >> "$STUB_LOG"
cat "$2"
echo '%DIF marked by the stub'
"""
ENGINE = r"""#!/bin/sh
# Stub: write a placeholder PDF where Tectonic would, fail for the file in STUB_FAIL, or write an
# empty PDF for the file in STUB_EMPTY. The PDF names its file and the folder it was typeset in,
# and says whether the source is a marked copy.
while [ $# -gt 1 ]; do
  [ "$1" = --outdir ] && directory=$2
  shift
done
name=$(basename "$1" .tex)
[ "$name" = "${STUB_FAIL:-}" ] && exit 1
if [ "$name" = "${STUB_EMPTY:-}" ]; then
  : > "$directory/$name.pdf"
  exit 0
fi
{
  printf 'pdf of %s in %s\n' "$name" "$(basename "$PWD")"
  if grep -q '^%DIF marked by the stub' "$1"; then
    echo marked
  fi
} > "$directory/$name.pdf"
"""


class MarkedCopy(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="rrs-marked-copy-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "repository"
        self.manuscript = self.root / "docs" / "manuscript"
        self.manuscript.mkdir(parents=True)
        # Only these tools are reachable, so a latexdiff installed on the host cannot answer.
        self.tools = Path(temporary.name) / "tools"
        self.tools.mkdir()
        for name in UTILITIES:
            (self.tools / name).symlink_to(shutil.which(name))
        for name, body in (("latexdiff", LATEXDIFF), ("tectonic", ENGINE)):
            (self.tools / name).write_text(body)
            (self.tools / name).chmod(0o755)
        self.log = Path(temporary.name) / "latexdiff-calls.txt"
        self.environment = {"PATH": str(self.tools), "STUB_LOG": str(self.log), "HOME": temporary.name}
        shutil.copy(SCRIPT, self.manuscript / "marked-copy.sh")

    def git(self, *arguments):
        identity = ["-c", "user.name=Fixture", "-c", "user.email=fixture@example.org"]
        subprocess.run(["git", *identity, *arguments], cwd=self.root, check=True, capture_output=True)

    def submit(self, supplement=False):
        (self.manuscript / "main.tex").write_text("submitted wording\n")
        if supplement:
            (self.manuscript / "supplementary.tex").write_text("submitted supplement\n")
        self.git("init", "-q", "-b", "main")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "Submitted")
        self.git("tag", "submitted-v1")
        self.revise()

    def revise(self):
        (self.manuscript / "main.tex").write_text("revised wording\n")
        (self.manuscript / "response.tex").write_text("replies\n")

    def run_script(self, *arguments, cwd=None, **extra):
        return subprocess.run(
            [str(self.tools / "sh"), str(self.manuscript / "marked-copy.sh"), *arguments],
            cwd=cwd or self.manuscript,
            env={**self.environment, **extra},
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

    def revisions(self):
        return sorted(path for path in self.manuscript.glob("revision-*") if path.is_dir())

    def pdfs(self, folder=None):
        if folder is None:
            (folder,) = self.revisions()
        return {path.name: path.read_text() for path in sorted(folder.glob("*.pdf"))}

    def sources(self):
        return sorted(path.name for path in self.manuscript.iterdir())

    def test_marks_the_current_sources_against_the_submitted_commit(self):
        self.submit()
        before = self.sources()
        result = self.run_script("submitted-v1", cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.log.read_text().splitlines(),
            [f"options={OPTIONS}", "submitted=submitted wording", "current=revised wording"],
        )
        # Each PDF is typeset from its own version, and the marked copy from the marked source.
        self.assertEqual(
            self.pdfs(),
            {
                "main-as-submitted.pdf": "pdf of main in submitted\n",
                "main-marked.pdf": "pdf of main-marked in current\nmarked\n",
                "main.pdf": "pdf of main in current\n",
                "response.pdf": "pdf of response in current\n",
            },
        )
        # Everything is built in a private directory, so only the revision folder is new.
        (folder,) = self.revisions()
        self.assertEqual(self.sources(), sorted([*before, folder.name]))
        self.assertIn(folder.name, result.stdout)

    def test_marks_a_supplement_that_was_submitted(self):
        self.submit(supplement=True)
        (self.manuscript / "supplementary.tex").write_text("revised supplement\n")
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("submitted=submitted supplement\ncurrent=revised supplement", self.log.read_text())
        pdfs = self.pdfs()
        self.assertEqual(pdfs["supplementary.pdf"], "pdf of supplementary in current\n")
        self.assertEqual(pdfs["supplementary-as-submitted.pdf"], "pdf of supplementary in submitted\n")
        self.assertEqual(pdfs["supplementary-marked.pdf"], "pdf of supplementary-marked in current\nmarked\n")

    def test_each_run_gets_its_own_folder_and_touches_no_other(self):
        self.submit()
        (self.manuscript / "supplementary.tex").write_text("new supplement\n")
        (self.manuscript / "revision").write_text("a note the user keeps\n")
        for _ in range(2):
            result = self.run_script("submitted-v1")
            self.assertEqual(result.returncode, 0, result.stderr)
        first, second = self.revisions()
        for folder in (first, second):
            # The supplement is new, so it has a clean PDF and no marked copy.
            self.assertEqual(
                sorted(self.pdfs(folder)),
                ["main-as-submitted.pdf", "main-marked.pdf", "main.pdf", "response.pdf", "supplementary.pdf"],
            )
        self.assertEqual((self.manuscript / "revision").read_text(), "a note the user keeps\n")

    def test_lists_the_files_that_changed_since_submission(self):
        (self.manuscript / "preamble.tex").write_text("submitted macros\n")
        (self.manuscript / "dropped.tex").write_text("dropped section\n")
        (self.manuscript / "tables").write_text("one table\n")
        self.submit()
        (self.manuscript / "tables").unlink()
        (self.manuscript / "tables").mkdir()
        (self.manuscript / "tables" / "one.tex").write_text("one table\n")
        (self.manuscript / "preamble.tex").write_text("revised macros\n")
        (self.manuscript / "dropped.tex").unlink()
        (self.manuscript / "added.tex").write_text("added section\n")
        (self.manuscript / "figures" / "new").mkdir(parents=True)
        (self.manuscript / "figures" / "new" / "plot.pdf").write_text("plot\n")
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        (folder,) = self.revisions()
        changed = (folder / "changed-files.txt").read_text()
        # Each file is listed as changed, deleted or added, also where a folder took the place of
        # a file.
        for line in (
            "M\tsubmitted/preamble.tex",
            "D\tsubmitted/dropped.tex",
            "A\tcurrent/added.tex",
            "A\tcurrent/figures/new/plot.pdf",
            "D\tsubmitted/tables",
            "A\tcurrent/tables/one.tex",
        ):
            self.assertIn(line, changed.splitlines())
        self.assertNotIn("marked-copy.", changed.replace("marked-copy.sh", ""))

    def test_the_snapshot_leaves_out_what_is_no_source(self):
        self.submit()
        for name in ("main.aux", "main.log", "main.pdf"):
            (self.manuscript / name).write_text("from an earlier build\n")
        earlier = self.manuscript / "revision-20260101-000000"
        earlier.mkdir()
        (earlier / "main.pdf").write_text("previous round\n")
        other = self.manuscript / ".marked-copy.other"
        other.mkdir()
        (other / "main.tex").write_text("half-built\n")
        (self.manuscript / "bundle").mkdir()
        (self.manuscript / "bundle" / "TODO.md").write_text("notes\n")
        (self.manuscript / "figures").mkdir()
        (self.manuscript / "parts" / "bundle").mkdir(parents=True)
        for name in ("figures/main.pdf", "figures/response.pdf", "figures/fit.log", "parts/bundle/table.tex"):
            (self.manuscript / name).write_text("a source\n")
        # A source may be named like the folder of a run.
        (self.manuscript / "revision-results.tex").write_text("new results\n")
        figures = self.manuscript / "revision-20260101-000000-figures"
        figures.mkdir()
        (figures / "plot.pdf").write_text("plot\n")
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        new = [folder for folder in self.revisions() if folder not in (earlier, figures)]
        changed = (new[0] / "changed-files.txt").read_text()
        beside = ("main.aux", "main.log", "main.pdf", "revision-20260101-000000/", ".marked-copy", "bundle/")
        for line in changed.splitlines():
            self.assertFalse(line.split("\t")[1].startswith(tuple(f"current/{name}" for name in beside)), line)
        self.assertIn("revision-results.tex", changed)
        self.assertIn("revision-20260101-000000-figures/plot.pdf", changed)
        # Only what stands beside main.tex is left out: the same names deeper down are sources.
        for name in ("figures/main.pdf", "figures/response.pdf", "figures/fit.log", "parts/bundle/table.tex"):
            self.assertIn(f"A\tcurrent/{name}", changed.splitlines())
        self.assertEqual((earlier / "main.pdf").read_text(), "previous round\n")
        self.assertEqual((other / "main.tex").read_text(), "half-built\n")

    @unittest.skipIf(os.geteuid() == 0, "root reads every file")
    def test_fails_when_a_source_cannot_be_read(self):
        self.submit()
        unreadable = self.manuscript / "notes.txt"
        unreadable.write_text("private\n")
        unreadable.chmod(0)
        self.addCleanup(unreadable.chmod, 0o600)
        result = self.run_script("submitted-v1")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.revisions(), [])

    def test_accepts_a_directory_named_from_where_the_user_stands(self):
        archive = self.root / "submitted"
        archive.mkdir()
        (archive / "main.tex").write_text("archived wording\n")
        # A read-only archive is no obstacle, and it stays as it was.
        (archive / "main.tex").chmod(0o444)
        archive.chmod(0o555)
        self.addCleanup(archive.chmod, 0o755)
        self.revise()
        result = self.run_script("submitted", cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("submitted=archived wording", self.log.read_text())
        self.assertEqual((archive / "main.tex").read_text(), "archived wording\n")
        self.assertEqual(sorted(path.name for path in archive.iterdir()), ["main.tex"])

    def test_a_submitted_directory_is_copied_with_what_its_links_lead_to(self):
        archive = self.root / "archive"
        (archive / "submitted").mkdir(parents=True)
        (archive / "current").mkdir()
        (archive / "submitted" / "main.tex").write_text("archived wording\n")
        (archive / "current" / "part.tex").write_text("archived part\n")
        # In the private copy this link would lead to the revised sources.
        (archive / "submitted" / "part.tex").symlink_to("../current/part.tex")
        # Build files count in neither version.
        (archive / "submitted" / "main.log").write_text("from a build\n")
        self.revise()
        (self.manuscript / "part.tex").write_text("revised part\n")
        (self.manuscript / "main.log").write_text("from a build\n")
        result = self.run_script(str(archive / "submitted"))
        self.assertEqual(result.returncode, 0, result.stderr)
        (folder,) = self.revisions()
        changed = (folder / "changed-files.txt").read_text()
        self.assertIn("part.tex", changed)
        self.assertNotIn("main.log", changed)

    def test_stops_at_a_submitted_link_that_leads_nowhere_or_out_of_the_commit(self):
        archive = self.root / "archive"
        archive.mkdir()
        (archive / "main.tex").write_text("archived wording\n")
        # In the private copy this link would lead to the revised sources.
        (archive / "part.tex").symlink_to("../current/part.tex")
        self.revise()
        (self.manuscript / "part.tex").write_text("revised part\n")
        result = self.run_script(str(archive))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("part.tex", result.stderr)
        self.assertEqual(self.revisions(), [])
        # A link in a commit by its full path would lead to the file as it is now.
        shared = self.root / "docs" / "shared"
        shared.mkdir()
        (shared / "n.tex").write_text("40 patients\n")
        (self.manuscript / "participants.tex").symlink_to(shared / "n.tex")
        (self.manuscript / "part.tex").unlink()
        self.submit()
        (shared / "n.tex").write_text("45 patients\n")
        result = self.run_script("submitted-v1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("participants.tex", result.stderr)
        self.assertEqual(self.revisions(), [])

    def test_a_name_with_two_dots_is_no_way_out_of_the_manuscript(self):
        (self.manuscript / "fig..1.tex").write_text("panel\n")
        (self.manuscript / "panel.tex").symlink_to("fig..1.tex")
        self.submit()
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_stops_at_a_current_link_that_leads_nowhere(self):
        self.submit()
        (self.manuscript / "part.tex").symlink_to("gone.tex")
        result = self.run_script("submitted-v1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("part.tex", result.stderr)
        self.assertEqual(self.revisions(), [])

    def test_a_link_of_the_commit_may_climb_inside_the_manuscript(self):
        (self.manuscript / "parts").mkdir()
        (self.manuscript / "common.tex").write_text("shared text\n")
        (self.manuscript / "parts" / "panel.tex").symlink_to("../common.tex")
        self.submit()
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_an_archive_deeper_down_leaves_sources_of_the_same_name_alone(self):
        archive = self.manuscript / "versions" / "Submitted [v1]"
        archive.mkdir(parents=True)
        (archive / "main.tex").write_text("archived wording\n")
        namesake = self.manuscript / "tables" / "versions" / "Submitted [v1]"
        namesake.mkdir(parents=True)
        (namesake / "valid.tex").write_text("a source\n")
        self.revise()
        result = self.run_script("versions/Submitted [v1]")
        self.assertEqual(result.returncode, 0, result.stderr)
        (folder,) = self.revisions()
        changed = (folder / "changed-files.txt").read_text().splitlines()
        self.assertIn("A\tcurrent/tables/versions/Submitted [v1]/valid.tex", changed)

    def test_stops_at_a_link_of_the_commit_that_leaves_the_manuscript(self):
        shared = self.root / "docs" / "shared"
        shared.mkdir()
        (shared / "n.tex").write_text("40 patients\n")
        # The commit holds this directory only, so what the link led to is not in it.
        (self.manuscript / "participants.tex").symlink_to("../shared/n.tex")
        self.submit()
        result = self.run_script("submitted-v1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("participants.tex", result.stderr)
        self.assertEqual(self.revisions(), [])

    def test_an_archive_beside_the_sources_is_no_source(self):
        # Its name holds characters that tar reads as a pattern, and it is a checkout.
        archive = self.manuscript / "Submitted [v1]"
        (archive / ".git").mkdir(parents=True)
        (archive / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
        (archive / "main.tex").write_text("archived wording\n")
        (archive / "old.tex").write_text("old section\n")
        self.revise()
        result = self.run_script("Submitted [v1]")
        self.assertEqual(result.returncode, 0, result.stderr)
        (folder,) = self.revisions()
        changed = (folder / "changed-files.txt").read_text().splitlines()
        self.assertIn("D\tsubmitted/old.tex", changed)
        self.assertEqual([line for line in changed if "Submitted" in line or ".git" in line], [])

    def test_a_commit_is_read_with_what_its_links_lead_to(self):
        (self.manuscript / "parts").mkdir()
        (self.manuscript / "parts" / "n.tex").write_text("40 patients\n")
        (self.manuscript / "participants.tex").symlink_to("parts/n.tex")
        self.submit()
        (self.manuscript / "parts" / "n.tex").write_text("45 patients\n")
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        (folder,) = self.revisions()
        # The link leads to the file of the commit and, in the current sources, to the file as
        # it is now.
        changed = (folder / "changed-files.txt").read_text().splitlines()
        self.assertIn("M\tsubmitted/participants.tex", changed)

    def test_a_commit_is_not_shadowed_by_a_directory_beside_the_script(self):
        self.submit()
        self.git("tag", "submitted")
        decoy = self.manuscript / "submitted"
        decoy.mkdir()
        (decoy / "main.tex").write_text("unrelated wording\n")
        result = self.run_script("submitted", cwd=self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("submitted=submitted wording", self.log.read_text())

    def test_rejects_the_manuscript_directory_as_the_submitted_sources(self):
        self.submit()
        for argument in (".", str(self.root)):
            result = self.run_script(argument)
            self.assertNotEqual(result.returncode, 0, argument)
            self.assertIn("submitted sources", result.stderr)
        self.assertEqual(self.revisions(), [])

    def test_leaves_files_the_user_keeps_beside_the_sources(self):
        self.submit()
        (self.manuscript / "main-marked.tex").write_text("hand-edited\n")
        (self.manuscript / "main-marked.tex").chmod(0o444)
        target = self.root / "kept.pdf"
        target.write_text("kept\n")
        (self.manuscript / "bundle").mkdir()
        (self.manuscript / "bundle" / "main.pdf").symlink_to(target)
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.manuscript / "main-marked.tex").read_text(), "hand-edited\n")
        self.assertEqual(target.read_text(), "kept\n")

    def test_a_failed_build_makes_no_folder_and_leaves_nothing(self):
        self.submit()
        earlier = self.manuscript / "revision-20260101-000000"
        earlier.mkdir()
        (earlier / "main.pdf").write_text("previous round\n")
        before = self.sources()
        for failing in ("main", "main-marked", "response"):
            result = self.run_script("submitted-v1", STUB_FAIL=failing)
            self.assertNotEqual(result.returncode, 0, failing)
            self.assertEqual(self.sources(), before)
        # An engine that leaves an empty PDF has failed too.
        result = self.run_script("submitted-v1", STUB_EMPTY="main-marked")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.sources(), before)
        self.assertEqual((earlier / "main.pdf").read_text(), "previous round\n")

    def test_a_failed_start_leaves_nothing(self):
        self.submit()
        before = self.sources()
        (self.tools / "mktemp").unlink()
        (self.tools / "mktemp").write_text("#!/bin/sh\nexit 1\n")
        (self.tools / "mktemp").chmod(0o755)
        result = self.run_script("submitted-v1")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.sources(), before)

    def publishing(self, body):
        """Put a script in the way of the perl call that publishes the folder."""
        real = shutil.which("perl")
        (self.tools / "perl").unlink()
        (self.tools / "perl").write_text(
            f"#!/bin/sh\nif [ \"$1\" = -e ]; then\n{body}\nfi\nexec {real} \"$@\"\n"
        )
        (self.tools / "perl").chmod(0o755)

    def test_the_folder_appears_whole(self):
        self.submit()
        seen = self.root.parent / "seen-before-it-was-whole"
        # Note it when the folder already stands at the moment the finished one is renamed to it,
        # and signal the script at that moment.
        self.publishing(f'[ ! -e "$4" ] || : > "{seen}"\nkill -TERM "$PPID"')
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(self.pdfs()), 4)
        self.assertFalse(seen.exists())

    def test_a_failed_publication_leaves_no_folder(self):
        self.submit()
        before = self.sources()
        self.publishing("exit 1")
        result = self.run_script("submitted-v1")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.sources(), before)

    def test_fails_when_the_submitted_version_has_no_manuscript(self):
        self.git("init", "-q", "-b", "main")
        self.git("commit", "-q", "--allow-empty", "-m", "Empty")
        self.git("tag", "before-manuscript")
        self.revise()
        result = self.run_script("before-manuscript")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("main.tex", result.stderr)
        self.assertEqual(self.revisions(), [])

    def test_requires_the_response(self):
        self.submit()
        (self.manuscript / "response.tex").unlink()
        result = self.run_script("submitted-v1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("response.tex", result.stderr)
        self.assertEqual(self.revisions(), [])

    def test_uses_latexmk_where_tectonic_is_missing(self):
        self.submit()
        (self.tools / "tectonic").unlink()
        # Stub: write a placeholder PDF into the folder latexmk is given.
        (self.tools / "latexmk").write_text(
            "#!/bin/sh\nfor argument in \"$@\"; do\n"
            "  case $argument in -outdir=*) directory=${argument#-outdir=} ;; esac\n"
            "  file=$argument\ndone\n"
            "printf 'pdf of %s by latexmk\\n' \"$(basename \"$file\" .tex)\" "
            "> \"$directory/$(basename \"$file\" .tex).pdf\"\n"
        )
        (self.tools / "latexmk").chmod(0o755)
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.pdfs()["main-marked.pdf"], "pdf of main-marked by latexmk\n")
        self.assertEqual(len(self.pdfs()), 4)

    def test_fails_without_latexdiff(self):
        self.submit()
        (self.tools / "latexdiff").unlink()
        result = self.run_script("submitted-v1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Install latexdiff", result.stderr)

    def test_requires_the_submitted_version(self):
        self.submit()
        result = self.run_script()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage", result.stderr)


REAL = os.environ.get("MARKED_COPY_REAL_TOOLS") == "1" and all(
    shutil.which(tool) for tool in ("latexdiff", "tectonic")
)
DOCUMENT = "\\documentclass{article}\n\\begin{document}\nBODY\n\\end{document}\n"


@unittest.skipUnless(REAL, "set MARKED_COPY_REAL_TOOLS=1 with latexdiff and Tectonic installed")
class RealTools(unittest.TestCase):
    """The script with latexdiff and Tectonic themselves, on one small revision."""

    def test_builds_a_revision_whose_change_is_in_a_file_of_its_own(self):
        try:
            from pypdf import PdfReader
        except ImportError:
            self.skipTest("reading the text of a PDF needs pypdf")
        temporary = tempfile.TemporaryDirectory(prefix="rrs-marked-copy-real-")
        self.addCleanup(temporary.cleanup)
        manuscript = Path(temporary.name) / "manuscript"
        (manuscript / "submitted").mkdir(parents=True)
        for folder, dose in ((manuscript / "submitted", "40"), (manuscript, "45")):
            (folder / "main.tex").write_text(DOCUMENT.replace("BODY", "Methods.\n\\input{part}"))
            (folder / "part.tex").write_text(f"The dose was {dose} mg.\n")
        (manuscript / "response.tex").write_text(DOCUMENT.replace("BODY", "Reply."))
        shutil.copy(SCRIPT, manuscript / "marked-copy.sh")
        result = subprocess.run(
            ["sh", "marked-copy.sh", "submitted"],
            cwd=manuscript,
            capture_output=True,
            text=True,
            check=False,
            timeout=600,
        )
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])
        (folder,) = manuscript.glob("revision-*")
        shown = {
            path.name: " ".join(page.extract_text() for page in PdfReader(path).pages)
            for path in folder.glob("*.pdf")
        }
        self.assertIn("40", shown["main-as-submitted.pdf"])
        self.assertNotIn("45", shown["main-as-submitted.pdf"])
        self.assertIn("45", shown["main.pdf"])
        self.assertNotIn("40", shown["main.pdf"])
        # The marked copy shows the old and the new value of the file that main.tex reads.
        self.assertIn("40", shown["main-marked.pdf"])
        self.assertIn("45", shown["main-marked.pdf"])
        self.assertIn("Reply.", shown["response.pdf"])
        self.assertIn("part.tex", (folder / "changed-files.txt").read_text())


if __name__ == "__main__":
    unittest.main(verbosity=2)
