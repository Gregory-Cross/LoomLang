#!/bin/bash
# usage: compile_all.sh <folder of printed bundles> <shim folder>
# -fsyntax-only of every distinct program.c with gcc and clang; prints the counts of each distinct diagnostic.
cd "$1"; shim=$2; declare -A seen; n=0; tmp=$(mktemp)
for d in */; do h=$(cat $d/program.c $d/a1.h | sha256sum); [ "${seen[$h]}" ] && continue; seen[$h]=1; n=$((n+1))
 for c in gcc clang; do $c -std=c11 -Wall -Wextra -pedantic -fsyntax-only -I$shim $d/program.c 2>&1 | grep -E "warning|error" | sed "s/^[^ ]*: /$c /" >>$tmp; done; done
echo "units compiled: $n"; sed -E 's/[0-9]+/N/g' $tmp | sort | uniq -c | sort -rn | head -20; rm $tmp
