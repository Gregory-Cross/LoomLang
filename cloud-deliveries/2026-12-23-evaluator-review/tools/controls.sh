# controls of the changed step.py: each line says what it must be
S=$1; P=$2; rm -rf $S/hc $S/hs; git clone -q $S/T $S/hc; cd $S/hc; git checkout -q --detach origin/e4; git config user.name Claude; git config user.email noreply@anthropic.com; export LOOM_STEP=$S/hs PYTHONDONTWRITEBYTECODE=1
s() { python3 -B $P/step.py "$@" 2>&1 | tail -1; }
sed -i 's/^\(    "regular": (\)[0-9]*/\11/' reference/ocaml/run.py; echo "somebody's image row, no try -> STOP: $(s undo 1)"; git diff --stat | tail -1; git checkout -q -- .
echo "try 1: $(s try 1)"
# HEAD moves through a private index, as in finding 1
b=$(git hash-object -w --stdin < /dev/null); GIT_INDEX_FILE=$S/hs/ix git read-tree HEAD; GIT_INDEX_FILE=$S/hs/ix git update-index --cacheinfo 100644,$b,LICENSE; t=$(GIT_INDEX_FILE=$S/hs/ix git write-tree); old=$(git rev-parse HEAD); git update-ref HEAD $(git commit-tree $t -p HEAD -m other)
echo "HEAD moved since the pass -> STOP: $(s commit 1)"; echo "undo then -> STOP: $(s undo 1)"; git update-ref HEAD $old
echo "undo 1 -> back and clean: $(s undo 1)"
cp -r $P $S/hs/bad; sed -i 's/17773/17774/' $S/hs/bad/patches/after-edition-4/1-ledger.patch; h=$(git rev-parse HEAD)
echo "damaged patch -> STOP: $(python3 -B $S/hs/bad/step.py try 1 2>&1 | tail -1)"; echo "undo -> says why: $(s undo 1)"; git status --porcelain | head -3
