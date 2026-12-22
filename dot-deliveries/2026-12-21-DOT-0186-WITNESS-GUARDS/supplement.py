"""Separate narrow planning controls, no changes to frozen evaluator/campaign."""
from pathlib import Path
from types import ModuleType
import hashlib,json,sys
from model_v1 import Model
from mutation_catalog import BASE,op,run_stop

def doc(key):
    p=next(Path("proposed").glob(key+"-*.json"))
    return json.loads(p.read_text())

def narrow(name,d,orig,changed,fields):
    text=op(BASE,[(fields,orig,changed)])
    new=ModuleType("extra")
    sys.modules["extra"]=new
    exec(compile(text,name,"exec"),new.__dict__)
    data={}
    for o in ("ordinary","linked-exact"):
        b=Model(d,o).run()
        a=new.Model(d,o).run()
        assert a["public"]!=b["public"],(name,o)
        data[o]={"baseline":b["public"],"variant":a["public"]}
    del sys.modules["extra"]
    return {"name":name,"first":d["start"],"W":d["grant"]["W"],"C":d["grant"]["C"],"selection":d["selection"],"outcomes":data}

cl='        p={"definition":f,"args":[content(x.val) for x in args],"held":[],"kind":kind}'
data=[]
for key,kind in [("Q04","guard"),("Q13","result")]:
    data.append(narrow("phantom-held-"+kind,doc(key),cl,cl.replace('"held":[]','"held":([args[0].ref] if kind=='+repr(kind)+' else [])'),"failure"))
d=doc("Q13")
after='\n            if e.public.get("failure",{}).get("kind")=="result":\n                self.sample=None'
# This fault affects only exact; verify correct ordinary as a separate control.
text=op(BASE,[("run",run_stop,run_stop+after)])
new=ModuleType("extra")
sys.modules["extra"]=new
exec(compile(text,"drop linked sample on rejected result","exec"),new.__dict__)
b=Model(d,"ordinary").run(); a=new.Model(d,"ordinary").run()
assert a==b
b=Model(d,"linked-exact").run(); a=new.Model(d,"linked-exact").run()
assert b["public"]["selected"]["debit"]==[1,0] and a["public"]["selected"]["debit"]==[0,0]
data.append({"name":"lose-history-on-rejected-result","first":d["start"],"W":d["grant"]["W"],"C":d["grant"]["C"],
             "selection":d["selection"],"outcomes":{"ordinary":"identical","linked-exact":{"baseline":b["public"],"variant":a["public"]}}})
for W,C,axis,deficits in ((4,0,"work",[3,2]),(7,1,"construction",[0,1]),(7,2,"work",[1,0])):
    d=doc("Q18")
    d["grant"]={"W":W,"C":C}
    b=Model(d,"linked-exact").run()
    p=next(e for e in b["private"]["events"] if e["kind"]=="case")
    assert b["public"]["stop"]==axis
    if C<2:
        assert p["phases"]==["Quote","PairCheck"] and not p["committed"] and p["deficit"]==deficits and p["hold"]==[0,0]
    else:
        assert p["committed"] and p["debit"]==[3,2] and p["after"]==[0,0]
    data.append({"name":"paircheck-"+str(W)+"-"+str(C),"first":d["start"],"W":W,"C":C,
          "selection":d["selection"],"purchased":b["public"],"formation":p,"last_attempt":b["private"]["events"][-1]})
Path("campaign/SUPPLEMENT.json").write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n")
print("PASS three independent supplemental faults (six variant comparisons) and three exact case-quote controls")
