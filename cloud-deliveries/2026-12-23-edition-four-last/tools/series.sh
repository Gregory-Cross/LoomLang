# series.sh FINAL-TAG BEFORE-REPAIR-TAG BASE OUT NAME : P is made from the tag before the repair of the driver check by taking patch 5 of the old series back
. ~/.lp; F=$1; G=$2; BASE=$3; O=$4; N=$5; cd $S/t; rm -rf $S/tmpP$N; git worktree prune; git worktree add -q --detach $S/tmpP$N $G; cd $S/tmpP$N; git apply --index -R --exclude='examples/*' --exclude='*/E4/EDITION.md' $W/patches/5-last-place.patch || exit 1; python3 - <<'Q' || exit 1
from pathlib import Path
p=Path('compiler/m2/editions/E4/EDITION.md'); L=p.read_bytes().split(b'\n'); k=[l for l in L if l.startswith(b'| E3-c | "Jump only to self in whole-result position"')]; assert len(k)==1; L.remove(k[0]); p.write_bytes(b'\n'.join(L))
Q
git add -A; T=$(git write-tree); git worktree remove --force $S/tmpP$N
mkdir -p $(dirname $O); python3 $S/tools/cut.py $S/t $BASE $T $F $O $N
