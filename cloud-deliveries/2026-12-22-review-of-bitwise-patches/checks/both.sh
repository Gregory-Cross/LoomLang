#!/bin/bash
# both.sh NAME REF E4 : runs NAME.in through the evaluator and e4.mjs, compares exit and record byte for byte
f=$1; for p in 0 1; do ../own/batch $2 $p 2 20 < $f.in > $f.r.$p & node ../own/e4batch.mjs $3 $f.in $p 2 > $f.e.$p & done; wait
sort -n -m $f.r.? | cut -f1-3 > $f.n2; sort -n -m $f.e.? > $f.e4; rm $f.r.? $f.e.?; cmp $f.n2 $f.e4 && echo "$f: same, $(wc -l < $f.e4) runs"; cut -f2 $f.e4 | sort | uniq -c
