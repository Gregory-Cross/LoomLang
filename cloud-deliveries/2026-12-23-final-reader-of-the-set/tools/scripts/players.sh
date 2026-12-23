#!/bin/sh
# players.sh LAB REF WORK FILTER : runs every way of evaluators.py that begins with FILTER, two at a time
S=$(dirname "$(readlink -f "$0")"); T=$1/compiler/m2/editions/E3/tests; mkdir -p "$3"
for w in $(grep -o 'way == "[^"]*"' $S/evaluators.py | cut -d'"' -f2 | grep "^$4"); do echo $w; done | xargs -P 2 -I{} sh -c '
 cp '$S'/evaluators.py '$3'/{}.py; sh '$S'/wrap.sh '$3'/{} '$3'/{}.py '$2'
 python3 -I -B '$T'/run.py evaluator '$3'/{} $(sha256sum '$3'/{} | cut -c1-64) > '$3'/{}.txt 2>&1; echo "{}: exit $?, $(tail -1 '$3'/{}.txt), $(grep -c ^FAILED. '$3'/{}.txt) failed lines, $(grep -A1 -m1 "^FAILED." '$3'/{}.txt | tail -1 | cut -c1-110)"'
