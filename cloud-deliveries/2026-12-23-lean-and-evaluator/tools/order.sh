# order.sh S TREE FIRST : the images of the PC are in run.py already (invented ones here), then the rest is applied. Is the end the same tree?
S=$1; P=$S/d/2026-12-23-edition-four/patches; O=$S/order
fake() { python3 - "$1" <<'Q'
import re,sys,hashlib
p="reference/ocaml/run.py"; s=open(p,encoding="utf-8").read()
for k in ("regular","probe"): s,n=re.subn(r'(?m)^(    "%s": )\(\d+, "[0-9a-f]{64}"\),'%k,lambda m:'%s(%s, "%s"),'%(m[1],"7"*7,hashlib.sha256((k+sys.argv[1]).encode()).hexdigest()),s); assert n==1
open(p,"w",encoding="utf-8",newline="").write(s); q="compiler/m2/development/stream_reference.py"; t=open(q,encoding="utf-8").read(); t,n=re.subn(r'(?m)^RUNNER_SHA256 = "[0-9a-f]{64}"','RUNNER_SHA256 = "%s"'%hashlib.sha256(s.encode()).hexdigest(),t); assert n==1; open(q,"w",encoding="utf-8",newline="").write(t)
Q
git commit -qam "images $1"; }
start() { rm -rf $S/ord$1; git clone -q $2 $S/ord$1; cd $S/ord$1; git config user.name Claude; git config user.email noreply@anthropic.com; }
start A $S/tr/t0; for i in 1 2 3 4 5 6; do git apply --index $S/b/patches/main/$i-*.patch || echo BAD $i; done; git commit -qm b; fake one
for i in 1 2 3 4 5 6 7 8 9; do f=$(ls $P/$i-*.patch); w="as delivered"; [ -f $O/$(basename $f) ] && { f=$O/$(basename $f); w="moved, in order/"; }; git apply --index $f 2>/dev/null && git commit -qm $i && echo "$(basename $f .patch): applies, $w" || echo "$f DOESN'T APPLY"; done; fake end; a=$(git rev-parse HEAD^{tree})
start B $S/tr/t0; for i in 1 2 3 4 5 6 7 8 9; do git apply --index $P/$i-*.patch 2>/dev/null; done; git commit -qm four; fake two; for i in 1 2 3 4 5 6; do git apply --index $S/b/patches/four/$i-*.patch && echo "after edition 4, $i applies" || echo BAD $i; done; git commit -qm b; fake end
echo "(b) first, then edition 4: $a"; echo "edition 4 first, then (b): $(git rev-parse HEAD^{tree})"
