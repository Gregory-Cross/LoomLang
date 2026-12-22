"""Finite budget fault campaign on unchanged fixed purchases, then paper grammar."""
import copy, csv, hashlib, json, sys, types
from collections import Counter
from pathlib import Path
import model_v1 as v
import mutation_catalog as c

OBS=("ordinary","linked-exact")
FIXED=Path("../inputs/reference/ocaml/b15-program-starts.json")
CAP_CASES=1100
CAP_PURCHASES=160000
CAP_DIFFERENCE=2000
NEW=Path("proposed")
OUT=Path("campaign")

def ids(x):
    return sorted(x,key=str) if type(x) is dict else range(len(x))
def first(a,b,path=()):
    if type(a)!=type(b):
        return [list(path),a,b]
    if type(a) in (list,dict):
        keys=sorted(set(ids(a))|set(ids(b)),key=lambda k: (isinstance(k,str),k))
        for k in keys:
            in_a=(k in a if type(a) is dict else k<len(a))
            in_b=(k in b if type(b) is dict else k<len(b))
            if not (in_a and in_b):
                return [list(path+(k,)),a[k] if in_a else "<absent>",b[k] if in_b else "<absent>"]
            p=first(a[k],b[k],path+(k,))
            if p is not None: return p
        return None
    return None if a==b else [list(path),a,b]

def output(x):
    return json.dumps(x,ensure_ascii=False,separators=(",",":"))
def classify(b,z,ob):
    if b["class"]=="NOT RUN" or z["class"]=="NOT RUN":
        return ("!",first(b,z))
    if b==z:
        return (".",None)
    bap,bzp=b["public"],z["public"]
    bp={k:a for k,a in (bap or {}).items() if k!="selected"}
    zp={k:a for k,a in (bzp or {}).items() if k!="selected"}
    if b["class"]!=z["class"] or bp!=zp:
        tag="O" if ob=="ordinary" else "X"
        if (b["class"]=="document-error" or z["class"]=="document-error"): tag="D"
        return tag,first([b["class"],bp],[z["class"],zp],("public",))
    if bap!=bzp:
        return "X",first(bap,bzp,("public",))
    bq,zq=b["private"],z["private"]
    if bq is not None and zq is not None and bq.get("manifest")!=zq.get("manifest"):
        return "M",first(bq.get("manifest"),zq.get("manifest"),("private","manifest"))
    return "P",first(bq,zq,("private",))

def case(d,ob):
    given=d["grant"]
    return {"id":d["start"],"W":given.get("W"),"C":given.get("C"),"pick":d["selection"],"observer":ob}

def data():
    hand=list(json.loads(FIXED.read_text()))
    all_known=set()
    rows=[]
    for p in sorted(NEW.glob("Q*.json")):
        original=json.loads(p.read_text())
        sites=sum(len(q["sites"]) for q in original["program"]["definitions"].values())
        grants=original["grant"]
        W=grants.get("W"); C=grants.get("C")
        def add(d):
            key=(d["start"],d["grant"].get("W"),d["grant"].get("C"),tuple(d["selection"]))
            if key not in all_known:
                all_known.add(key)
                newW=d["grant"].get("W"); newC=d["grant"].get("C")
                g=(newW if newW is not None else 0,newC if newC is not None else 0)
                # Decision order is structural size, then grant sum, work, construction,
                # ID and selected site; channel order ordinary then linked is external.
                rows.append(((sites,sum(g),*g,d["start"],tuple(d["selection"])),d))
        add(original)
        if W is not None:
            for w in range(min(W,12)+1):
                for c0 in sorted({C,0}):
                    d={**original,"grant":{"W":w,"C":c0}}
                    add(d)
        if W is not None and C is not None:
            b=v.Model(original,"ordinary").run()
            for item in (b["private"] or {}).get("events",[]):
                d={**original,"selection":item["key"]}
                add(d)
        if p.name.startswith("Q25-"):
            d=copy.deepcopy(original)
            d["start"]="Q25a-omitted-control"
            d["context"]["program"]=d["start"]
            d["program"]["definitions"]["d0"]["sites"]["go"][3]={}
            add(d)
        if p.name.startswith("Q30-"):
            d=copy.deepcopy(original)
            d["start"]="Q30a-unavailable-control"
            d["context"]["program"]=d["start"]
            del d["grant"]["W"]
            add(d)
    if len(rows)>CAP_CASES:
        raise RuntimeError("program ceiling, abort rather than truncate")
    return [(d,o) for d in hand for o in OBS], [(d,o) for _,d in sorted(rows,key=lambda p:p[0]) for o in OBS]

def table():
    with Path("DEMANDS.tsv").open(newline="") as s:
        return list(csv.DictReader(s,delimiter="\t"))

def work():
    rows=table()
    desired={r["proposed isolated fault or limit"] for r in rows}
    missing=sorted(w for w in desired if not w.startswith(("OUTSIDE:","OPEN:")) and w not in c.SPEC)
    if missing: raise ValueError(("unmapped mutation IDs",missing))
    fx,nx=data()
    assert len(fx)==84
    run_count=0
    controls=(len(fx)+len(nx))*(len(c.SPEC)+1)
    if controls>CAP_PURCHASES: raise ValueError(("purchase ceiling",controls))
    baselines=[v.Model(d,o).run() for d,o in fx+nx]
    frozen=json.loads(Path("B15-PREDICTIONS-V1.json").read_text())
    assert len(frozen)==len(fx)
    # JSON-roundtrip normalizes tuples used as private source tags, not model output changes.
    assert all(json.loads(output(b))=={k:p[k] for k in ("class","public","private")} for b,p in zip(baselines,frozen))
    run_count+=len(baselines)
    near_baselines=[{"case":case(d,o),"class":b["class"],"projection":b["public"]} for (d,o),b in zip(nx,baselines[len(fx):])]
    OUT.mkdir(exist_ok=True)
    (OUT/"PAPER-PROJECTIONS.jsonl").write_text("\n".join(output(r) for r in near_baselines)+"\n")
    records={}
    results=[]
    minority=[]
    for i,(name,(intent,edits)) in enumerate(c.SPEC.items()):
        mod=types.ModuleType("variant_"+str(i))
        sys.modules[mod.__name__]=mod
        src=c.op(c.BASE,edits)
        assert src!=c.BASE
        exec(compile(src,name,"exec"),mod.__dict__)
        counts={"fixed":Counter(),"paper":Counter()}
        first_hits={"fixed":{},"paper":{}}
        witnesses={}
        fixed_vector=[]
        for j,((d,o),b) in enumerate(zip(fx+nx,baselines)):
            panel="fixed" if j<len(fx) else "paper"
            try:
                z=mod.Model(d,o).run()
            except Exception as ex:
                ch="E"; delta=[str(type(ex).__name__),str(ex)]
            else:
                ch,delta=classify(b,z,o)
            run_count+=1
            counts[panel][ch]+=1
            if panel=="fixed":
                fixed_vector.append(ch)
            if ch in ".!" or ch in first_hits[panel]:
                continue
            if len(output(delta))>CAP_DIFFERENCE:
                # A complex record-valued difference is only abbreviated in the explanatory
                # log. The run remains exact and independently reproducible.
                delta=["ABBREVIATED",output(delta)[:CAP_DIFFERENCE],hashlib.sha256(output(delta).encode()).hexdigest()]
            h={**case(d,o),"path":delta}
            first_hits[panel][ch]=h
            if panel=="paper" and ch!="E":
                witnesses[ch]=d
            if ch=="E":
                minority.append([name,panel,case(d,o),delta])
        if witnesses:
            a=OUT/"witness"
            a.mkdir(exist_ok=True)
            for ch,d in witnesses.items():
                sig=hashlib.sha256(output(d).encode()).hexdigest()[:16]
                (a/(sig+".json")).write_text(output(d)+"\n")
                first_hits["paper"][ch]["witness"]=sig+".json"
        record={"id":name,"intent":intent,**counts,"first":first_hits,"fixed_vector":"".join(fixed_vector)}
        records[name]=record
        results.append(record)
        del sys.modules[mod.__name__]
        print(name, "".join(ch for ch in "OXDMP" if ch in first_hits["fixed"]) or "none", "".join(ch for ch in "OXDMP" if ch in first_hits["paper"]) or "none", "errors",counts["fixed"]["E"]+counts["paper"]["E"],flush=True)
    (OUT/"DETAIL.jsonl").write_text("\n".join(output(r) for r in results)+"\n")
    (OUT/"ERRORS.json").write_text(output(minority)+"\n")
    summary={"fixed_starts":len(fx)//2,"paper_documents":len(nx)//2,"models_count":len(c.SPEC)+1,"all_runs":run_count,"limits":{"logical_attempts":v.MAX_EVENTS,"logical_depth":v.MAX_DEPTH,"generated_documents":CAP_CASES,"purchases":CAP_PURCHASES,"memory_MiB":1024},
             "counts":{"fixed":Counter((r["first"]["fixed"]!={}) for r in results),"paper":Counter((r["first"]["paper"]!={}) for r in results)},
             "total_model_errors":sum(r["fixed"]["E"]+r["paper"]["E"] for r in results)}
    summary["counts"]={panel:{str(k):n for k,n in value.items()} for panel,value in summary["counts"].items()}
    with (OUT/"DEMAND-COVERAGE.tsv").open("w",newline="") as s:
        cols=["id","variant_or_limit","mode","first fixed O","first fixed X","first fixed D","first fixed P","first fixed M","first paper O","first paper X","first paper D","first paper P","first paper M","fixed unchanged","paper unchanged","scope errors / NOT RUN"]
        wr=csv.writer(s,delimiter="\t",lineterminator="\n")
        wr.writerow(cols)
        def names(r,panel,ch):
            h=r.get("first",{}).get(panel,{}).get(ch)
            if h:
                return h["id"]+"("+str(h["W"])+","+str(h["C"])+")"+":"+h["observer"][0]+(":"+h["witness"] if "witness" in h else "")
            return "-"
        for key,variant in [(r["id"],r["proposed isolated fault or limit"]) for r in rows]+[("+",x) for x in c.SPEC if x not in desired]:
            r=records.get(variant)
            if r is None:
                wr.writerow([key,variant]+["-"]*(len(cols)-2))
                continue
            wr.writerow([key,variant,r["intent"]]+[names(r,p,ch) for p in ("fixed","paper") for ch in "OXDPM"]+
                       [r["fixed"]["."],r["paper"]["."],str([r["fixed"]["E"],r["fixed"]["!"],r["paper"]["E"],r["paper"]["!"]])])
    print(json.dumps(summary,sort_keys=True),flush=True)
    (OUT/"SUMMARY.json").write_text(output(summary)+"\n")
if __name__=="__main__":
    work()
