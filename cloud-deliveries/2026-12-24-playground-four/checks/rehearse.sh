#!/bin/sh
# rehearse.sh CLONE NEW_FOLDER   Base, the eight patches, the pages of freeze day, the delivery's 01 and 02, then 1 to 5 of here.
set -e
git clone -q "$1" "$2"; cd "$2"; git checkout -q 8ba9ad8342462a56fa6176ba742d27f7528db4ee
put() { git -C "$1" show "$2" | git apply --index --whitespace=nowarn - && echo "applied $(basename "$2")"; }
L=86e5a53b640eac849ce8ce3668b90aee4043cf39:cloud-deliveries/2026-12-24-last-lines-four/series
for p in 1-evaluator 2-edition 3-compiler 4-judges 5-last-place 6-design 7-lean 8-old-gaps; do put "$1" $L/$p.patch; done
put "$1" 748ddfebbe1bcad0169c73848f2b086aa0f637b0:cloud-deliveries/2026-12-24-first-hour/patches/01-two-editions.patch
for p in 03-mend-pages 04-your-own-page 05-kept-real 06-compiled-words; do put "$1" b2e6f2027a1339fcf551bdfc45ed52b238d74920:cloud-deliveries/2026-12-24-freeze-day-pages/patches/$p.patch; done
D=77bf57eb6ebde1e479f86a01887e48938068f7f0:dot-deliveries/2026-12-24-DOT-0618-THE-PLAYGROUND-RUNS-EDITION-4
for p in 01-engine 02-ui; do put "$1" $D/$p.patch; done
for p in 1-engine 2-page 3-tests 4-pages 5-begin-with-4; do git apply --index "$1/cloud-deliveries/2026-12-24-playground-four/patches/$p.patch" && echo "applied $p"; done
