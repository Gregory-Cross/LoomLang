#!/bin/bash
# usage: rehearse.sh SCRATCH  (base = the tree of main with the eight patches). Fresh clones; the parts run side by side.
S=$1; Q=$S/in/first-hour/patches; P=$S/out/patches; W=$S/reh; rm -rf $W; mkdir $W; set -o pipefail
fresh(){ git clone -q $S/base $W/$1; cd $W/$1; shift; for p in "$@"; do git apply --check --index $p && git apply --index $p && echo "applied $(basename $p)" || echo "FAILED TO APPLY $p"; done; git diff --cached --check HEAD && echo "white space: nothing"; }
A(){ fresh A $Q/01-two-editions.patch $P/03*.patch $P/04*.patch $P/05*.patch $P/06*.patch; mkdir -p $W/A.d; python3 docs/start/check_pages.py | tail -4; python3 examples/run.py all --evaluator $S/loom-linux/evaluator --lock $W/A.lock | awk '{print $NF}' | sort | uniq -c; python3 -B compiler/m2/development/a4_real.py $W/A.d/r $S/loom-linux/evaluator | tail -1
 sed 's/<<[^>]*>>/0/g' $S/in/last-lines-four/FREEZE.md > compiler/m2/editions/E4/FREEZE.md; python3 $S/work/pages.py $S/loom-linux/evaluator . | grep -a "dead"; }
B(){ fresh B $Q/01-two-editions.patch $Q/02-your-own.patch $P/02b*.patch $P/03*.patch $P/05*.patch $P/06*.patch; python3 docs/start/check_pages.py | tail -4; python3 -B examples/test_bring.py $S/loom-linux/evaluator; }
C(){ fresh C $Q/01-two-editions.patch $P/03*.patch $P/04*.patch; sed -i 's/10406 work/10407 work/' docs/start/YOUR-OWN.md; echo "planted: 10407 for 10406"; python3 docs/start/check_pages.py | tail -4 | cut -c1-200; }
D(){ fresh D $Q/01-two-editions.patch; python3 docs/start/check_pages.py | tail -2; python3 -B compiler/m2/editions/E4/tests/run.py --check; python3 -B docs/start/check_pages.py >/dev/null; git status --short | grep -v '^[AM]' ; }
E(){ cd $W; git clone -q $S/base E; cd E; git apply --index $P/05*.patch && echo "05 alone on the base: applied"; cmp <(git ls-tree -r HEAD compiler/m2/editions) <(git ls-tree -r $(git write-tree) compiler/m2/editions) && echo "no byte under compiler/m2/editions changed"; }
for f in A B C D E; do $f > $W/$f.txt 2>&1 & done; wait; for f in A B C D E; do echo "== $f"; cat $W/$f.txt; done
