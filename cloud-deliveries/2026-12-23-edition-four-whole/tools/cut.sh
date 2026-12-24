# cut.sh REPO P F OUT : the series in seven patches from two trees: P without last place, design and Lean, F with all. Also a branch `series` with one commit each
for w in $(git -C $1 worktree list | grep "\[series\]" | cut -d" " -f1); do git -C $1 worktree remove --force $w; done; R=$1; P=$2; F=$3; O=$4; BASE=875e89adacfd5bb1d9f25c46ac66f5e5d81348d2; set -e; cd $R; rm -rf $O; mkdir -p $O
git worktree prune; git worktree remove --force $O.wt 2>/dev/null || true; git branch -qD series 2>/dev/null || true; git worktree add -q -b series $O.wt $BASE; cd $O.wt
J="compiler/check_pins.py compiler/m2/development/a4_ends.py compiler/m2/development/a4_ends.json compiler/m2/machine/a1_emit.py compiler/m2/a1_compare.py compiler/m2/development/broken_off_test.py compiler/m2/development/long_rows.py compiler/m2/development/long_rows_test.py compiler/m2/development/stream_compare.py compiler/m2/development/stream_compare_test.py compiler/m2/development/stream_compare_test.json compiler/m2/integration"
put() { n=$1; t=$2; m=$3; shift 3; git checkout -q $t -- "$@"; if [ $n = 3-compiler ]; then sed -i 's/,"E4-A4-LONG":"a4-pair"}/}/' compiler/m2/machine/a1_emit.py; git add -u; fi; git commit -q -m "$m"; git diff --binary --full-index HEAD~1 HEAD > $O/$n.patch; echo "$n $(git rev-parse --short=7 HEAD:compiler) $(git rev-parse --short=7 HEAD:reference) $(git diff --shortstat HEAD~1 HEAD)"; }
put 1-evaluator $P "Teach the reference evaluator the seven operations of a4-pair, at edition 4's prices" .gitattributes reference/ocaml compiler/m2/development/stream_reference.py
put 2-edition $P "Add edition 4: its page, members, division, descriptor and test set" compiler/m2/editions/E4
put 3-compiler $P "Let compiled programs of a4-pair do the seven operations" compiler/m2/machine compiler/m2/runtime $(git diff --name-only $BASE $P -- compiler/m2/development | grep -v "stream_\|broken_off\|long_rows\|a4_ends")
put 4-judges $P "Teach the comparers, the long rows and the gate to judge edition 4 as its page does" $J
put 5-last-place $F "Let a compiled program of a4-pair hand over a call of another definition in last place" compiler/m2 examples
put 6-design $F "Enter the decisions on edition 4 in the design and the register" docs
put 7-lean $F "Add the Lean text of edition 4" reference/lean compiler/check_pins.py
git diff --quiet $F HEAD && echo "the end is the tree of $F" || git diff --stat $F HEAD
(cd $O; sha256sum *.patch > SHA256SUMS)
