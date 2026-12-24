"""a_right.py TREE CORPUS K N: digest of the printed text, or the refusal, of every start found in any json or jsonl of CORPUS's compiler/ and reference/ and examples/, both modes, and of starts with odd names."""
import copy, hashlib, json, sys
from pathlib import Path
T,C,K,N=Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); sys.path[:0]=[str(T/"compiler/m2/machine")]; sys.dont_write_bytecode=True; sys.setrecursionlimit(20000)
import a1_emit
docs={}
def find(x):
    if isinstance(x,dict):
        if "program" in x and "context" in x and "pool" in x: docs.setdefault(json.dumps(x).encode()+b"\n",None); return
        for y in x.values(): find(y)
    elif isinstance(x,list):
        for y in x: find(y)
for top in ("compiler","reference","examples"):
    for p in sorted((C/top).rglob("*.json*")):
        raw=p.read_bytes()
        for part in (raw.splitlines() if p.suffix==".jsonl" else [raw]):
            try: x=json.loads(part)
            except Exception: docs.setdefault(bytes(part)+b"\n",None); continue
            find(x)
base=next(json.loads(r) for r in docs if b'"a4-pair"' in r and b'"rules"' not in r and json.loads(r)["program"]["entry"]=="d")
odd=['','NULL','0','"','\\','},','{"entry",','",NULL,','é漢😀','a,b','};','\n','static const node nodes[]={','=\u2028','\\101','/*','x'*5000]
for n in odd:
    for bad in (0,1):
        for only in (0,1):
            d=copy.deepcopy(base); defs={n or "":dict(parameters=[n+"p"],root=n+"r",sites={n+"r":["case","none",0,n+"a"],n+"a":["literal",n+"l"]} if bad else {n+"r":["local",f"{n}.{n}p"]})}
            if not only: defs[n+"zz"]=dict(parameters=["q"],root="s",sites=dict(s=["literal",n+"l"]))
            d["program"]=dict(entry=n,definitions=defs); d["pool"][n+"l"]=7; d["declarations"]=[[n+"c",2]] if not set(n)&set('.(),') else []; d["selection"]=[n,"entry",1]
            docs.setdefault(json.dumps(d,ensure_ascii=False).encode()+b"\n",None)
for i,raw in enumerate(docs):
    if i%N!=K: continue
    for mode in ("production","development"):
        try: r=hashlib.sha256(a1_emit.emit(raw,mode)[0]).hexdigest()
        except Exception as e: r=f"{type(e).__name__} {e}"[:120]
        print(i,mode,r)
