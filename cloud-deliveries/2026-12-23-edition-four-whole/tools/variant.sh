# variant.sh FROM-TAG KIND NAME : KIND is L (without_L.py) or Z (the row shl.zero, taken from the tree PZ). Leaves a worktree $S/v-NAME and a tag V-NAME
. ~/.s; B=$1; K=$2; N=$3; R=$S/v-$N; cd $S/t; git worktree prune; rm -rf $R $S/v-$N.old; git worktree prune; git worktree add -q --detach $R $B; git worktree add -q --detach $R.old $B; cd $R
L=no; grep -q '^| `L` |' compiler/m2/editions/E4/MEMBERS.md || L=gone; D=compiler/m2/development; T=compiler/m2/editions/E4/tests
if [ $K = L ]; then python3 $S/tools/without_L.py . ; L=gone; SEC=$S/second-L/writer; else
  python3 $S/tools/zero_page.py . > /dev/null; python3 $S/tools/zero_ml.py .; python3 $S/tools/zero_c.py .; python3 $S/tools/zero_py.py .
  python3 - <<'Q'
from pathlib import Path
p=Path("compiler/m2/editions/E4/MEMBERS.md"); t=p.read_bytes().decode(); a="`[w,c]` for `divmod.zero` and `divmod.short`,"; assert t.count(a)==1; p.write_bytes(t.replace(a,"`[w,c]` for `divmod.zero`, `divmod.short` and `shl.zero`,").encode())
Q
  git checkout PZ -- $T/starts.jsonl $T/KEYS.tsv $T/SET.tsv $D/a4_compared.json $D/stream_compare_test.json $D/a4_ends.json $D/a4_ends.py $D/a4_compared.py $D/a4_set.py $(git diff --name-only PT PZ -- reference/lean); sed -i "s/$(git show $B:$T/README.md | grep -o 'small set, [0-9]* documents')/$(git show PZ:$T/README.md | grep -o 'small set, [0-9]* documents')/; s/# all 552/# all 564/" $T/README.md
  python3 - "$(git show PZ:$T/README.md | grep '^\*\*Small and large')" <<'Q'
import sys,re; p="compiler/m2/editions/E4/tests/README.md"; t=open(p,encoding="utf-8").read(); t,n=re.subn(r"(?m)^\*\*Small and large\.\*\*.*$",lambda m:sys.argv[1],t); assert n==1; open(p,"w",encoding="utf-8",newline="\n").write(t)
Q
  SEC=$S/z2/writer; [ $L = gone ] && SEC=$S/z2-L/writer; fi
python3 -B $S/src/b/tools/repin.py $R.old $R | tail -1 | cut -c1-90; rm -rf $S/ev-$N; python3 reference/ocaml/linux-quickstart.py $S/ev-$N build 2>&1 | grep -v 4.14
[ $K = Z ] && python3 $S/tools/zero_example.py . $S/ev-$N/evaluator; python3 -B $S/tools/remake.py . $SEC $S/ev-$N/evaluator > $S/v-$N.log 2>&1 || tail -3 $S/v-$N.log; python3 $S/tools/seal.py .
git add -A; git commit -qm "$N"; git tag -f V-$N > /dev/null; git diff --shortstat $B V-$N; python3 -B $T/run.py --set large --cmd "$S/ev-$N/evaluator {key} {observer} program-stdin {bytes}" | tail -1; python3 -B $D/a4_page.py; python3 -B $D/a4_descriptor.py
(cd reference/lean/E4; echo "quotes $(python3 -B checks/quotes.py | tail -1) failed: $?"; echo "pins failed: $(python3 -B checks/pins.py > /dev/null; echo $?)")
