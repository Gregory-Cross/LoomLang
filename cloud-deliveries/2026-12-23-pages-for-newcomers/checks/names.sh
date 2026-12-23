cd ~/n; q=../w/LoomLang/reference/ocaml/linux-quickstart.py; python3 $q old build >/dev/null; cp -r old new; cd new; patch -s -p1 < /tmp/names.patch || exit 1
for m in $(python3 -B -c "import runpy;print(*runpy.run_path('/home/visitor/w/LoomLang/reference/ocaml/run.py')['MODULES'])"); do [ -f $m.mli ] && ocamlopt -open Compat -c $m.mli; ocamlopt -open Compat -c $m.ml || exit 1; o="$o $m.cmx"; done; ocamlopt -o evaluator compat.cmx $o; cd ..
for f in first times no-solution; do for e in old new; do python3 $q $e run ../w/LoomLang/docs/start/$f.json | head -2; cp $e/record.jsonl $f.$e; done
python3 - $f <<'P'
import json,sys
a,b=[[json.loads(l) for l in open(f"{sys.argv[1]}.{e}")] for e in("old","new")]
def strip(x): return {k:strip(v) for k,v in x.items() if k!="interned"} if isinstance(x,dict) else [strip(v) for v in x] if isinstance(x,list) else x
print(sys.argv[1],"lines",len(a),len(b),"bytes equal",a==b,"equal without interned",[strip(x) for x in a]==[strip(x) for x in b], "interned count in line 4:",json.dumps(a[3]).count("interned"), json.dumps(b).count("interned"))
P
done
for r in *.new; do python3 ../w/LoomLang/docs/start/read_record.py $r | tail -1; done
