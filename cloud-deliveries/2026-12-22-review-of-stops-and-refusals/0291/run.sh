#!/bin/bash
# bash run.sh RUNTIME_FOLDER FRAGMENT WORK : every comparison of today's code, the new code and the oracle. Then the planted faults for the kinds of check that hunt.py doesn't plant.
R=$1; X=$2; W=$3; H=$(cd "$(dirname "$0")" && pwd); S="-fsanitize=address,undefined -fno-sanitize-recover=undefined"
b() { bash "$H/build.sh" "$R" "$X" "$W" "$@"; }
b fast "" -O2; b san "" -O1 $S; b alloc "" -O1 $S -DALLOC; b dev "" -O1 $S -DA1_DEVELOPMENT=1
echo "== optimized"; cd "$W" || exit 2
for m in "enum 0" "enum 1" "enum 2" "enum 3" "enum 4" nats texts "shapes 8" "random 1 1000000 8" "random 2 1000000 20" "random 3 200000 60" climb "whole 4 500000 12"; do ./fast $m; echo "   exit $?"; done
echo "== address and undefined sanitizers"
for m in "enum 0" "enum 1" "enum 3" nats texts "shapes 6" "random 11 200000 40" climb "whole 12 50000 12"; do timeout 900 ./san $m >san.log 2>&1; e=$?; grep -v '^   valid' san.log | tail -5; echo "   exit $e"; done
echo "== with the guards of development"; ./dev whole 13 50000 12; echo "   exit $?"
echo "== each request for storage refused in turn"; ./alloc storage 14 20000 10; echo "   exit $?"
echo "== planted: a wrong place of the fault, the same words"; b p1 slots-from-the-right -O2; ./p1 enum 2 | cut -c1-300; 
echo "== planted: an index not freed"; b p2 value-index-not-freed -O1 $S -DALLOC; ./p2 storage 14 200 10 2>&1 | grep -m2 'storage:\|LeakSanitizer'
echo "== planted: whole starts"; b p3 kind-ignored-case-tuple -O2; ./p3 whole 4 100000 12 | cut -c1-400
echo "== the answers of a tree that is not balanced, on many labels"
for m in left-double-rotation-missing right-double-rotation-missing height-never-updated only-the-parent-balanced; do b "c-$m" $m -O2 2>/dev/null; echo "$m"; ./c-$m climb; done
