#!/bin/bash
# final.sh TREE PAGES : from nothing, the four checks of edition 3 and, if it is there, the nine of edition 4. PAGES: a tree with the page of edition 4
export LEAN_NUM_THREADS=${T:-1}; cd "$1/reference/lean/E3"
say() { n="$1"; shift; o="$("$@" 2>&1)"; c=$?; echo "[$n] exit $c"; echo "$o" | grep -vE '^( |✔|\{)' | cut -c1-260 | tail -9 | sed 's/^/    /'; }
for c in quotes pins build compare; do say "E3 $c" python3 -B checks/$c.py; done
cd ../E4 2>/dev/null || exit 0
for c in "quotes --pages $2" "pins --pages $2" build compare later edition3; do set -- $c "$2"; n=$1; P="${@: -1}"; if [ "$2" = --pages ]; then say "E4 $n" python3 -B checks/$n.py --pages "$P"; else say "E4 $n" python3 -B checks/$n.py; fi; set -- x "$P"; done
say "E4 Statements" lake env lean checks/Statements.lean
say "E4 build of edition 3 whole" lake build @loomE3/LoomE3
say "E4 Beside" lake env lean checks/Beside.lean
say "E4 testset" python3 -B checks/testset.py --pages "$2"
