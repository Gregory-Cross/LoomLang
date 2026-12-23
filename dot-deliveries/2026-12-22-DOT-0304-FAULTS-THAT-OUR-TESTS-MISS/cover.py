"""Prior-bank search and measured-pool cover; uses independently frozen baseline captures."""
import argparse, collections, json, pathlib, time, math, resource
from pathlib import Path
import runner as r

def all_rows(a):
    return r.unpack(a.delivery/"MUTATIONS.json")+r.unpack(a.delivery/"SUPPLEMENT-MUTATIONS.json")+r.unpack(a.delivery/"UNIT-MUTATIONS.json")
def args_parse():
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["prior","cover"])
    for x in ("prepared","base","prefix","delivery","work","lock","prior"):
        p.add_argument("--"+x,type=Path,required=True)
    a=p.parse_args()
    for x in ("prepared","base","prefix","delivery","work","lock","prior"):setattr(a,x,getattr(a,x).resolve())
    resource.setrlimit(resource.RLIMIT_AS,(r.MEM,r.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(r.CAP+1,r.CAP+1))
    return a

def load_matrix(a,row):
    path=a.work/"matrix"/(row["id"]+".json")
    return r.unpack(path) if path.exists() else None

def original_difference(result):
    return any(x["id"].startswith("E3-") and any(k not in ("=","U") for k in x["codes"]) for x in result["matrix"])

def prior_search(a):
    prior,pbase=r.prior_bank(a)
    new_entries=r.bank(a.prepared,a.delivery)
    original_base=r.baseline(a,new_entries)
    exp=r.unpack(a.delivery/"SUPPLEMENT-PREDICTION.json")
    raw=r.bind(a.delivery/"new-docs"/(exp["id"]+".json"),exp["sha256"])
    new_entries.append(dict(id=exp["id"],bank="new",raw=raw,key=r.start_key(raw),sha=r.sha(raw),bytes=len(raw)))
    for x in r.unpack(a.work/"supplement-baseline.json"):original_base[x["id"],x["observer"]]=x["capture"]
    by={x["id"]:x for x in new_entries}
    verified={(x["id"],x["observer"]) for name in ("new-validation.json","supplement-validation.json") for x in r.unpack(a.work/name) if not x["compare"]}
    out=a.work/"prior-matrix";out.mkdir(exist_ok=True)
    for row in all_rows(a):
        result=load_matrix(a,row)
        if result is None or result["compile"]["status"]!="built":continue
        dst=out/(row["id"]+".json")
        if dst.exists():continue
        exe=a.work/"variants"/(row["id"]+".exe")
        existing={x["id"]:x["codes"] for x in result["matrix"]}
        # Before certifying E3 coverage, reject cap/delivery statuses, even if
        # the original raw-status comparison noticed them.
        with r.lock(a.lock):
            e3notice=any(name.startswith("E3-") and any(k in "PRD" for k in codes) for name,codes in existing.items())
            if not e3notice:
                for name,codes in existing.items():
                    if not name.startswith("E3-"):continue
                    for i,k in enumerate(codes):
                        if k!="E":continue
                        obs=r.OBS[i];item=by[name]
                        status=r.stat_capture(exe,item["raw"],item["key"],obs)
                        if status["exit"] not in (3,4,None) and status["exit"]>=0 and r.compare(original_base[name,obs],status)=="E":
                            e3notice=True;break
                    if e3notice:break
            if e3notice:continue
            if exp["id"] not in existing:
                matrix,examples=r.evaluate_entries(exe,[by[exp["id"]]],original_base)
                existing[exp["id"]]=matrix[0]["codes"]
            candidates=[]
            for name,codes in existing.items():
                if not name.startswith("N"):continue
                for i,k in enumerate(codes):
                    obs=r.OBS[i]
                    if (name,obs) not in verified or k not in "PRDE":continue
                    if k=="E":
                        item=by[name];status=r.stat_capture(exe,item["raw"],item["key"],obs)
                        if status["exit"] in (3,4,None) or status["exit"]<0 or r.compare(original_base[name,obs],status)!="E":continue
                    candidates.append((by[name]["bytes"],name,obs));break
            cutoff=min(candidates) if candidates else None
            admitted_prior=[x for x in prior if cutoff is None or x["bytes"]<=cutoff[0]]
            matrix=[];examples=[]
            for item in admitted_prior:
                got,wits=r.evaluate_entries(exe,[item],pbase)
                codes=list(got[0]["codes"])
                for w in wits:
                    if w["actual"]["exit"] in (3,4) or (w["actual"]["exit"] is not None and w["actual"]["exit"]<0):
                        codes[r.OBS.index(w["observer"])]="U"
                    else:examples.append(w)
                matrix.append(dict(id=item["id"],codes="".join(codes)))
                if examples:break
        r.dump(dst,dict(id=row["id"],matrix=matrix,witnesses=examples,cutoff_verified_new=cutoff,
                       eligible=len(admitted_prior),total_prior=len(prior),unknown_cells=sum(x["codes"].count("U") for x in matrix)))
        print(row["id"],"prior searched",len(matrix),"eligible",len(admitted_prior),"cutoff",cutoff,"notices",[(x["id"],x["category"]) for x in examples],flush=True)


def measured_candidates(a):
    entries=r.bank(a.prepared,a.delivery);base=r.baseline(a,entries)
    exp=r.unpack(a.delivery/"SUPPLEMENT-PREDICTION.json")
    raw=r.bind(a.delivery/"new-docs"/(exp["id"]+".json"),exp["sha256"])
    entries.append(dict(id=exp["id"],bank="new",raw=raw,key=r.start_key(raw),sha=r.sha(raw),bytes=len(raw)))
    for x in r.unpack(a.work/"supplement-baseline.json"):base[x["id"],x["observer"]]=x["capture"]
    for prediction_file in sorted(a.delivery.glob("ADAPTIVE-*-PREDICTIONS.json")):
        part=prediction_file.name.split("-")[1]
        result_file=a.work/("adaptive"+part+"-results.json")
        if not result_file.exists():continue
        actual=r.unpack(result_file)
        for e in r.unpack(prediction_file):
            raw=r.bind(a.delivery/"new-docs"/(e["id"]+".json"),e["sha256"])
            captures={x["observer"]:x for x in actual if x["id"]==e["id"]}
            if set(captures)!=set(r.OBS) or any(x["prediction_difference"] for x in captures.values()):
                continue
            entries.append(dict(id=e["id"],bank="adaptive",raw=raw,key=r.start_key(raw),sha=r.sha(raw),bytes=len(raw)))
            for obs,row in captures.items():base[e["id"],obs]=row["baseline"]
    prior,pbase=r.prior_bank(a)
    chosen=set()
    for p in (a.work/"prior-matrix").glob("*.json"):
        x=r.unpack(p)
        chosen.update(w["id"] for w in x["witnesses"])
    for x in prior:
        if x["id"] in chosen:
            entries.append(x)
            for o in r.OBS:base[x["id"],o]=pbase[x["id"],o]
    return entries,base

def exact_cover(docsets,universe,nodecap=200000,seconds=20):
    # Remove duplicate and dominated covers, retaining compact representative.
    uniq={}
    for key,bits in sorted(docsets.items()):
        if bits:uniq.setdefault(bits,key)
    candidates=sorted([(k,bits) for bits,k in uniq.items()],key=lambda x:(-x[1].bit_count(),x[0]))
    nondom=[]
    for key,bits in candidates:
        if not any(bits & ~t == 0 for _,t in nondom):nondom.append((key,bits))
    # greedy upper bound
    remain=universe;greedy=[]
    while remain:
        key,bits=max(nondom,key=lambda x:((x[1]&remain).bit_count(),-len(x[0]),x[0]))
        if not bits&remain:raise ValueError("universe outside candidates")
        greedy.append(key);remain &= ~bits
    best=list(greedy);path=[];memo={};nodes=0;stopped=False
    bitlist=[1<<n for n in range(universe.bit_length()) if universe>>n&1]
    options={bit:[i for i,(_,mask) in enumerate(nondom) if mask&bit] for bit in bitlist}
    ts=time.monotonic()
    def lower(rem):
        if not rem:return 0
        maxcov=max((bits&rem).bit_count() for _,bits in nondom)
        lb=(rem.bit_count()+maxcov-1)//maxcov
        packed=set();p=0
        for bit in sorted((b for b in bitlist if rem&b),key=lambda b:len(options[b])):
            op=set(options[bit])
            if not packed&op:packed|=op;p+=1
        return max(lb,p)
    root_lb=lower(universe)
    def dfs(rem):
        nonlocal nodes,stopped,best
        nodes+=1
        if nodes>=nodecap or time.monotonic()-ts>=seconds:stopped=True;return
        if not rem:
            if len(path)<len(best):best=path.copy()
            return
        if len(path)+lower(rem)>=len(best):return
        prior=memo.get(rem)
        if prior is not None and prior<=len(path):return
        memo[rem]=len(path)
        bit=min((b for b in bitlist if rem&b),key=lambda b:len(options[b]))
        opts=sorted(options[bit],key=lambda i:(-(nondom[i][1]&rem).bit_count(),nondom[i][0]))
        for i in opts:
            key,mask=nondom[i];path.append(key);dfs(rem&~mask);path.pop()
            if stopped:return
    if universe:dfs(universe)
    return dict(selected=best,greedy=greedy,root_lower_bound=root_lb,proved_optimum=not stopped or root_lb==len(best),nodes=nodes,nondominated_candidates=len(nondom),seconds=round(time.monotonic()-ts,3),node_cap=nodecap,time_cap=seconds)

def valid_code(c):return c not in ("=","U","B","F","?") # signals/caps not proof witnesses
def cover(a):
    entries,baselines=measured_candidates(a);by={x["id"]:x for x in entries}
    rows=all_rows(a)
    out=a.work/"cross-matrix";out.mkdir(exist_ok=True)
    matrices={}
    for row in rows:
        initial=load_matrix(a,row)
        if initial is None or initial["compile"]["status"]!="built":continue
        exe=a.work/"variants"/(row["id"]+".exe")
        existing={x["id"]:x["codes"] for x in initial["matrix"]}
        path=out/(row["id"]+".json")
        extras=[x for x in entries if x["id"] not in existing]
        if path.exists():cross=r.unpack(path)
        else:
            with r.lock(a.lock):
                matrix,wits=r.evaluate_entries(exe,extras,baselines)
            cross=dict(id=row["id"],matrix=matrix,witnesses=wits[:10])
            r.dump(path,cross)
        existing.update({x["id"]:x["codes"] for x in cross["matrix"]})
        matrices[row["id"]]=existing
    # Sanity check all status-only differences before using as conclusive cover.
    # A memory/storage incomplete or fatal run is never treated as a proof witness.
    status_dir=a.work/"status-recheck";status_dir.mkdir(exist_ok=True)
    for mid,mat in matrices.items():
        exe=a.work/"variants"/(mid+".exe")
        path=status_dir/(mid+".json")
        if path.exists():fixes=r.unpack(path)
        else:
            fixes=[]
            cases=[(name,i) for name,codes in mat.items() for i,c in enumerate(codes) if c in ("E","F")]
            with r.lock(a.lock):
                for name,i in cases:
                    obs=r.OBS[i];item=by[name]
                    actual=r.stat_capture(exe,item["raw"],item["key"],obs)
                    code=r.compare(baselines[name,obs],actual)
                    if actual["exit"] in (3,4) or (actual["exit"] is not None and actual["exit"]<0):code="U"
                    fixes.append(dict(id=name,i=i,c=code,actual_exit=actual["exit"],problem=actual["problem"],sha=actual["sha"]))
            r.dump(path,fixes)
        for x in fixes:
            codes=list(mat[x["id"]]);codes[x["i"]]=x["c"];mat[x["id"]]="".join(codes)
    mutant_ids=sorted(matrices)
    docsets={x["id"]:0 for x in entries}
    # Explicit comparator correction: four linked analysis documents produce two grounds.
    # Their ordinary predictions already passed. Keep original failed predictions separately.
    for n,mid in enumerate(mutant_ids):
        for name,codes in matrices[mid].items():
            if any(valid_code(x) for x in codes):docsets[name]|=1<<n
    universe=0
    for bits in docsets.values():universe|=bits
    solution=exact_cover(docsets,universe)
    witness={};notices={}
    for n,mid in enumerate(mutant_ids):
        candidates=[x for x in entries if docsets[x["id"]]>>n&1]
        if not candidates:continue
        chosen=min(candidates,key=lambda x:(x["bytes"],x["id"]))
        if not original_difference(load_matrix(a,{"id":mid})):
            # Smallest selected compound evidence from all measured candidates.
            code=matrices[mid][chosen["id"]]
            obs=next(o for o,c in zip(r.OBS,code) if valid_code(c))
            with r.lock(a.lock):actual=r.stat_capture(a.work/"variants"/(mid+".exe"),chosen["raw"],chosen["key"],obs)
            witness[mid]=dict(id=chosen["id"],input_sha256=chosen["sha"],bytes=chosen["bytes"],observer=obs,
                              baseline=baselines[chosen["id"],obs],actual=actual,code=r.compare(baselines[chosen["id"],obs],actual))
    for d in solution["selected"]:
        notices[d]=[mid for n,mid in enumerate(mutant_ids) if docsets[d]>>n&1]
    r.dump(a.work/"COVER.json",dict(solution=solution,mutants=mutant_ids,covered=universe.bit_count(),
                                   survivors=[mid for n,mid in enumerate(mutant_ids) if not universe>>n&1],
                                   selected_notices=notices,smallest_measured=witness,
                                   matrices=matrices,doc_ids=[x["id"] for x in entries]))
    print("cover",solution,"covered",universe.bit_count(),"/",len(mutant_ids),flush=True)

if __name__=="__main__":
 a=args_parse()
 if a.mode=="prior":prior_search(a)
 else:cover(a)
