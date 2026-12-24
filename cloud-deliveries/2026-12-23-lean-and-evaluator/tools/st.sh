# st.sh S P NAME : one trial of step.py in a clone of its own
S=$1; P=$2; n=$3; r=$S/st/$n; rm -rf $r $r.x; mkdir -p $S/st; git clone -q $S/tr/e0 $r; cd $r; git config user.name Claude; git config user.email noreply@anthropic.com
export LOOM_STEP=$r.x PYTHONDONTWRITEBYTECODE=1; s() { python3 -B $P/step.py "$@" 2>&1 | tail -${T:-1} | cut -c1-330; }
foreign() { # FILE SED : somebody commits a change of FILE past our index, as a tool with an index of its own does
  git show HEAD:$1 > $r.f; sed -i "$2" $r.f; b=$(git hash-object -w $r.f); GIT_INDEX_FILE=$r.ix git read-tree HEAD; GIT_INDEX_FILE=$r.ix git update-index --cacheinfo 100644,$b,$1; t=$(GIT_INDEX_FILE=$r.ix git write-tree); git update-ref HEAD $(git commit-tree $t -p HEAD -m "somebody else's work"); }
wait_for() { for i in $(seq 900); do grep -q "$1" $r.log 2>/dev/null && return; sleep .1; done; echo "never saw $1"; }
case $n in
head-during) # HEAD moves while try runs, in a file that step 1 changes too
  python3 -B $P/step.py try 1 > $r.log 2>&1 & wait_for pinned; foreign reference/ocaml/README.md '1s/$/ (a word of somebody else)/'; wait; tail -1 $r.log
  echo "foreign word in HEAD before commit: $(git show HEAD:reference/ocaml/README.md | grep -c 'somebody else')"; echo "commit: $(s commit 1)"; echo "foreign word in HEAD after commit: $(git show HEAD:reference/ocaml/README.md | grep -c 'somebody else')";;
head-after) s try 1; foreign AGENTS.md '1s/$/ x/'; echo "commit: $(s commit 1)"; echo "undo: $(s undo 1)";;
plain-commit) # somebody types git commit -a in the same folder while try runs
  python3 -B $P/step.py try 1 > $r.log 2>&1 & wait_for pinned; sleep 1.5; sed -i '1s/$/ x/' AGENTS.md; git commit -qam "somebody else's work"; wait; tail -1 $r.log; echo "files in somebody else's commit:"; git show --stat=100 --format=%s HEAD | head -12;;
edit-after) s try 1; sed -i '1s/$/ x/' reference/ocaml/README.md; echo "commit: $(s commit 1)"; echo "undo: $(s undo 1)"; git diff --stat | tail -1;;
edit-image-row) s try 1; sed -i 's/^\(    "regular": (\)[0-9]*/\177/' reference/ocaml/run.py; echo "undo: $(s undo 1)"; echo "their row now: $(grep -c '^    "regular": (77' reference/ocaml/run.py)";;
kill-*) # killed at a moment
  w=${n#kill-}; python3 -B $P/step.py try 1 > $r.log 2>&1 & p=$!; [ $w = applied ] && wait_for applied || wait_for pinned; kill -9 $p; sleep .2; git status --porcelain | head -9; echo "undo: $(s undo 1)"; echo "try again: $(s try 1)";;
half-written) # as if the machine went down inside write_bytes of run.py
  python3 -B $P/step.py try 1 > $r.log 2>&1 & p=$!; wait_for applied; kill -9 $p; truncate -s 100000 reference/ocaml/run.py; echo "undo: $(T=2 s undo 1)"; echo "state: $(s state)";;
twice) s try 1; echo "again: $(s try 1)"; s commit 1; echo "commit again: $(s commit 1)"; echo "undo a committed step: $(s undo 1)";;
two-at-once) python3 -B $P/step.py try 1 > $r.log 2>&1 & python3 -B $P/step.py try 1 > $r.log2 2>&1; wait; tail -n1 $r.log; tail -n1 $r.log2 | cut -c1-300; git status --porcelain | head;;
lock-*) # a file that can't be replaced, as Windows locks it
  f=reference/ocaml/${n#lock-}; f=${f/_//}; chattr +i $f || exit; echo "try: $(T=2 s try 1)"; git status --porcelain | head; echo "undo while locked: $(T=1 s undo 1)"; chattr -i $f; echo "undo when free: $(s undo 1)"; git status --porcelain | head -5;;
lock2) s try 1; chattr +i reference/ocaml/src/core.ml; echo "undo while locked: $(s undo 1)"; git status --porcelain | head; chattr -i reference/ocaml/src/core.ml; echo "undo when free: $(s undo 1)";;
esac 2>&1 | sed "s/^/   /" > $S/log/st-$n.txt
sed -i "1i == $n" $S/log/st-$n.txt
