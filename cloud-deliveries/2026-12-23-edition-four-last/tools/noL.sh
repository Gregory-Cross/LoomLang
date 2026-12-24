# noL.sh FROM-TAG NAME : the form without member L, from the tree with it; worktree $S/NAME and tag NAME, evaluator $S/ev-NAME
. ~/.lp; B=$1; N=$2; cd $S/t; git worktree remove --force $S/$N 2>/dev/null; git worktree add -q --detach $S/$N $B; rm -rf $S/$N.old; git worktree prune; git worktree add -q --detach $S/$N.old $B; cd $S/$N
python3 $W/tools/without_L.py . ; python3 -B $S/tools/repin.py $S/$N.old $S/$N | tail -1 | cut -c1-90; rm -rf $S/ev-$N; python3 reference/ocaml/linux-quickstart.py $S/ev-$N build 2>&1 | tail -1 | cut -c1-60
python3 -B $W/tools/remake.py . $S/sec-noL/writer $S/ev-$N/evaluator > $S/$N.log 2>&1; tail -3 $S/$N.log; python3 $W/tools/seal.py .; git add -A; git commit -qm "$N"; git tag -f $N >/dev/null; git worktree remove --force $S/$N.old
git diff --stat $B $N | cat
