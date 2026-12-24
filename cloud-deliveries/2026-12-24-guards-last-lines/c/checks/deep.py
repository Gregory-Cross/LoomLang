"""c_deep.py CHECKER_DIR: the texts that a build prints for 130 open calls: shelf 03 to 15 under edition 4, and a1_hand. Checker beside image (built for 130) and evaluator."""
import json,sys,hashlib
from pathlib import Path
S=Path(__file__).resolve().parent; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True
import both,a1_emit,a1_bundle,checker
old=a1_bundle.bundle
def at(D):
    both.a1_bundle.bundle=lambda raw,mode,plant,fill,keep=None,depth=64: old(raw,mode,plant,fill,keep,D)
rows={r["name"]:r["start"] for r in json.loads((both.TREE/"compiler/m2/development/a1_hand.json").read_bytes())}
todo=[(n,rows[n]) for n in ("deep","half","at-the-limit","hundred","waits","pass-on")]
for l in open(S/"run9/starts.jsonl"):
    x=json.loads(l); src=json.dumps(x)[-3000:]
    if "examples/" in src and "playground" not in src.split('"seen"')[-1]:
        d=json.loads(x["raw"]) 
        if isinstance(d,dict) and "context" in d and "pool" in d and d["context"]["descriptors"]["profile"]=="a4-pair": todo.append((d["context"]["program"][:30]+" "+hashlib.sha256(x["raw"].encode()).hexdigest()[:4],d))
diff=0
for n,d in todo:
    try: t=a1_emit.emit(a1_emit.written(d),"production",depth=130)[0]; t64=a1_emit.emit(a1_emit.written(d),"production")[0]
    except ValueError as x: print(n,"| no text:",str(x)[:80]); continue
    ok,r=checker.examine(t,d,depth=130) if "depth" in checker.examine.__code__.co_varnames else checker.examine(t,d); at(130); e=both.evaluated(d,"ordinary",60); c=both.compiled(both.image(d,"production"),d,"ordinary",60)
    pre=b"#define LOOM_A1 1\n#define LOOM_A2 1\n#define LOOM_A3 1\n#define LOOM_A4 1\n#define A1_FILL 0\n#define A1_DEPTH 130\n"+t; p,_=checker.examine(pre,d); w,why=checker.examine(t,d)
    print(n,"| text differs from 64:",t!=t64,"|","yes" if ok else r.decode()[:80],"| own prefix:","yes" if p else "no","| without the depth:","yes" if w else why.decode()[:50],"| exits",c[0],e[0],"| yes is right" if ok and r==c[1]==e[1] and c[0]==0 else "| WRONG YES" if ok else "| no")
