#!/bin/bash
# orders.sh REPO IN : every order of the three packages, `git apply --check --index` before each patch, nothing changed in it.
# IN/A and IN/B are the two delivered folders. Works in a scratch clone.
R=$1; I=$2; W=$(mktemp -d)
shelf=$(ls $I/A/shelf/*.patch); evaluator=$(ls $I/A/evaluator/*.patch); proofs=$(ls $I/B/patches/*.patch)
git clone -q "$R" $W/c; cd $W/c
for o in "shelf evaluator proofs" "shelf proofs evaluator" "evaluator shelf proofs" "evaluator proofs shelf" "proofs shelf evaluator" "proofs evaluator shelf"; do
 git checkout -q -f --detach 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2; echo "== $o"
 for p in $o; do n=0; for f in ${!p}; do if git apply --check --index $f && git apply --index $f; then n=$((n+1)); else echo "  FAILS $p/$(basename $f)"; fi; done; echo "  $p: $n applied, tree $(git write-tree)"; done
 git reset -q --hard; 
done 2>&1; rm -rf $W
