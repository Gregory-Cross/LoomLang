#!/bin/sh
# usage: run_compare.sh TOOL MODELS0563 MODEL0624 EVALUATOR DOCS0633 DOCS30.json SHELFRECORDS BASE   (BASE: main with the eight patches). Four parts at once
here=$(dirname "$0"); T=$1 A=$2 B=$3 E=$4 D=$5 N=$6 R=$7 X=$8; O=$(mktemp -d); c() { n=$1; shift; python3 "$here/compare.py" $T $A $B $E "$@" > $O/$n 2>&1; }
c 1 $D/DOCS-01.json $D/DOCS-02.json $D/DOCS-03.json $D/DOCS-04.json $D/DOCS-05.json $N $(for f in "$here"/../hand/*.json $X/docs/start/first.json $X/docs/start/no-solution.json $X/docs/start/sum-4.json $X/docs/start/times.json $X/docs/start/loops/equal-10.json; do echo start:$f; done) &
c 2 $R &
c 3 sets:$X/compiler/m2/editions/E4/tests e3:$X/compiler/m2/editions/E3/tests &
c 4 start:$X/docs/start/loops/equal-2000.json start:$X/docs/start/loops/sum-2000.json &
wait; cat $O/1 $O/2 $O/3 $O/4; rm -r $O
