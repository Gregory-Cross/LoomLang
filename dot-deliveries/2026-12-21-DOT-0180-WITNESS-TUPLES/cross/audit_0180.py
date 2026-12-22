"""Card 0180 independent read-only archive and proposed-witness audit.

No author implementation is imported or executed. Relative to common scratch.
"""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re

ROOT = Path("q0180")
BASE = ROOT / "inputs/compiler/m2/frozen/A1/addenda"
PACKET = ROOT / "delivery"
OBS = ("ordinary", "linked-exact")

def load(p):
    return json.loads(p.read_bytes())

def lines(b):
    return [json.loads(s) for s in b.splitlines()]

def verified(root, x, folder, suffix):
    p = PurePosixPath(x["path"])
    assert len(p.parts) == 2 and p.parts[0] == folder and p.suffix == suffix, p
    assert re.fullmatch(r"[A-Za-z0-9_.+-]+", p.name)
    d = (root / p).read_bytes()
    assert (len(d), sha256(d).hexdigest()) == (x["bytes"], x["sha256"]), p
    return d

def decode_result(s):
    if not isinstance(s,str):
        return s
    # A3a tagged results are outside this outcome slice. Only E2 unit-none.
    # Use a marker for the nested None content independent of author encoding.
    raw = json.loads(s.replace("option.0(⟨⟩)", "null").replace("⟨", "[").replace("⟩", "]"))
    def convert(v):
        if v is None:return {"none":[]}
        if isinstance(v,list):return [convert(x) for x in v]
        return v
    return convert(raw)

def observation(row, out, err):
    if not out:
        assert row["exit"] == 2, (row["exit"], row["source"])
        n = re.search(rb"the start has ([0-9]+) pre-entry faults", err)
        return ("multiple-grounds", int(n[1])) if n else ("document-error",)
    records = lines(out)
    assert row["exit"] == 0
    assert all(r["observer"] == row["observer"] for r in records)
    if len(records)==1 and records[0]["kind"]=="pre-entry":
        report=records[0]["report"]
        return ("pre-entry", report["category"], report["detail"])
    assert records[-1]["kind"] == "public-projection"
    assert all(r["kind"] != "public-projection" for r in records[:-1])
    return ("run", records[-1]["projection"],
            [r for r in records[:-1] if r["kind"]=="private-event"])

panel = {}
all_keys = set()
rosters = Counter()
duplicates = Counter()
for base in (BASE/"E2-A2A",BASE/"E2-A2B"):
    name = base.name
    for p in (base/"starts").glob("*.json"):
        for o in OBS:
            all_keys.add((name,p.name,o))
    for row in load(base/"CONTROLS.json")["rows"]:
        key = (name, PurePosixPath(row["source"]["path"]).name,row["observer"])
        assert key in all_keys and row["suite"]==name
        rosters[name] += 1
        signature = tuple(row[z] for z in ("source","stream","reference_stderr","exit"))
        if key in panel:
            assert panel[key][0] == signature
            duplicates[name] += 1
            continue
        orig=verified(base,row["source"],"starts",".json")
        out=verified(base,row["stream"],"streams",".jsonl")
        err=verified(base,row["reference_stderr"],"streams",".stderr")
        panel[key] = signature, orig, out, err, row
assert len(all_keys)==738 and len(panel)==731
assert rosters=={"E2-A2A":478,"E2-A2B":956}
assert duplicates=={"E2-A2A":225,"E2-A2B":478}
print("panel starts/observers",len(all_keys)//2,len(all_keys),"bound expected",len(panel),
      "metadata rows",sum(rosters.values()),"same-key reuse",sum(duplicates.values()))
print("omitted",sorted(all_keys-panel.keys()))

bpred={ (x["panel"],x["file"],x["observer"]):x
        for x in lines((PACKET/"V0-PANEL.jsonl").read_bytes()) }
recon={ (x["panel"],x["file"],x["observer"]):x
        for x in lines((PACKET/"RECONCILIATION.jsonl").read_bytes()) }
assert set(bpred)==set(recon)==all_keys
assert all(r["blind"] == bpred[k]["prediction"] for k,r in recon.items())
unavailable={k for k,p in bpred.items() if p["prediction"]["class"] in ("CAPPED","NOT RUN")}
assert unavailable <= panel.keys()
assert Counter(bpred[k]["prediction"]["class"] for k in unavailable)=={"CAPPED":16,"NOT RUN":6}
assert all((r["status"]=="UNAVAILABLE")== (k in unavailable) for k,r in recon.items())
assert all((r["status"]=="NO FROZEN OBSERVATION")== (k not in panel) for k,r in recon.items())
counts=Counter(); frozen_private=Counter(); projection_slices=Counter()
for k in sorted(panel.keys()-unavailable):
    sig,orig,out,err,row=panel[k]
    assert bpred[k]["input_sha256"]==sha256(orig).hexdigest()
    oo=observation(row,out,err)
    counts[oo[0]]+=1
    claimed=recon[k]["recorded"]
    assert claimed["class"]==oo[0], k
    if oo[0]=="multiple-grounds":
        assert claimed["count"]==oo[1], k
    if oo[0]=="pre-entry":
        assert claimed["ground"]==list(oo[1:]), k
    if oo[0]!="run":
        continue
    src=json.loads(orig)
    proj,events=oo[1:]
    remaining=[src["grant"]["W"],src["grant"]["C"]]
    where=tuple(src["selection"])
    n=0
    witness=None
    first_stop=None
    assert events
    for e in events:
        anchor=e["definition"],e["occurrence"],e["visit"]
        assert e["balances_before"]==remaining and e["committed_prefix_before"]==n, (k,anchor)
        debit=e["event_debit"]
        remaining=[remaining[i]-debit[i] for i in range(2)]
        assert e["settled"]==remaining and min(remaining)>=0, (k,anchor)
        if "commit" in e["terminal"]:
            n+=1
            assert e["terminal"]["commit"]["commit_ordinal"]==n
            if anchor==where:
                assert witness is None
                witness=(debit,remaining)
        elif "stop" in e["terminal"]:
            assert first_stop is None and e is events[-1] and debit==[0,0]
            first_stop=list(anchor)
        else:
            raise AssertionError((k,anchor))
        assert e["committed_prefix_after"]==n, (k,anchor)
        frozen_private["private_event"]+=1
        frozen_private[e["event"]]+=1
        for z in e["fragments"]:
            if z["phase"]=="Stage":
                if "slots" in z: frozen_private["staged_slots_list"]+=1
                if "accesses" in z:
                    frozen_private["stage_access_list"]+=1
                    if e["event"] in ("get","length"):
                        frozen_private["selector_stage_access_list"]+=1
    assert claimed["paid"]==n and claimed["available"]==remaining and claimed["first_stop"]==first_stop, k
    if "stop" in proj:
        assert proj["stop"]["axis"]==claimed["public"]["stop"]
    else:
        val=proj["result"]
        assert decode_result(val)==claimed["public"]["result"], k
        projection_slices["return_value"]+=1
    if k[-1]=="linked-exact":
        assert [proj["selected_debit"],proj["available"]]==claimed["public"]["sample"]
        assert (proj["selected_debit"],proj["available"])==(witness or ([0,0],remaining)), k
        projection_slices["linked_exact"]+=1
    else:
        assert "selected_debit" not in proj and "available" not in proj, k
assert counts=={"run":495,"pre-entry":50,"multiple-grounds":21,"document-error":143}
assert frozen_private["private_event"]==3632 and frozen_private["staged_slots_list"]==664 and frozen_private["selector_stage_access_list"]==188
print("comparables by archived class",dict(counts),"unavailable",len(unavailable))
print("raw event and stage counts",dict(frozen_private),"sample/value projections",dict(projection_slices))
print("Blind mismatches",[(k,r["difference"]) for k,r in recon.items() if r["status"]=="DIFF"])

w=load(PACKET/"WITNESSES.json")
orphan=w["orphan_funded_control"]
bad=orphan["negative_start"]; good=orphan["passing_start"]
def simple(d,strict):
    assert len(d["program"]["definitions"])==1 and d["program"]["entry"]=="d0"
    root=d["program"]["definitions"]["d0"]
    assert root["parameters"]==["x"] and root["root"]=="n0"
    # Locals are leaves; there are exactly zero tree edges for this fixture.
    assert all(node==["local","d0.x"] for node in root["sites"].values())
    assert len(d["offered"])==1 and type(d["pool"][d["admissions"][d["offered"][0]]]) is int
    if strict and len(root["sites"])!=1:return {"judgment":"document-error","reached":0}
    W=d["grant"]["W"]; C=d["grant"]["C"]
    if W==0:return {"judgment":"run","stop":"entry work","reached":1,"commits":0}
    if W==1:return {"judgment":"run","stop":"n0 work","reached":2,"commits":1}
    return {"judgment":"run","return":d["pool"][d["admissions"][d["offered"][0]]],
            "commits":2,"site":"d0.n0 visit 1","sample":[[1,0],[W-2,C]]}
scored_orphan=[s for s in w["survivors"] if s["id"]=="IN_IGNORE_UNREACHED_SITE"][0]
minimum=scored_orphan["smallest"]["start"]
assert simple(minimum,True)=={"judgment":"document-error","reached":0}
assert simple(minimum,False)=={"judgment":"run","stop":"entry work","reached":1,"commits":0}
assert simple(bad,True)=={"judgment":"document-error","reached":0}
assert simple(bad,False)==simple(good,True)=={"judgment":"run","return":0,"commits":2,
    "site":"d0.n0 visit 1","sample":[[1,0],[0,0]]}
assert len(minimum["pool"])==1 and len(minimum["program"]["definitions"]["d0"]["sites"])==2
print("orphan minimum",simple(minimum,True),simple(minimum,False))
print("orphan funded",simple(bad,True),simple(bad,False),"drop-only passing",simple(good,True))

mut=load(PACKET/"MUTATION-RESULTS.json")
assert len(mut["single"])==123 and len(mut["pairs"])==2
channels=Counter(); survivors=set()
for z in mut["single"]:
    c,state=z["counts"],z["first"]
    assert all(t in ("ordinary","linked-exact","frozen-private","unbound-model-record","mutant CAPPED") for t in c)
    for t,k in state.items():
        assert bool(c.get(t)) == bool(k)
        if k and t!="unbound-model-record":
            assert (k["panel"],k["file"],k["observer"]) in panel.keys()-unavailable
    if c.get("ordinary"):channels["ordinary"]+=1
    elif c.get("linked-exact"):channels["linked-exact-only"]+=1
    elif c.get("frozen-private"):channels["frozen-private-only"]+=1
    else:
        channels["no-qualified-frozen-detector"]+=1
        survivors.update(z["ids"])
assert channels=={"ordinary":78,"linked-exact-only":11,"frozen-private-only":30,"no-qualified-frozen-detector":4}
assert survivors=={s["id"] for s in w["survivors"]}
assert [s["id"] for s in w["survivors"] if s["standing"]=="fault"]==["IN_IGNORE_UNREACHED_SITE"]
print("highest channels corroborated by archived notice keys",dict(channels), sorted(survivors))

# Four focused independently priced controls of the notice channels.
def archived(file,observer,panel_name="E2-A2A"):
    k=(panel_name,file+".json",observer)
    _,_,out,err,row=panel[k]
    return observation(row,out,err)
def ev_one(at,events):
    return next(e for e in events if e["occurrence"]==at)
_,r,events=archived("B4-G11","ordinary")
assert decode_result(r["result"])==[2,5]
stage=next(s for s in ev_one("n0",events)["fragments"] if s["phase"]=="Stage")
assert stage["slots"]==["v0","v1"]
_,r,events=archived("B4-G04","ordinary")
t=ev_one("n0",events)
assert r["stop"]["axis"]=="work" and all(k>0 for k in t["deficits"])
_,r,events=archived("Call2","linked-exact")
assert r["selected_debit"]==[1,0] and r["available"]==[1,0]
assert events[-1]["settled"]==[0,0]
_,r,events=archived("MIX3","ordinary")
l=ev_one("n1",events)
assert l["event"]=="length" and l["event_debit"]==[3,2]
assert [s["phase"] for s in l["fragments"]]==["Quote","PairCheck","Hold","Stage","Commit"]
print("confirmed B4-G11 staged slots, B4-G04 primary axis, Call2 selected-vs-final, MIX3 no SizePass")

def strict_dict(pairs):
    if len({k for k,v in pairs})!=len(pairs):raise ValueError("duplicate member")
    return dict(pairs)

def reject_num(raw):
    raise ValueError("not a natural numeral")

# Independent applicability inventory: build a reverse graph and work from each
# putative orphan back toward its root. This method does not assert valid E2
# profiles, arity, scopes, uniqueness of path or document judgments.
graph_counts=Counter()
earlier=[]
for name,p in sorted({(name,p) for name,p,_ in all_keys}):
    path=BASE/name/"starts"/p
    try:
        doc=json.loads(path.read_bytes(),object_pairs_hook=strict_dict,
                       parse_constant=reject_num,parse_float=reject_num)
    except (ValueError, UnicodeError, RecursionError):
        graph_counts["source-byte-grammar-failed"]+=1
        continue
    try:
        for key,defn in doc["program"]["definitions"].items():
            vv=defn["sites"]
            root=defn["root"]
            assert vv[root]
            rev={n:set() for n in vv}
            form_leaf={"local","literal"}
            form_binary={"add","sub","get","let"}
            for n,args in vv.items():
                k=args[0]; tail=args[1:]
                if k in form_leaf and len(tail)==1:ch=()
                elif k in form_binary and len(tail)==2:ch=tail
                elif k=="tuple" and len(tail)==1 and isinstance(tail[0],list):ch=tail[0]
                elif k=="call" and len(tail)==2 and isinstance(tail[1],list):ch=tail[1]
                elif k=="length" and len(tail)==1:ch=tail
                elif k=="case" and len(tail)==3:ch=tail[2:]
                else:raise ValueError(k)
                for c in ch:rev[c].add(n)
            for site in rev:
                frontier={site}; closed=set()
                while frontier and root not in frontier:
                    closed.update(frontier)
                    frontier=set.union(*(rev[n] for n in frontier))-closed
                assert root in frontier, (name,p,key,site,"isolated orphan")
        graph_counts["each-known-site-has-path"]+=1
    except (ValueError,KeyError,IndexError,TypeError,AttributeError):
        graph_counts["other-syntax-or-resolution"]+=1
        earlier.append((name,p))
assert graph_counts=={"each-known-site-has-path":361,"source-byte-grammar-failed":4,
    "other-syntax-or-resolution":4},(dict(graph_counts),earlier)
print("reverse-subgraph orphan applicability",dict(graph_counts),"other faults",earlier)
