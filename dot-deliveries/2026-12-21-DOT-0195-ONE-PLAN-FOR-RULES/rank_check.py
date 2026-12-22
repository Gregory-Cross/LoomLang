"""Independent local field predicates for ten ranked private-record targets.

This checks their distinguishing antecedents in the frozen linear deck.
It is not a claim that an installed image contains any of the ten faults.
"""
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent

def matching(o):
    return o["observations"]["linked-exact"]["matcher"]

def rows(m):
    return [a for x in m for a in x.get("attempts",[])]

def attempts(o):
    return rows(matching(o))

def tests(o,key):
    return [t for a in attempts(o) for t in a["tests"] if t[0]==key]

def first(o,doc):
    rr=doc["program"]["definitions"]["f"]["rules"]
    return sum(all(p[0]=="var" for p in r["patterns"]) for r in rr)>=2 and matching(o)[0]["rule"]==0

def rollback(o,doc):
    return any(a["failed_position"] is not None and a["discarded"] for a in attempts(o))

def fulltag(o,doc):
    return (any(t[5]=="choice" and t[3][-1]==t[4][-1] for t in tests(o,"tag"))
            and any(x["state"]=="matched" for x in matching(o)))

def empty(o,doc):
    return any(t[-1] is False for t in tests(o,"empty"))

def recurse_first(o,doc):
    return any(t[2]>0 and t[-1]!="agree" for t in tests(o,"tag")) and any(
        len(r["patterns"])>1 for r in doc["program"]["definitions"]["f"]["rules"])

def tag_alt_cache(o,doc):
    records=tests(o,"tag")
    return any(a[1:3]==b[1:3] and a[3][:2]==b[3][:2] and a[3][2]!=b[3][2]
               and a[-1]=="alternative" and b[-1]=="agree"
               for i,a in enumerate(records) for b in records[i+1:])

def unfunded(o,doc):
    return any(a["state"]=="unreached" and a["after_phase"]=="WorkCheck" for a in matching(o))

def paid_but_stop(o,doc):
    x=o["observations"]["linked-exact"]
    return (not matching(o) and x["trace"][-1]["event"]=="call" and x["trace"][-1]["terminal"]=="Commit"
            and x["trace"][-1].get("scheduled",{}).get("after")=="commit")

def duplicate_payload(o,doc):
    p=o["observations"]["linked-exact"]["projection"]
    args=p.get("failure",{}).get("payload",{}).get("arguments",[])
    return len(args)>1 and any(v in args[i+1:] for i,v in enumerate(args))

def recursive(o,doc):
    xs=[x for x in matching(o) if x["state"]=="matched" and "callee_activation" in x]
    return (len(xs)>1 and len({x["callee_activation"] for x in xs})>1
            and len({x["rule"] for x in xs})>1
            and any(doc["program"]["definitions"]["f"]["sites"][r["body"]][0]=="call"
                    for r in doc["program"]["definitions"]["f"]["rules"]))

TESTS=(first,rollback,fulltag,empty,recurse_first,tag_alt_cache,unfunded,
       paid_but_stop,duplicate_payload,recursive)

def main():
    rs=json.loads((HERE/"RANKED-LINEAR.json").read_text())
    starts=[(a[0],a[1],json.loads((HERE/"ranked"/(a[0]+".records.json")).read_text()),
             json.loads((HERE/"ranked"/(a[0]+".json")).read_text())) for a in rs]
    for i,fn in enumerate(TESTS):
        hits=[s for s,_,o,d in starts if fn(o,d)]
        assert [starts[i][0]]==hits,(fn.__name__,hits)
        print(i+1,starts[i][1],hits[0],"unique antecedent in ranked deck")
    print("All ten targeted field controls are distinct on this bounded paper fixture; not native detections.")
if __name__=="__main__":
    main()
