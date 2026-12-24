"""How many programs of the sets has the theorem? Each start document is emitted, and `textcheck` is asked, the old one and the new one.
usage: cover.py TREE EVALUATOR OUT OLD-textcheck NEW-textcheck"""
from image import *
import subprocess, collections, glob
OUT=Path(sys.argv[3]); OUT.mkdir(exist_ok=True)
sets={"the shelf (examples)":"examples/*/*.json","docs/start":"docs/start/**/*.json","E3 tests/documents":"compiler/m2/editions/E3/tests/documents/*.json",
 "E3 mixed, prices, gaps, derived":"compiler/m2/editions/E3/[mpgd][ireae][xiapr][ecsi]*/*.json","second set":"contrib/second-set/documents/*.json"}
seen={}
for name,g in sets.items():
    for f in sorted(glob.glob(str(TREE/g),recursive=True)):
        b=Path(f).read_bytes()
        try: d=json.loads(b); ok="program" in d and "definitions" in d["program"]
        except Exception: ok=False
        if not ok: continue
        if "context" not in d:    # a program of the shelf: the rest of a start document from its first input
            e=d["program"]["entry"]; one=json.loads((Path(f).parent/"input-1.json").read_bytes()); x=one["data"]
            c=start({},"r"); d=dict(c,program=d["program"],declarations=d["declarations"],builtin_pool=d["builtin_pool"],grant=one["grant"],
                pool=dict(d["pool"],input=1),selection=[e,d["program"]["definitions"][e].get("root","r"),1])
        i=len(seen); 
        try: t=emit(raw(d),"production")[0]
        except (Exception,SystemExit) as e: seen[f]=(name,None,str(e)[:60]); continue
        (OUT/f"{i}.json").write_bytes(raw(d)); (OUT/f"{i}.c").write_bytes(t); seen[f]=(name,i,"")
(OUT/"list").write_text("".join(f"{OUT}/{i}.json {OUT}/{i}.c\n" for _,i,_ in seen.values() if i is not None))
def ask(p):
    r=subprocess.run([p,OUT/"list"],capture_output=True,text=True,errors="replace").stdout
    return {int(l.rsplit("/",1)[1][:-2]):l.rsplit(" ",1)[0] for l in r.splitlines() if l.endswith(".c")}
old,new=ask(sys.argv[4]),ask(sys.argv[5])
key=lambda f:json.dumps([json.loads(Path(f).read_bytes()).get(k) for k in ("program","declarations")],sort_keys=True)
for name in sets:
    fs=[f for f in seen if seen[f][0]==name]; em=[f for f in fs if seen[f][1] is not None]
    a=[f for f in em if old[seen[f][1]]=="accepted"]; b=[f for f in em if new[seen[f][1]]=="accepted"]
    n=lambda l:f"{len(l)} ({len({key(f) for f in l})})"
    print(f"{name}: documents {n(fs)}, with a text {n(em)}, before {n(a)}, now {n(b)}")
    print("    why not:",dict(collections.Counter(new[seen[f][1]] for f in em if f not in b).most_common(12)))
    if len(b)<30: print("    ",[f.split("/")[-2]+"/"+Path(f).name for f in b])
em=[f for f in seen if seen[f][1] is not None]
print("all: documents (programs), with a text:",n(em),"before:",n([f for f in em if old[seen[f][1]]=="accepted"]),"now:",n([f for f in em if new[seen[f][1]]=="accepted"]))
print("no text:",collections.Counter((v[0],v[2]) for v in seen.values() if v[1] is None).most_common(14))
print("not read:",collections.Counter((seen[f][0],json.loads(Path(f).read_bytes())["context"]["descriptors"]["profile"]) for f in em if new[seen[f][1]]=="not read"))
import os
if os.environ.get("KINDS"):
    for f in em:
        if new[seen[f][1]]!="accepted": continue
        d=json.loads(Path(f).read_bytes()); df=list(d["program"]["definitions"].values())[0]
        k={v[0] if v[0]!="prim" else v[1] for v in df["sites"].values()}; t=(OUT/f"{seen[f][1]}.c").read_text()
        print(len(k),"shared" if "first[]" in t else "-",len(df["sites"]),len(t),"/".join(f.split("/")[-2:]),sorted(k))
