"""Helper of the places review: short documents and short printing. Author: the reviewer."""
import sys, json, os
S=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, S+"/rev/checks")
from runner import run, envelope
NEW=S+"/build-new/evaluator"; BASE=S+"/build-base/evaluator"
POOL={"two":2,"one":1,"zero":0,"nine":9,"empty":["tuple",[]],"pair":["tuple",["two","one"]],"some2":["case","option",2,1,"two"],"some":["case","option",2,1,"empty"],"lt":["case","order",3,0,"empty"]}
def doc(defs,inp="two",W=9999,C=9999,L=9999,sched=None,pool={},sel=None,decl=[],entry="main"):
    d=dict(pool={**POOL,**pool},declarations=decl,admissions={"i":inp},offered=["i"],grant=dict(W=W,C=C,L=L),program=dict(entry=entry,definitions=defs),selection=sel)
    if sched: d["context"]={"schedule":{"selection":sched[0],"after":sched[1],"cause":"x"}}
    return d
def D(ps,root=None,sites=None,rules=None):
    d=dict(parameters=ps.split(),sites=sites)
    if rules is not None: d["rules"]=[dict(patterns=p,body=b) for p,b in rules]
    else: d["root"]=root
    return d
def go(d,profile="a4-live",image=NEW,observer="ordinary"):
    d=json.loads(json.dumps(d))
    if profile!="a4-live": d["grant"].pop("L",None)
    return run(image,envelope(d,profile=profile),observer)
def show(title,d,profile="a4-live",image=NEW,verbose=False,observer="ordinary"):
    rc,ls,err,raw=go(d,profile,image,observer)
    print("==",title,"rc",rc,err.strip()[:200])
    for l in ls:
        if verbose: print(json.dumps(l,ensure_ascii=False)); continue
        k=l.get("kind")
        if k=="public-projection": print("   PROJ",json.dumps(l["projection"],ensure_ascii=False),"largest",l.get("largest_alive")); continue
        if "transition" in l:
            print("   .",l["transition"],l["site"],{x:(l[x] if not (x=="selection" and isinstance(l[x],dict)) else l[x]["kind"]) for x in ("visit","selection","phase","activation","callee_activation","stop") if x in l}); continue
        if "fragments" not in l and "quote" not in l: print("   ?",json.dumps(l)[:600]); continue
        fr=l["fragments"]; lc=[f for f in fr if f["phase"]=="LiveCheck"]
        s=" ".join(f["phase"] for f in fr)
        print("   ",l.get("site"),"v",l.get("visit"),"act",l.get("activation"),l["phase"],"req",l.get("requested"),"def",l.get("deficits"),"debit",l.get("event_debit"),
          ("V%s R%s g%s d%s"%(lc[0]["values"],lc[0]["rooms"],lc[0]["growth"],lc[0]["deficit"]) if lc else "-"),"["+s+"]",json.dumps(l["terminal"].get("stop")) if l["terminal"].get("stop") else "")
    return rc,ls
