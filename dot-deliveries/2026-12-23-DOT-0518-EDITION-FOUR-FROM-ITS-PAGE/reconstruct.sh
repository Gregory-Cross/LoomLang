#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
ulimit -v 4194304
for p in ../inputs/cloud-deliveries/2026-12-23-edition-four/patches/[1-9]-*.patch; do
  echo "[$(basename "$p")]"
  git apply --check --include='compiler/m2/editions/E4/**' --exclude='*' "$p"
  git apply --include='compiler/m2/editions/E4/**' --exclude='*' "$p"
done
