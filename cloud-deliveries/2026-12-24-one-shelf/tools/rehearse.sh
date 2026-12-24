#!/bin/bash
# A fresh clone of GitHub, then every patch in order. usage: rehearse.sh NEW_FOLDER [OWNER_PATCH...]   (names such as a-page)
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd); NEW=$1; shift
git clone -q https://github.com/Gregory-Cross/LoomLang "$NEW"; cd "$NEW"
git config user.name Claude; git config user.email noreply@anthropic.com; git config core.whitespace -trailing-space,-blank-at-eof
D=cloud-deliveries/2026-12-24
for b in last-lines-four three-proofs-read proofs-go proofs-joined; do git fetch -q origin claude/cloud-2026-12-24-$b; mkdir -p ../in-$$; git archive FETCH_HEAD $D-$b | tar x -C ../in-$$; done
I=$(cd ../in-$$ && pwd)/$D; git checkout -q -b try 8ba9ad8342462a56fa6176ba742d27f7528db4ee
T=$I-three-proofs-read
for p in $I-last-lines-four/series/*.patch $T/clean/0[1-6]*.patch $T/series/0[234]*.patch $T/clean/1[01]*.patch $I-proofs-go/words.patch $I-proofs-joined/e3/*.patch $I-proofs-joined/e4/*.patch; do
  git apply --index "$p" 2>/dev/null || { echo "STOP $p"; exit 1; }; git commit -q -m "$(basename "$p" .patch)"; done
echo "base: $(git rev-parse HEAD^{tree})"
(cd "$HERE/series" && sha256sum -c --quiet SHA256SUMS); (cd "$HERE/owner" && sha256sum -c --quiet SHA256SUMS)
one() { git apply --index "$HERE/$1.patch"; git commit -q -F "$HERE/$1.msg"; t=$(git rev-parse HEAD^{tree}); grep -q "$t" "$HERE/trees.txt" && w="as in trees.txt" || w="not in trees.txt; right if it is a second owner patch, see INSTALL.md"; echo "$1 $t $w"; }
for p in "$HERE"/series/*.patch; do one series/$(basename "$p" .patch); done
for o in "$@"; do one owner/$o; done
