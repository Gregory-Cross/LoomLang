#!/bin/bash
# Apply both series in a fresh clone, from the files of this folder. usage: rehearse.sh CLONE_SOURCE WORKDIR EVALUATOR [lean]
set -e
SRC=$1; W=$2; EV=$3; D=$(cd "$(dirname "$0")/.." && pwd); L=origin/claude/cloud-2026-12-24-last-lines-four:cloud-deliveries/2026-12-24-last-lines-four/series
git clone -q "$SRC" "$W"; cd "$W"; git checkout -q 8ba9ad8342462a56fa6176ba742d27f7528db4ee
git -c user.name=r -c user.email=r@r fetch -q origin claude/cloud-2026-12-24-last-lines-four claude/cloud-2026-12-24-three-proofs-read claude/cloud-2026-12-24-twelve-and-four-read 2>/dev/null || true
c() { git apply --index "$1" && git -c user.name=r -c user.email=r@r commit -qF "$2"; echo "applied $(basename $1)"; }
for p in 1-evaluator 2-edition 3-compiler 4-judges 5-last-place 6-design 7-lean 8-old-gaps; do
  git show "origin/claude/cloud-2026-12-24-last-lines-four:cloud-deliveries/2026-12-24-last-lines-four/series/$p.patch" > /tmp/r.patch; echo "$p" > /tmp/r.msg; c /tmp/r.patch /tmp/r.msg; done
(cd "$D/shelf" && sha256sum -c SHA256SUMS) && (cd "$D/proofs" && sha256sum -c SHA256SUMS)
if [ "$4" = lean ]; then
  T=origin/claude/cloud-2026-12-24-three-proofs-read:cloud-deliveries/2026-12-24-three-proofs-read
  for p in clean/01-pell-lemmas:clean/01 clean/02-value-of-a-program:clean/02 clean/03-double:clean/03 clean/04-prime:clean/04 clean/05-walk:clean/05 clean/06-pell:clean/06 series/02-code-distance:series/02 series/03-rotation:series/03 series/04-difference:series/04 clean/10-check-and-readme:clean/10 clean/11-list-of-theorems:clean/11; do
    git show "$T/${p%%:*}.patch" > /tmp/r.patch; git show "$T/${p##*:}.msg" > /tmp/r.msg; c /tmp/r.patch /tmp/r.msg; done
  T=origin/claude/cloud-2026-12-24-twelve-and-four-read:cloud-deliveries/2026-12-24-twelve-and-four-read
  for p in b/01-value-of-a-program b/02-prime b/03-pell b/04-check-and-readme; do git show "$T/$p.patch" > /tmp/r.patch; git show "$T/$p.msg" > /tmp/r.msg; c /tmp/r.patch /tmp/r.msg; done
  for p in 01-proth 02-rows 03-audit; do c "$D/proofs/$p.patch" "$D/proofs/$p.msg"; done
fi
for p in 01-program-16 02-program-17; do c "$D/shelf/$p.patch" "$D/shelf/$p.msg"; done
python3 examples/run.py all --evaluator "$EV" > /tmp/r.out; echo "run.py all: $(grep -c MATCH /tmp/r.out) of $(wc -l < /tmp/r.out) lines MATCH"
git status --short | wc -l | sed 's/^/files left over: /'
