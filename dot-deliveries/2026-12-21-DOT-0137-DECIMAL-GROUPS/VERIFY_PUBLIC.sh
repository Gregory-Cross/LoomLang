#!/usr/bin/env bash
# Run once from a fresh scratch directory. Only listed blobs are materialized.
set -euo pipefail
umask 077
export GIT_TERMINAL_PROMPT=0
printf 'start_utc=%s\n' "$(date -u +%FT%TZ)"
git --version
sha256sum --version | sed -n '1p'
pin=928720a550f0a51cc93b88a417163b16562f5a94
set -x
test ! -e public-verified
git init -q public-verified
git -C public-verified remote add origin https://github.com/Gregory-Cross/LoomLang.git
git -C public-verified config remote.origin.promisor true
git -C public-verified config remote.origin.partialclonefilter blob:none
git -C public-verified fetch --no-tags --depth=1 --filter=blob:none origin "$pin"
test "$(git -C public-verified rev-parse --verify FETCH_HEAD)" = "$pin"
mkdir -p inputs/compiler/src
while read -r expected path; do
  git -C public-verified show "$pin:$path" > "inputs/$path"
  printf '%s  %s\n' "$expected" "inputs/$path" | sha256sum --check
  sha256sum "inputs/$path"
done <<'PINS'
e1d9082d9e1a46edc0c20181bf8a46100e29be512b411a79d91206204d038fa7 compiler/NATURALS.md
c9daba2f8925ada42019bd530172c22180bc65be2f1cf66bb266ca95bf5db69a compiler/src/natural.ml
8ca5c6f2623ffddbd7603bb71e243cba694574f3caeea59d537f047aea063760 compiler/src/natural.mli
3a63a0d4fb803b4339de1b5621f56b26337fd02299e472c4567ceb3a602bac4a compiler/natural_corpus.py
PINS
set +x
printf 'finish_utc=%s\n' "$(date -u +%FT%TZ)"
