#!/bin/bash
set -eu
mkdir -p q0588/measurement/tree/reference/ocaml
cp -r q0588/inputs/reference/ocaml/{src,run.py,PROGRAM-INPUT.md,linux-quickstart.py} q0588/measurement/tree/reference/ocaml/
cd q0588/measurement/tree
git apply --check --include='reference/ocaml/*' ../../inputs/cloud-deliveries/2026-12-24-last-lines-four/series/1-evaluator.patch
git apply --include='reference/ocaml/*' ../../inputs/cloud-deliveries/2026-12-24-last-lines-four/series/1-evaluator.patch
