"""plant.py REPO BUILT FAULTS OUT_E OUT_C : builds each fault. Reuses the same rules as the source lists: an old text occurs once (in its line if a line is given)."""
import concurrent.futures as cf, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path
MODULES = "nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
def edited(root, r):
    texts = {}
    for e in r["edits"]:
        f=e[0]; t=texts.get(f) or (root/f).read_bytes().decode()
        if len(e)==3:
            assert t.count(e[1])==1,(f,t.count(e[1]),e[1][:60]); at=t.index(e[1]); old,new=e[1],e[2]
        elif "offset" in r: at=r["offset"]; old,new=e[2],e[3]
        else:
            n,old,new=e[1:]; start=0
            for _ in range(n-1): start=t.index("\n",start)+1
            end=t.find("\n",start); line=t[start:end]
            at=t.index(old,start); assert at<=end,(f,n,old[:60])
        assert t[at:at+len(old)]==old,(f,old[:60],t[at:at+40])
        texts[f]=t[:at]+new+t[at+len(old):]
    if r.get("sha256"):
        h=hashlib.sha256(next(iter(texts.values())).encode()).hexdigest()
        assert h==r["sha256"],"postimage differs from the list's"
    return texts
def evaluator(r,built,out):
    d=out/r["id"]
    if (d/"ref").exists(): return
    shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True); texts=edited(built,r); first=min(MODULES.index(f.split(".")[0]) for f in texts)
    for p in built.iterdir():
        if p.suffix in (".cmi",".cmx",".o",".mli",".ml"): os.symlink(p,d/p.name)
    for f,t in texts.items(): (d/f).unlink(); (d/f).write_bytes(t.encode())
    for m in MODULES[first:]:
        mli=(d/(m+".mli")).exists()
        for s in ((".mli",) if mli else ())+(".ml",):
            for e in (".cmi",) if s==".mli" else (".cmx",".o")+(() if mli else (".cmi",)): (d/(m+e)).unlink(missing_ok=True)
            p=subprocess.run(["ocamlopt","-open","Compat","-w","-a","-c",m+s],cwd=d,capture_output=True,text=True)
            if p.returncode: raise RuntimeError(p.stderr[-500:])
    p=subprocess.run(["ocamlopt","-o","ref","compat.cmx",*[m+".cmx" for m in MODULES]],cwd=d,capture_output=True,text=True)
    if p.returncode: raise RuntimeError(p.stderr[-500:])
    for p in list(d.iterdir()):
        if p.name!="ref": p.unlink()
def compiled(r,repo,out):
    d=out/r["id"]
    if d.exists(): return
    texts=edited(repo/"compiler/m2",r); shutil.copytree(repo/"compiler",d/"compiler",ignore=shutil.ignore_patterns("fixtures","derived","frozen","editions","*.exe","receipts"))
    for f,t in texts.items():
        (d/"compiler/m2"/f).write_bytes(t.encode())
        if f.endswith(".py"): compile(t,f,"exec")
if __name__=="__main__":
    repo,built,faults,oe,oc=map(lambda x:Path(x).resolve(),sys.argv[1:6]); rows=[json.loads(l) for l in open(faults)]
    if len(sys.argv)>6: rows=[r for r in rows if re.match(sys.argv[6],r["side"])]
    def one(r):
        try:
            if r["side"]=="compiled": compiled(r,repo,oc)
            else: evaluator(r,built,oe)
        except Exception as e: return r["id"],repr(e)[:300]
    with cf.ThreadPoolExecutor(4) as p: bad=[x for x in p.map(one,rows) if x]
    print(len(rows),"faults",len(bad),"not planted"); [print(*b) for b in bad]
