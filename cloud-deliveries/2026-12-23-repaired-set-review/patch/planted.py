"""planted.py TESTS EVALUATOR-FOLDER COMPILED-TREE WORK FAULTS... : plants each fault and lets the runner of TESTS judge the program. Prints the documents that notice it."""
import json,os,shutil,subprocess,sys
from pathlib import Path
import concurrent.futures as cf
T,src,tree,work=(Path(a).resolve() for a in sys.argv[1:5]); M="nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
want=set("F02 F05 F09 F15 F18 C01 C03 C04 C08 C10".split())|{"2/"+i for i in "builtin-truth case_of-else-form default-declarations form-prim-one name-parameter-repeat-plain null-as-array null-as-object offered-none reader-above reader-true schedule-definition bound-reserved-labels".split()}
F=[]
for p in sys.argv[5:]:
    for r in map(json.loads,open(p,encoding="utf-8")):
        if r["id"] in want: F.append((r["id"],r["side"],r.get("edits") or [[r["file"],r["old"],r["new"]]]))
def one(x):
    i,side,edits=x; w=work/("p-"+i.replace("/","-")); shutil.rmtree(w,ignore_errors=True)
    if side=="evaluator": shutil.copytree(src,w)
    else: shutil.copytree(tree/"compiler",w/"compiler",ignore=shutil.ignore_patterns("frozen"))
    for f,a,b in edits: t=(w/f).read_text(encoding="utf-8"); assert t.count(a)==1,(i,t.count(a)); (w/f).write_text(t.replace(a,b),encoding="utf-8")
    if side=="evaluator":
        for m in M[min(M.index(e[0].split(".")[0]) for e in edits):]:
            for s in(".mli",".ml"):
                if (w/(m+s)).exists(): subprocess.run(["ocamlopt","-linscan","-open","Compat","-w","-a","-c",m+s],cwd=w,check=True)
        subprocess.run(["ocamlopt","-o","ref","compat.cmx",*[m+".cmx" for m in M]],cwd=w,check=True)
    p=subprocess.run([sys.executable,"-I","-B",T/"run.py",side,w/"ref" if side=="evaluator" else w,"-","decided"],capture_output=True,text=True,timeout=300); shutil.rmtree(w)
    return i,side,p.returncode,sorted({l.split()[1].strip(",") for l in p.stdout.splitlines() if l.startswith("FAILED ")})
with cf.ThreadPoolExecutor(3) as x:
    for r in x.map(one,F): print(*r,flush=True)
