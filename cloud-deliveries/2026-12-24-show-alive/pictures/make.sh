#!/bin/sh
# usage: make.sh SHELFRECORDS      SHELFRECORDS is the new folder of: python3 examples/run.py all --records FOLDER
here=$(dirname "$0")
pic() { python3 "$here/../tool/alive.py" $R/$1.start.json $R/$1.stdout.jsonl --svg "$here/$2.svg" --picture --title "$3" --says "$4" > "$here/$2.txt"; echo "$4" >> "$here/$2.txt"; }
R=$1
pic 03-recursive-sum-input-2 03-sum "Program 03: 3 + 2 + 1 + 0" "Each number waits for the sum of the smaller ones, so the most is held when 0 is reached and nothing has been added yet."
pic 08-prime-proof-tree-input-1 08-prime "Program 08: checking a proof that a number is prime" "The numbers in use are small: most of what is held are names that calls keep while they wait for other calls."
pic 14-changing-table-input-2 14-table "Program 14: a table with changes and reads" "Most of what is held is the table itself, which grows with the changes, and each change needs a little more for a moment."
pic 15-divisible-by-three-input-2 15-states "Program 15: can a number of 96 binary digits be divided by three?" "The call for each digit has nothing left to do once it has called the next one, but by the draft rule it still counts as waiting, so they pile up; if each were let go, the peak would be 19."
