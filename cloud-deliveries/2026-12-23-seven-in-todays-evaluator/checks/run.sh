#!/bin/bash
# run.sh REF LINES OUT : four parts at once
for p in 0 1 2 3; do ./batch $1 $p 4 ${4:-4} < $2 > $3.$p & done; wait; sort -n -m $3.[0-3] > $3; rm $3.[0-3]
