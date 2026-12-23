"""twelve.py EVALUATOR-FOLDER MISSED-FAULTS DOCUMENTS WORK PAGE-PROGRAM : what the new refusals answer, and which of the twelve faults left open by the first review they see."""
import json,shutil,subprocess,sys,threading
from pathlib import Path
src,faults,docs,work,deskdir=(Path(a).resolve() for a in sys.argv[1:6]); sys.path.insert(0,str(deskdir)); import desk
M="nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split(); D={p.stem:p.read_bytes()[:-1] for p in sorted(docs.glob("*.json"))}; OBS=("ordinary","linked-exact")
def ask(ref,raw,o):
    try: d=json.loads(raw); k=d["batch"]+"/"+d["start"]
    except ValueError: k="x/x"
    p=subprocess.run([ref,k,o,"program-stdin",str(len(raw))],input=raw,capture_output=True,timeout=20); return p.returncode,p.stdout,p.stderr
def main():
    want={(n,o):ask(src/"ref",r,o) for n,r in D.items() for o in OBS}
    for n,r in D.items():
        a,m=desk.answer(r,OBS[0]); c,out,err=want[n,OBS[0]]
        print(n,"| evaluator:",c,out.decode()[:0]+(json.loads(out)["report"]["cause"] if c==0 else err.decode().strip()),"| from the page:",{k:a[k] for k in("ending","byte","reason","cause") if k in a}, "report equal" if c==0 and (a.get("line","").encode()==out) else "")
    ids="builtin-truth case_of-else-form default-declarations form-prim-one name-parameter-repeat-plain null-as-array null-as-object offered-none reader-above reader-true schedule-definition".split()
    for r in map(json.loads,open(faults)):
        if r["id"].split("/")[-1] not in ids: continue
        w=work/"build"; shutil.rmtree(w,ignore_errors=True); shutil.copytree(src,w)
        for f,a,b in r["edits"]: t=(w/f).read_text(); assert t.count(a)==1; (w/f).write_text(t.replace(a,b))
        for m in M[min(M.index(e[0].split(".")[0]) for e in r["edits"]):]:
            for s in(".mli",".ml"):
                if (w/(m+s)).exists(): subprocess.run(["ocamlopt","-linscan","-open","Compat","-w","-a","-c",m+s],cwd=w,check=True)
        subprocess.run(["ocamlopt","-o","ref","compat.cmx",*[m+".cmx" for m in M]],cwd=w,check=True)
        got={k:ask(w/"ref",D[k[0]],k[1]) for k in want}
        print(r["id"],"seen by",sorted({k[0]+("" if got[k][:2]!=want[k][:2] else " (words only)") for k in want if got[k]!=want[k]}))
threading.stack_size(512*1024*1024); t=threading.Thread(target=main); t.start(); t.join()
