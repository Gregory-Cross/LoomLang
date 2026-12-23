"""matrix.py SOURCES FAULTS OUT WORK PART/PARTS FOLDER... : plants each evaluator fault in SOURCES (evaluator with the decided names), builds it and asks it every document of the
folders under both observers. Writes for each fault the documents whose exit, record or words of refusal differ from the unchanged evaluator's (first letter w: only the words)."""
import concurrent.futures as cf,json,time,shutil,subprocess,sys
from pathlib import Path
src,faults,out,work=map(Path,sys.argv[1:5]); part,parts=map(int,sys.argv[5].split("/")); docs={}
for d in sys.argv[6:]:
    for p in sorted(Path(d).glob("*.json")): docs[p.stem]=p.read_bytes().rstrip(b"\n")
def ask(ref,raw,o):
    try: d=json.loads(raw); k=d["batch"]+"/"+d["start"]; k.encode()
    except Exception: k="x/x"
    try: p=subprocess.run([ref,k,o,"program-stdin",str(len(raw))],input=raw,capture_output=True,timeout=20)
    except subprocess.TimeoutExpired: return ("late",)
    return p.returncode,p.stdout,p.stderr
def every(ref): return {(n,o):ask(ref,r,o) for n,r in docs.items() for o in ("ordinary","linked-exact")}
M="nat json json_in probe_switch core resolved_graph arithmetic program admission driver".split()
def build(d,edits):
    """SOURCES is already built; only the modules from the first changed one on are compiled again."""
    shutil.rmtree(d,ignore_errors=True); d.mkdir(parents=True); texts={}
    for f,a,b in edits:
        t=texts.get(f) or (src/f).read_text(); assert t.count(a)==1,"old text %d times"%t.count(a); texts[f]=t.replace(a,b)
    first=min([M.index(f.split(".")[0]) for f in texts] or [len(M)])
    for p in src.iterdir():
        if p.suffix in (".ml",".mli",".cmi",".cmx",".o") and not (p.suffix in (".cmi",".cmx",".o") and p.stem in M[first:]) and p.name not in texts: (d/p.name).symlink_to(p.resolve())
    for f,t in texts.items(): (d/f).write_text(t)
    def run(*a):
        p=subprocess.run(["ocamlopt",*a],cwd=d,capture_output=True,text=True); assert not p.returncode,p.stderr[-200:]
    for m in M[first:]:
        for s in (".mli",".ml"):
            if (d/(m+s)).exists(): run("-linscan","-open","Compat","-w","-a","-c",m+s)
    run("-o","ref","compat.cmx",*[m+".cmx" for m in M]); return d/"ref"
base=every(build(work/"none",[]))
def one(r):
    d=work/r["id"].replace("/","-")
    try:
        got=every(build(d,r["edits"])); strong=sorted({k[0] for k in base if got[k][:2]!=base[k][:2]}); weak=sorted({k[0] for k in base if got[k]!=base[k]}-set(strong))
        return dict(id=r["id"],title=r["title"],seen=strong+["w:"+x for x in weak])
    except AssertionError as e: return dict(id=r["id"],title=r["title"],error=str(e))
    finally: shutil.rmtree(d,ignore_errors=True)
rows=[r for r in map(json.loads,open(faults,encoding="utf-8")) if r["side"]=="evaluator"][part::parts]
with cf.ThreadPoolExecutor(2) as x, open(out,"w") as g:
    for r in x.map(one,rows): g.write(json.dumps(r,ensure_ascii=False)+"\n"); g.flush()
print(len(rows),"faults",len(docs),"documents")
