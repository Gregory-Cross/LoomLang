# bringing the finished commit in with --ff-only: what happens to somebody else's work? ff.sh S CASE
S=$1; n=$2; r=$S/ff/$n; mkdir -p $S/ff; rm -rf $r; git clone -q $S/tr/t0 $r; cd $r; git config user.name Claude; git config user.email noreply@anthropic.com; git checkout -q -B main
bring() { git fetch -q $S/tr/one HEAD; git merge --ff-only FETCH_HEAD 2>&1 | tail -${T:-2}; }
c=reference/ocaml/src/core.ml; echo "== $n"
case $n in
moved) echo x >> AGENTS.md; git commit -qam "somebody else"; bring; git log --format=%s -1; git status --porcelain;;
edited-same) echo "(* theirs *)" >> $c; bring; tail -1 $c; git log --format=%s -1; git status --porcelain;;
edited-other) echo x >> AGENTS.md; bring; git status --porcelain; git log --format=%s -1;;
staged-other) echo x >> AGENTS.md; git add AGENTS.md; bring; git status --porcelain; git log --format=%s -1;;
staged-same) echo "(* theirs *)" >> $c; git add $c; bring; git status --porcelain; git log --format=%s -1;;
untracked) mkdir -p reference/ocaml/tests; echo theirs > reference/ocaml/tests/kept.py; bring; cat reference/ocaml/tests/kept.py; git log --format=%s -1;;
locked) chattr +i $c; T=4 bring; git log --format=%s -1; git status --porcelain; echo "- again while locked:"; bring; chattr -i $c; echo "- again when free:"; T=6 bring; git log --format=%s -1; git status --porcelain;;
twice) bring; echo "- again:"; bring; git status --porcelain;;
back) bring; h=$(git rev-parse HEAD); git revert --no-edit HEAD | head -1; git diff --stat $(git -C $S/tr/t0 rev-parse HEAD) HEAD | tail -1; echo "(nothing differs from before)";;
esac
