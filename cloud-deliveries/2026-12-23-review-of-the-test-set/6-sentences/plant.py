"""python3 -B plant.py SOURCES FAULTS SCRATCH SET [ID...] : for each fault (jsonl: id, n = line in sample.jsonl, breaks, edits [file, old, new], documents)
copies SOURCES (evaluator sources with the decided names), edits, rebuilds with ocamlopt, runs SET/run.py decided on the named documents, then on the whole set.
Writes one line per fault: which named documents noticed, which didn't, how many of the whole set did."""
import json,re,shutil,subprocess,sys,concurrent.futures as cf
from pathlib import Path
src,faults,scr,sett=map(lambda p:Path(p).resolve(),sys.argv[1:5]); only=sys.argv[5:]
M="nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
def build(d):
    def c(*a):
        p=subprocess.run(["ocamlopt","-open","Compat","-w","-a",*a],cwd=d,capture_output=True,text=True)
        if p.returncode: raise SystemExit("%s: %s"%(d.name,p.stderr[-900:]))
    subprocess.run(["ocamlopt","-c","compat.ml"],cwd=d,check=True)
    for m in M:
        if (d/(m+".mli")).exists(): c("-c",m+".mli")
        c("-c",m+".ml")
    subprocess.run(["ocamlopt","-o","ref","compat.cmx",*[m+".cmx" for m in M]],cwd=d,check=True)
def run(d,names):
    p=subprocess.run([sys.executable,"-B",sett/"run.py","evaluator",d/"ref","-","decided",*names],capture_output=True,text=True,timeout=300)
    bad=set(re.findall(r"^(?:DIFFERS|FAILED|WRONG)\S*\s+(\S+)",p.stdout,re.M)); return p.stdout,bad
def one(f):
    d=scr/f["id"]; shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True)
    for p in src.iterdir():
        if p.suffix in(".ml",".mli"): shutil.copy(p,d)
    for file,old,new in f["edits"]:
        t=(d/file).read_text(); assert t.count(old)==1,(f["id"],t.count(old),old); (d/file).write_text(t.replace(old,new))
    build(d); out,_=run(d,[]); (d/"out.txt").write_text(out)
    return f,out
if __name__=="__main__":
    fs=[json.loads(l) for l in open(faults)]; fs=[f for f in fs if not only or f["id"] in only]
    names={p.stem for p in (sett/"documents").iterdir()}
    with cf.ThreadPoolExecutor(4) as x:
        for f,out in x.map(one,fs):
            bad={m for m in re.findall(r"[A-Za-z0-9@_\-]+",out) if m in names}
            print(json.dumps({"id":f["id"],"n":f["n"],"breaks":f["breaks"],"noticed":[n for n in f["documents"] if n in bad],"not_noticed":[n for n in f["documents"] if n not in bad],"whole_set":len(bad),"others":sorted(bad-set(f["documents"]))[:4]},ensure_ascii=False),flush=True)
