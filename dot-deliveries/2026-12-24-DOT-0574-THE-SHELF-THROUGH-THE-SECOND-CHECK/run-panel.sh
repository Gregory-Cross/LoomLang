#!/bin/bash
for ed in 3 4; do
 if [ "$ed" = 3 ]; then ks=$(seq -w 1 13); else ks="08 09 10 12"; fi
 for k in $ks; do for f in q0574/tree/examples/"$k"-*/input-*.json; do
 i=${f##*input-};i=${i%.json}
 for o in ordinary linked-exact; do
 flock -w 90 loom-workshop-r5/build.lock bash -c 'ulimit -v 4194304; timeout 125 python -B q0574/delivery/shelf-check.py q0574 "$@"' _ "$k" "$i" "$ed" "$o" >>q0574/panel.jsonl 2>>q0574/panel.err
 echo "$ed $k $i $o $?" >>q0574/panel.status
 done; done; done; done
