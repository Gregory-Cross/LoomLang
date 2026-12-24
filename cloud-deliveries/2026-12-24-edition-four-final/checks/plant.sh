# plant.sh NAME TREE FILE OLD NEW COMMAND... : copies the tree, plants, runs, says whether it was noticed
n=$1; T=$2; f=$3; o=$4; w=$5; shift 5; C=$S/pl/$n; rm -rf $C; mkdir -p $S/pl; mkdir $C; (cd $T; tar c --exclude=.git --exclude=cloud-deliveries compiler reference/ocaml examples) | tar x -C $C
python3 - "$C/$f" "$o" "$w" <<'Q' || { echo "$n NOT PLANTED"; exit 1; }
import sys; p,a,b=sys.argv[1:]; t=open(p,encoding="utf-8",newline="").read(); assert t.count(a)==1,t.count(a); open(p,"w",encoding="utf-8",newline="").write(t.replace(a,b))
Q
python3 $LAST/tools/seal.py $C 2>/dev/null; (cd $C; "$@") > $S/pl/$n.txt 2>&1; e=$?; grep -q "exit [1-9]" $S/pl/$n.txt && e=1; echo "$n: $([ $e = 0 ] && echo NOT NOTICED || echo noticed) $(tail -1 $S/pl/$n.txt | cut -c1-230)"; rm -rf $C
