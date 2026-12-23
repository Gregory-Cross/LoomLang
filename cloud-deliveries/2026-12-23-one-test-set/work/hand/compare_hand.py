"""The desk work beside the stored decided records (observer linked-exact). python3 -B compare_hand.py SET FILE.jsonl... ; NAMES.json maps a name of the desk files to the set's."""
import json,sys
from pathlib import Path
SET=Path(sys.argv[1]); sys.path.insert(0,str(SET)); import run
suite=run.load(SET,run.sha((SET/"set.json").read_bytes())); rows={r["name"]:r for r in suite["expected"]}
alias=json.load(open(Path(__file__).with_name("NAMES.json"))) if Path(__file__).with_name("NAMES.json").exists() else {}
bad=0; kinds={}
def text(events,k):
    return None
for f in sys.argv[2:]:
    for h in map(json.loads,open(f,encoding="utf-8")):
        n=alias.get(h["name"],h["name"])
        if n not in rows: print("not in the set:",h["name"]); continue
        e=rows[n]["decided"]["linked-exact"]; d={}; raw=suite["documents"][n]
        if e["ending"]!=h["ending"]: d["ending"]=(h["ending"],e["ending"])
        elif e["exit"]==2:
            if h.get("byte"):
                at=raw.index(b"\xed")+1 if "surrogate" in h["byte"] else None
                if at is None:
                    deep=0
                    for i,c in enumerate(raw):                # no bracket stands inside a string of this document
                        deep+=(c in b"[{")-(c in b"]}")
                        if deep==65: at=i; break
                if "at byte %d "%at not in e["words"]: d["byte"]=(at,e["words"])
        else:
            L=[json.loads(x) for x in suite["records"]["decided",n,"linked-exact"].decode().split("\n") if x]
            if e["ending"]=="report":
                g={k:v for k,v in L[0]["report"].items() if k not in("detail","phase","subject")}
                if g!=h["report"]: d["report"]=(h["report"],g)
            else:
                ev=[x for x in L if x["kind"]=="private-event"]; p=L[-1]["projection"]; stop=p.get("stop",{})
                values={}
                got=dict(events=[[x["site"],x["visit"],*x["event_debit"]] for x in ev],lines=[[x["transition"],x["site"]] for x in L if x["kind"]=="private-structure"],paid=ev[-1]["committed_pair"],selected_debit=p["selected_debit"],available=p["available"],
                   result=p.get("result",[p["failure"]["payload"]["definition"],p["failure"]["payload"]["arguments"]] if "failure" in p else stop.get("cause")),requested=ev[-1]["requested"],deficits=ev[-1].get("deficits"),outstanding=(ev[-1]["terminal"].get("stop") or {}).get("outstanding_at_stop"))
                acc=L[-1]["private_projection_accesses"]; got["result_name"]=acc[0]["reference"] if "result" in p else None
                names=[fr["reference"] for x in ev for fr in x["fragments"] if fr["phase"]=="Stage" and "reference" in fr and fr["reference"][0]=="formed" and "commit" in x["terminal"] and x["event"] not in("get","local","literal","call","entry")]
                got["formed"]=len(names)
                if names!=[["formed",k+1] for k in range(len(names))]: d["names not in order"]=names
                for k,v in h.items():
                    if k=="result" and isinstance(v,dict): v=[v["definition"],v["arguments"]]
                    if k in("name","ending"): continue
                    if k=="formed": v=len(v)
                    if got[k]!=v: d[k]=(v,got[k])
        bad+=bool(d); kinds[h["ending"]]=kinds.get(h["ending"],0)+1
        print("ok    " if not d else "DIFFER",n,h["ending"],d or "")
print(sum(kinds.values()),"documents by hand,",bad,"differ; endings",kinds); sys.exit(bool(bad))
