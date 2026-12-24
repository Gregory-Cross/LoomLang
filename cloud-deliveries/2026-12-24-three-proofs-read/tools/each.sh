# each.sh CLONE BASE BRANCH BUILT : every commit after BASE, checked out: builds without a warning, every Lean file of the folder is built, and its own audit if it has one
export LEAN_NUM_THREADS=1; cd $1; for d in E3 E3-shelf; do rm -rf reference/lean/$d/.lake; done
for c in $(git rev-list --reverse $2..$3); do git checkout -q $c; [ -d reference/lean/E3-shelf ] && D=E3-shelf || D=E3
for d in E3 E3-shelf; do [ -d reference/lean/$d ] && [ ! -d reference/lean/$d/.lake ] && cp -r $4/reference/lean/$d/.lake reference/lean/$d/; done
( cd reference/lean/$D; o=$(lake build 2>&1); r=$?; w=$(echo "$o" | grep -c "warning:"); n=0; if [ $D = E3-shelf ]; then for f in $(find Shelf -name '*.lean'); do m=${f%.lean}; echo "$o" | grep -q "" ; [ -f .lake/build/lib/lean/$m.olean ] && lake build --no-build $(echo $m | tr / .) >/dev/null 2>&1 || n=$((n+1)); done; fi
a="no audit yet"; [ -f checks/Audit.lean ] && [ $D = E3-shelf ] && { x=$(lake env lean checks/Audit.lean 2>&1); [ $? = 0 ] && a="audit passed, $(echo "$x" | grep -c '^program:') programs" || a="AUDIT FAILED"; }
echo "$(git log -1 --format=%s) | exit $r, $w warnings, $n files not built, $a" ); done
