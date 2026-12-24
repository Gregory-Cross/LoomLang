#!/bin/sh
# usage: make.sh SHELFRECORDS      SHELFRECORDS is the new folder of: python3 examples/run.py all --records FOLDER
here=$(dirname "$0")
pic() { i=$1 o=$2 t=$3 s=$4; shift 4; python3 "$here/../tool/alive.py" $R/$i.start.json $R/$i.stdout.jsonl --svg "$here/$o.svg" --picture --title "$t" --says "$s" "$@" > "$here/$o.txt"; echo "$s" >> "$here/$o.txt"; }
R=$1
pic 03-recursive-sum-input-2 03-sum "Program 03: 3 + 2 + 1 + 0" "Each number waits for the sum of the smaller ones, so the most is held when 0 is reached and nothing has been added yet."
pic 08-prime-proof-tree-input-1 08-prime "Program 08: checking a proof that a number is prime" "The numbers in use are small: most of what is held are names that calls keep while they wait for other calls."
pic 14-changing-table-input-2 14-table "Program 14: a table with changes and reads" "Most of what is held is the table itself, which grows with the changes, and each change needs a little more for a moment."
pic 15-divisible-by-three-input-2 15-states "Program 15: can a number of 96 binary digits be divided by three?" "The call for each digit has nothing left to do once it has called the next, but under the rule proposed today it counts as waiting and keeps its names and the number of its place, so they pile up." --beside
