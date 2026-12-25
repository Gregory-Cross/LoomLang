#!/bin/sh
# port.sh PROOFS OUT: the outside modules (all *.lean of PROOFS) with the names of part C's reader. LEAN_PATH must hold the built LoomE4.
mkdir -p "$2/o"; cd "$2" || exit 1
echo 'import LoomE4.DecodeEnds' > Shim.lean; lean -o o/Shim.olean Shim.lean; export LEAN_PATH=$LEAN_PATH:$PWD/o
for f in "$1"/*.lean; do sed -E 's/^import LoomE4.Decode$/import Shim/; s/\bexprFuel\b/exprIn/g; s/\bexprStep\b/exprRound/g; s/\bpatternFuel\b/patternIn/g; s/\bpatternStep\b/Round.pattern/g; s/\brootGroundsFuel\b/rootGroundsIn/g; s/\bread(Value|Items|Members)Fuel\b/read\1In/g; s/^(def sentinel.*:=).*/\1 noRound/' "$f" > "$(basename "$f")"; done
for m in Lookup652 ParserStable656 ParserBounds656 PatternBounds656 Step652 ReadWrapper656 ParserExact656 ParserAdequate656 Tree652 Pattern652 ReadExact656 Rename652 PatternComplete652 Rule652 TreePad656 \
  TreeComplete661 GroundInvariant661 RootBudget661 Patterns661 Plain661 Rules661 RootRecovery661 Definition661 Analysis666 FullTree666 FullComplete666 FullDefinitions666 FullPad666; do
  lean -s65536 -o o/$m.olean $m.lean > $m.log 2>&1 && echo "$m passes" || echo "$m breaks"; done
