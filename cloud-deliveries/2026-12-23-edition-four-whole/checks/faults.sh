# faults.sh : a planted fault in evaluator, runtime, page, descriptor, set, runner; each on a copy, each must be noticed. usage: faults.sh TREE EVALUATOR WORK
SEAL=$(cd $(dirname $0); pwd)/seal.py; T=$1; EV=$2; W=$3; rm -rf $W; mkdir -p $W; D=compiler/m2/development; E=compiler/m2/editions/E4
f() { n=$1; file=$2; old=$3; new=$4; shift 4; cp -r $T/compiler $T/reference $W/$n.t 2>/dev/null || { mkdir -p $W/$n.t; cp -r $T/compiler $W/$n.t/; mkdir $W/$n.t/reference; cp -r $T/reference/ocaml $W/$n.t/reference/; }
  python3 - "$W/$n.t/$file" "$old" "$new" <<'Q' || { echo "$n NOT PLANTED"; return; }
import sys; p,a,b=sys.argv[1:]; t=open(p,encoding="utf-8",newline="").read(); assert t.count(a)==1,t.count(a); open(p,"w",encoding="utf-8",newline="").write(t.replace(a,b))
Q
  (cd $W/$n.t; "$@") > $W/$n.txt 2>&1; e=$?; echo "$n: $([ $e = 0 ] && echo NOT NOTICED || echo noticed), $(tail -1 $W/$n.txt | cut -c1-150)"; rm -rf $W/$n.t; }
f page-T $E/EDITION.md "| R+8p | ab+2R |" "| 8p | ab+2R |" python3 -B $D/a4_page.py
f descriptor-gamma $E/descriptor.json '"gamma":"a*b+2*R"' '"gamma":"2*(a*b+R)"' python3 -B $D/a4_page.py
f words-price $E/WORDS.md "costs [79,6]" "costs [82,6]" python3 -B $D/a4_page.py
f planner $D/plan_runs.py "+ (b + 1) + (a - b + 1) * ((b + 1) + 1) + b + (a + 4))" "+ (b + 1) + (a - b + 1) * (b + 1) + b + (a + 4))" python3 -B $D/a4_descriptor.py
f comparer compiler/m2/a1_compare.py 'return bool(out) or not err.strip()' 'return False' python3 -B $D/broken_off_test.py
f runner-whole-exit-1 $E/tests/run.py $'    if code == 0:\n        if len(out)' $'    if code in (0, 1, 3):\n        if len(out)' bash -c 'python3 -B $0 . ; python3 -B compiler/m2/development/broken_off_test.py && python3 -B compiler/m2/editions/E4/tests/run_test.py' $SEAL
f runner-any-cause $E/tests/run.py 'line = dump(stop).encode(); told' 'line = dump(stop).encode().replace(cause.encode(), json.loads(b[i] if i < len(b) else line)["terminal"]["stop"]["cause"].encode()) if i < len(b) else dump(stop).encode(); told' bash -c 'python3 -B $0 . ; python3 -B compiler/m2/development/broken_off_test.py && python3 -B compiler/m2/editions/E4/tests/run_test.py' $SEAL
f runner-silent-refusal $E/tests/run.py 'if code == 2 and not out and not err.strip():' 'if code == 99:' bash -c 'python3 -B $0 . ; python3 -B compiler/m2/editions/E4/tests/run_test.py' $SEAL
f set $E/tests/starts.jsonl '"start":"gap03"' '"start":"gap04"' python3 -B $E/tests/run.py --check
