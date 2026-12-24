#!/bin/bash
# refit.sh REPO OLD_BASE PATCHES NEW_BASE NEW_FOLDER : fits the series to a new main and asks fit.py what changed. REPO isn't written.
# If git stops at a conflict, mend the named file in NEW_FOLDER/work, then there: git add FILE && GIT_EDITOR=true git rebase --continue, and start this script again with the same words.
set -e; HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$1" && pwd)"; OLD="$(git -C "$REPO" rev-parse "$2^{commit}")"; NEW="$(git -C "$REPO" rev-parse "$4^{commit}")"; PATCHES="$(cd "$3" && pwd)"; mkdir -p "$5"; OUT="$(cd "$5" && pwd)"; W="$OUT/work"
if [ ! -d "$W" ]; then
  git clone -q --no-checkout "$REPO" "$W"; cd "$W"; git config user.name fit; git config user.email fit@example.invalid; git config core.autocrlf false; git checkout -q -b series "$OLD"
  for p in $(cd "$PATCHES" && ls *.patch | sort -V); do git apply --index --whitespace=nowarn "$PATCHES/$p"; git commit -q -m "${p%.patch}"; done
  git tag before; git rebase -q --empty=keep --onto "$NEW" "$OLD" series || { echo "CONFLICT: mend it in $W, see the head of this script"; exit 3; }
fi
cd "$W"; [ ! -d .git/rebase-merge ] || { echo "the rebase in $W isn't finished"; exit 3; }
mkdir -p "$OUT/patches"; rm -f "$OUT"/patches/*.patch; for c in $(git rev-list --reverse "$NEW"..series); do git diff --binary "$c~1" "$c" > "$OUT/patches/$(git log -1 --format=%s "$c").patch"; done
(cd "$OUT/patches" && sha256sum *.patch > SHA256SUMS)
echo "The new table of trees, compiler and reference/ocaml after each patch:"; for c in $(git rev-list --reverse "$NEW"..series); do echo "$(git log -1 --format=%s "$c") $(git rev-parse --short=7 "$c:compiler") $(git rev-parse --short=7 "$c:reference/ocaml")"; done
${PY:-python3} -B "$HERE/fit.py" "$W" "$OLD" "$PATCHES" "$NEW" "$OUT/patches"
