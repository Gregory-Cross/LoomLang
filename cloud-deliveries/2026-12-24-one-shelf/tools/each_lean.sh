#!/bin/bash
# After each proof patch: does the folder build by itself, without a warning? usage: each_lean.sh CLONE_WITH_BUILT_BASE SERIES_REPO
export PATH=/opt/lean/bin:$PATH LEAN_NUM_THREADS=2
cd "$1"; git fetch -q "$2" series-end; git checkout -q base0 -- . ; git checkout -q --detach base0
for c in $(git rev-list --reverse base0..FETCH_HEAD); do
  n=$(git log -1 --format=%s $c); git checkout -q $c
  case "$n" in Prove*|Let*) cd reference/lean/E4-shelf; t=$(date +%s); lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit > /tmp/each.log 2>&1; r=$?
    echo "exit $r, warnings $(grep -c 'warning:' /tmp/each.log), $(($(date +%s)-t)) s: $n"; cd - > /dev/null;; esac
done
