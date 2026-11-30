#!/bin/sh
# Build what a revision sends back into a new revision-<date>-<time>/ folder: the clean PDFs, the
# response, a marked copy of the manuscript against the submitted version, the submitted version
# as a PDF for comparison, and a list of the files that changed. Everything is built from one
# snapshot of the sources in a private directory, and the folder appears only when every PDF was
# built. Earlier folders are left alone. A file that the manuscript reads by its full path is not
# part of a snapshot, and is read as it is now for every PDF.
# The script does not check the marked copy. latexdiff marks changed text and cannot show every
# change, so compare the submitted, clean and marked PDFs by hand.
# Usage: ./marked-copy.sh <submitted commit or directory of submitted sources>
# Run from any directory. Needs git, latexdiff, and Tectonic, or TeX Live or MacTeX with latexmk.
set -eu
if [ $# -ne 1 ]; then
  echo 'Usage: marked-copy.sh <submitted commit or directory of submitted sources>' >&2
  exit 2
fi
# The argument is read from where the user stands: a directory there, or else a commit.
given=$1
submitted=
[ -d "$given" ] && submitted=$(CDPATH= cd -- "$given" && pwd -P)
cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)"
here=$(pwd -P)
if ! command -v latexdiff >/dev/null 2>&1; then
  echo 'Install latexdiff to build the marked copy.' >&2
  exit 1
fi
if [ -n "${TECTONIC:-}" ]; then
  engine=$TECTONIC
elif command -v tectonic >/dev/null 2>&1; then
  engine=tectonic
elif command -v latexmk >/dev/null 2>&1; then
  engine=latexmk
else
  echo 'Install Tectonic, or TeX Live or MacTeX with latexmk, or set TECTONIC to its path.' >&2
  exit 1
fi
case "$here/" in
  "${submitted:-/nowhere}"/*)
    echo 'The submitted sources cannot be this directory or one that holds it.' >&2
    exit 1
    ;;
esac
# Everything is built in a private directory beside this script, which goes when the run ends,
# also when the run fails or is interrupted.
work=
trap '[ -z "$work" ] || { chmod -R u+w "$work" 2>/dev/null || true; rm -rf "$work"; }' EXIT
trap 'exit 1' HUP INT TERM
work=$(mktemp -d "$here/.marked-copy.XXXXXX")
mkdir "$work/commit" "$work/submitted" "$work/current" "$work/build" "$work/revision"
# snapshot <directory> <version> [archive]: a private copy of the sources in that directory.
# Links are followed, so the copy holds the files they lead to. Of what stands beside main.tex,
# build files, the folders of earlier runs, the private directories of other runs, a .git folder
# and an archive of the submitted sources stay out. The same names deeper down are sources, and so
# is an archive that stands deeper down.
snapshot() {
  (
    cd "$1"
    version=$2
    archive=${3:-}
    run='[0-9][0-9][0-9][0-9][0-9][0-9][0-9][0-9]-[0-9][0-9][0-9][0-9][0-9][0-9]'
    set --
    for entry in .[!.]* ..?* *; do
      case $entry in
        bundle | .git | .marked-copy.* | *.aux | *.log | *.synctex.gz) continue ;;
        main.pdf | supplementary.pdf | response.pdf) continue ;;
        revision-$run | revision-$run-[0-9] | revision-$run-[0-9][0-9]) [ ! -d "$entry" ] || continue ;;
      esac
      [ "$entry" != "$archive" ] || continue
      # A pattern that matched nothing stands for no file.
      [ -e "$entry" ] || [ -L "$entry" ] || continue
      set -- "$@" "./$entry"
    done
    [ $# -eq 0 ] || tar -chf "$work/$version.tar" "$@"
  )
  [ ! -f "$work/$2.tar" ] || tar -xf "$work/$2.tar" -C "$work/$2"
  chmod -R u+w "$work/$2"
  # A link that leads nowhere is still a link in the copy, where it could lead somewhere else.
  link=$(find "$work/$2" -type l | sed 1q)
  [ -z "$link" ] || unknown "${link#"$work/$2/"}" "$2"
}
# unknown <name> <version>: stop at a link whose file cannot be read. For the submitted version
# that is also a link of a commit that leaves this directory, because what it held then cannot be
# known.
unknown() {
  echo "$1 in the $2 sources is a link whose file cannot be read. Put that file in its place." >&2
  exit 1
}
if [ -n "$submitted" ]; then
  snapshot "$submitted" submitted
else
  # Run from this directory, git archive holds this directory's files at that commit.
  git archive -o "$work/commit.tar" "$given"
  tar -xf "$work/commit.tar" -C "$work/commit"
  find "$work/commit" -type l | while IFS= read -r link; do
    # Where the link leads, read from the folder it stands in, must be inside the commit's copy.
    target=$(readlink "$link")
    inside=$(cd "$(dirname "$link")" && cd "$(dirname "$target")" 2>/dev/null && pwd -P) || inside=
    case "$target:$inside/" in
      /* | *:/ ) unknown "${link#"$work/commit/"}" submitted ;;
      *:"$work/commit"/*) ;;
      *) unknown "${link#"$work/commit/"}" submitted ;;
    esac
  done
  snapshot "$work/commit" submitted
fi
if [ ! -f "$work/submitted/main.tex" ]; then
  echo "The submitted version $given holds no main.tex for this directory." >&2
  exit 1
fi
# One snapshot of the current sources, so that every PDF shows the same text. A directory of
# submitted sources that stands among them is left out.
archive=
case "$submitted/" in
  "$here"/*) archive=${submitted#"$here"/} ;;
esac
snapshot "$here" current "$archive"
for needed in main.tex response.tex; do
  if [ ! -f "$work/current/$needed" ]; then
    echo "No $needed beside this script." >&2
    exit 1
  fi
done
# latexdiff marks changes to the text only, so list every file that changed, came or went for a
# check by hand.
status=0
(cd "$work" && git -c core.quotepath=off diff --no-index --no-renames --name-status -- \
  submitted current) > "$work/revision/changed-files.txt" || status=$?
[ "$status" -le 1 ]
# build <version> <name>: typeset <name>.tex of that version where its sources are.
build() {
  mkdir -p "$work/build/$1"
  if [ "$engine" = latexmk ]; then
    (cd "$work/$1" &&
      latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$work/build/$1" "$2.tex")
  else
    (cd "$work/$1" && "$engine" --outdir "$work/build/$1" "$2.tex")
  fi
  test -s "$work/build/$1/$2.pdf"
}
for target in main supplementary; do
  [ -f "$work/current/$target.tex" ] || continue
  build current "$target"
  cp "$work/build/current/$target.pdf" "$work/revision/$target.pdf"
  # A supplement that is new has a clean PDF and no marked copy.
  [ -f "$work/submitted/$target.tex" ] || continue
  build submitted "$target"
  cp "$work/build/submitted/$target.pdf" "$work/revision/$target-as-submitted.pdf"
  # --flatten reads the files of \input and \include into each version, so that their changes
  # are marked too. The text commands are boxes that often hold a table.
  rm -f "$work/current/$target-marked.tex"
  latexdiff --flatten --append-textcmd=resizebox,scalebox,rotatebox \
    "$work/submitted/$target.tex" "$work/current/$target.tex" > "$work/current/$target-marked.tex"
  build current "$target-marked"
  cp "$work/build/current/$target-marked.pdf" "$work/revision/$target-marked.pdf"
done
build current response
cp "$work/build/current/response.pdf" "$work/revision/response.pdf"
cd "$here"
stamp=$(date +%Y%m%d-%H%M%S)
folder=revision-$stamp
count=1
# The finished folder appears whole, in one rename, under a name that nothing else has: a rename
# fails where another run has put its folder. Signals wait until that is done.
trap '' HUP INT TERM
until [ ! -e "$folder" ] &&
  perl -e 'exit !rename($ARGV[0], $ARGV[1])' "$work/revision" "$folder"; do
  count=$((count + 1))
  if [ "$count" -gt 20 ]; then
    echo "Could not create $folder." >&2
    exit 1
  fi
  folder=revision-$stamp-$count
done
echo "Built $folder"
