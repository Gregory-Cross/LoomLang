"""Run the four plans against the immutable sequential baseline."""
import argparse,collections,hashlib,itertools,json
from pathlib import Path
from reference import evaluate
from starts import fixed,population,SEED,CASES,N,T,C,P,V,E,offer
from plans import PLANS

HERE=Path(__file__).resolve().parent
OBS=("ordinary","linked-exact")

def compact(o,sort=True):
    return (json.dumps(o,ensure_ascii=False,separators=(",",":"),sort_keys=sort,allow_nan=False)+"\n").encode()
def sha(o):
    return hashlib.sha256(compact(o)).hexdigest()
def access(r,kind):
    ms=[a for a in r.get("matcher",[]) if "accesses" in a]
    r=[(a["site"],a["callee_activation"],a["accesses"]) for a in ms]
    if kind=="strict":
        return r
    return [(site,act,[["header" if op.endswith("header") else op,p,d,v]
                     for op,rule,p,d,v in a]) for site,act,a in r]
def logical(x):
    return {**x,"matcher":[{k:v for k,v in m.items() if k!="accesses"} for m in x.get("matcher",[])]}
def get_read_len(r):
    return sum(len(a.get("accesses",[])) for a in r.get("matcher",[]))
def trigger(r):
    key=next((x for x in ("result","stop","failure") if x in (r.get("projection") or {})),r["status"])
    return key
def diff(x,y):
    if x==y:
        return None
    for i,p in enumerate(itertools.zip_longest(x,y)):
        if p[0]!=p[1]:
            return [i,*p]
    raise AssertionError("unreachable diff")
def shape(o):
    f=o["program"]["definitions"].get("f")
    hs=[r["patterns"] for r in f["rules"]] if f else []
    def count(p):
        return 1+sum(count(i) for i in p[3]) if p[0]=="con" else 1
    k=len(hs[0]) if hs else 0
    return len(hs),k,sum(count(p) for row in hs for p in row)
def lens(o):
    return sum(len(f["sites"]) for f in o["program"]["definitions"].values())
def orderkey(o,obs):
    return len(compact(o,False)), lens(o),o["start"],OBS.index(obs)

def corpus(inputs):
    old=json.loads((inputs/"reference/ocaml/b14-program-starts.json").read_bytes())
    frozen_old={row["id"]:row for row in map(json.loads,(HERE/"B14-LINEAR.jsonl").read_text().splitlines())}
    for o in old:
        yield "B14",o, {b:frozen_old[o["start"]]["observations"][b] for b in OBS}
    frozen_random={row[0]:row for row in map(json.loads,(HERE/"SEEDED-LINEAR.jsonl").read_text().splitlines())}
    for d in population():
        row=frozen_random[d["start"]]
        assert row[1]==hashlib.sha256(compact(d,False)).hexdigest(),d["start"]
        yield "seeded-E3",d,{o:row[j] for j,o in enumerate(OBS,2)}
    for _,_,d in fixed():
        label=d["start"]
        row=json.loads((HERE/"ranked"/(label+".records.json")).read_text())
        yield "ranked-E3",d,row["observations"]

def report(inp):
    stats={}
    discrep=[]
    minima={}
    power={}
    for pool,d,seal in corpus(inp):
        for observer in OBS:
            seq=evaluate(d,observer)
            frozen=seal[observer]
            if pool=="seeded-E3":
                assert [seq["status"],sha(seq),get_read_len(seq)]==frozen,d["start"]
            else:
                assert compact(seq)==compact(frozen),d["start"]
            for plan,chooser in PLANS.items():
                alt=evaluate(d,observer,chooser)
                k=(pool,observer,plan)
                s=stats.setdefault(k,collections.Counter())
                s["runs"]+=1
                s["source_paid_matchers"]+=sum("accesses" in a for a in seq.get("matcher",[]))
                s["source_unreached_matchers"]+=sum(a["state"]=="unreached" for a in seq.get("matcher",[]))
                s["source_reads"]+=get_read_len(seq)
                s["plan_reads"]+=get_read_len(alt)
                for metric,r in (("source",seq),("plan",alt)):
                    for m in r.get("matcher",[]):
                        for a in m.get("attempts",[]):
                            for row in a["tests"]:
                                s[metric+"_logical_"+row[0]]+=1
                        for read in m.get("accesses",[]):
                            kind=read[0].replace("-","_")
                            s[metric+"_physical_"+kind]+=1
                s["source_"+trigger(seq)]+=1
                pr=seq.get("projection")==alt.get("projection")
                charge=all(seq.get(i)==alt.get(i) for i in ("paid","commits","final","assignments","trace"))
                logic=logical(seq)==logical(alt)
                source_access=access(seq,"strict")
                test_access=access(alt,"strict")
                fact_src=access(seq,"fact")
                fact_alt=access(alt,"fact")
                ph=source_access==test_access
                paths=fact_src==fact_alt
                fewer=get_read_len(alt)<get_read_len(seq)
                more=get_read_len(alt)>get_read_len(seq)
                s.update(public_diff=int(not pr),paid_or_event_diff=int(not charge),
                         logical_diff=int(not logic),attributed_access_diff=int(not ph),
                         ordered_path_fact_diff=int(not paths),fewer_reads=int(fewer),
                         more_reads=int(more),equal_reads=int(not (fewer or more)))
                if pr and charge and logic and ph:
                    continue
                if not (pr and charge and logic):
                    tag="logical-or-public"
                    delta=[logical(seq),logical(alt)]
                elif not paths:
                    tag="fewer" if fewer else "more" if more else "same-count-reordered-or-changed"
                    delta=diff(fact_src,fact_alt)
                else:
                    tag="attribution-only"
                    delta=diff(source_access,test_access)
                row=[pool,d["start"],observer,plan,tag,get_read_len(seq),get_read_len(alt),
                     sha(seq),sha(alt)]
                discrep.append(row)
                order=orderkey(d,observer)
                rkey=(pool,plan,tag)
                # Minimum in frozen named corpus with an explicit cost/order key.
                if rkey not in minima or minima[rkey][0]>order:
                    minima[rkey]=(order,{"row":row,"first_changed_activation_access":delta,
                                        "offer":d,"shape":shape(d)})
                smaller=(shape(d),order)
                if rkey not in power or power[rkey][0]>smaller:
                    power[rkey]=(smaller,{"row":row,"offer":d,"shape":shape(d)})
    rows=[{"population":k[0],"observer":k[1],"plan":k[2],**dict(value)}
          for k,value in stats.items()]
    return {"seed":SEED,"seeded_rule_sets":CASES,"cells":rows,"difference_rows":len(discrep),
            "minima":{"/".join(k):v for k,(_,v) in minima.items()},
            "shape_minima":{"/".join(k):v for k,(_,v) in power.items()}},discrep

def small_witnesses():
    """Structural separations; no claim to choose E3 wire bytes."""
    w={}
    # No physical tag savings are possible with one inspected position/one
    # constructor test. Two reached heads and one position are enough.
    xs=[C("a",0,E)]
    h=[[P("a",1)],[P("a",0)]]
    # One failed head with two positions already lets a prefetched later
    # constructor read occur where the reference does none.
    q=[[P("a",0),P("a",0)]]
    vals=[N(5),C("a",0,E)]
    # One parameter is enough if a later entirely unreached head wants it.
    z=[[V("x")],[P("a",0)]]
    for key,h,a in (("lazy-shared-tag",h,xs),("tree-late-position",q,vals),
                    ("tree-unchosen-head",z,xs)):
        d=offer("small-"+key,h,a)
        states={"linear":evaluate(d)}
        states.update({k:evaluate(d,select=v) for k,v in PLANS.items()})
        assert all(logical(x)==logical(states["linear"]) for x in states.values())
        w[key]={"offer":d,"records":states}
    return w

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("inputs",type=Path)
    cli.add_argument("--verify",action="store_true")
    a=cli.parse_args()
    result,diffrows=report(a.inputs)
    data={
        "COMPARISON.json":compact(result),
        "MINIMAL-CONTROLS.json":compact(small_witnesses()),
    }
    # Keep each complete difference-ledger shard small enough for ordinary
    # publication/review tools. Original first-freeze files remain fixed.
    for i in range(0,len(diffrows),750):
        data[f"differences/{i//750+1:02d}.jsonl"]=b"".join(compact(x) for x in diffrows[i:i+750])
    (HERE/"differences").mkdir(exist_ok=True)
    for name,b in data.items():
        if a.verify:
            assert (HERE/name).read_bytes()==b,f"replay drift {name}"
        else:
            (HERE/name).write_bytes(b)
    print("Cells, each relative to linear:")
    for row in result["cells"]:
        print(json.dumps(row,sort_keys=True))
    print(f"{len(diffrows)} differing plan/purchase rows; complete index and smallest tested witnesses sealed.")

if __name__=="__main__":
    main()
