# each.sh CLONE BUILT-A BUILT-B COMMIT... : each commit checked out by itself: builds without a warning, every Lean file of the folder is built, its audit if it has one
export LEAN_NUM_THREADS=1; cd $1; A=$2; B=$3; shift 3; L=reference/lean
for d in E3 E3-shelf; do [ -d $L/$d/.lake ] || cp -r $A/$L/$d/.lake $L/$d/; done
for c in "$@"; do git checkout -q $c; D=E3-shelf; r=Shelf; t="Shelf"
if [ -d $L/E4-shelf ]; then D=E4-shelf; r=Shelf4; t="Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit"; [ -d $L/E4/.lake ] || cp -r $B/$L/E4/.lake $L/E4/; [ -d $L/$D/.lake ] || cp -r $B/$L/$D/.lake $L/$D/; fi
( cd $L/$D; o=$(lake build $t 2>&1); x=$?; w=$(echo "$o" | grep -c "warning:"); n=0; for f in $(find $r -name '*.lean'); do m=$(echo ${f%.lean} | tr / .); grep -rqs "import $m\b" $r $r.lean || { n=$((n+1)); echo "  not reached: $m"; }; done
a="no audit yet"; [ -f checks/Audit.lean ] && { y=$(lake env lean checks/Audit.lean 2>&1); [ $? = 0 ] && a="audit passed, $(echo "$y" | grep -c '^program:') programs" || a="AUDIT FAILED"; }
echo "$(git log -1 --format=%s) | exit $x, $w warnings, $n files not built, $a" ); done
