# usage: plant-evaluator.sh TREE_WITH_PATCH EVAL4 SET.jsonl SCRATCH DRAWN.jsonl    five faults in the evaluator's own lines; trial.py must notice each
here=$(cd "$(dirname "$0")" && pwd); tree=$1; e4=$2; set=$3; out=$4; mkdir -p $out; head -n 895 $set | awk 'NR%5==0' > $out/some.jsonl; head -n 220 $5 >> $out/some.jsonl
one() { n=$1; rm -rf $out/$n $out/b$n; git clone -q --shared $tree $out/$n 2>/dev/null; cp $tree/reference/ocaml/src/program.ml $out/$n/reference/ocaml/src/
  python3 - "$out/$n/reference/ocaml/src/program.ml" "$2" "$3" <<'P' || return
import sys; f,a,b=sys.argv[1:]; t=open(f,newline="").read(); assert t.count(a)>=1,a; open(f,"w",newline="").write(t.replace(a,b,1))
P
  python3 $here/build.py $out/$n $out/b$n >$out/$n.log 2>&1 || { echo "$n: does not build"; return; }
  python3 $here/trial.py $e4 $out/b$n/evaluator $out/$n.out $out/some.jsonl > $out/$n.txt 2>&1; echo "$4: $(grep -c '^FAULT' $out/$n.txt) starts with a fault; $(grep -m1 '^FAULT' $out/$n.txt | cut -c1-110); $(python3 $here/compare.py $here/blind.py $out/$n.out | tail -n 1 | grep -o "[0-9]* runs differ") from the second counter"; }
[ -z "$ONLY" -o "$ONLY" = 0 ] && one 0 "let limited = live s.profile in" "let limited = live s.profile in" "unchanged"
[ -z "$ONLY" -o "$ONLY" = 1 ] && one 1 'let checks = [check; obj (("phase",str "LiveCheck") :: fields)] in' 'let checks = [obj (("phase",str "LiveCheck") :: fields); check] in' "the check of room before the pair's"
[ -z "$ONLY" -o "$ONLY" = 2 ] && one 2 'if affordable then largest := Nat.max !largest amount;' 'largest := Nat.max !largest amount;' "a refused request counts in largest_alive"
[ -z "$ONLY" -o "$ONLY" = 3 ] && one 3 'str (if axis = "live" then "LiveCheck" else "WorkCheck")' 'str "WorkCheck"' "the line of a refused call by rules names the work check"
[ -z "$ONLY" -o "$ONLY" = 4 ] && one 4 'refuse "LiveCheck" "live" (Some Nat.zero)' 'refuse "ConstructionCheck" "live" (Some Nat.zero)' "a refused event names another phase"
[ -z "$ONLY" -o "$ONLY" = 5 ] && one 5 'deficit",Json.Num (Nat.sub_trunc amount limit)' 'deficit",Json.Num Nat.zero' "the deficit is always 0"
