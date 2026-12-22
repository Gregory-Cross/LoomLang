"""Bounded author-only normalized E3 desk model, not a Loom evaluator.
Reads the emitted START bytes; no repository imports or code execution.
Only the forms present in the start are modeled."""
from pathlib import Path
from collections import Counter
from dataclasses import dataclass
from copy import deepcopy
import hashlib
import json

B=Path("START.json").read_bytes()
assert B.endswith(b"\n") and len(B)<8000000
assert b"\\" not in B # no escaped strings in this start
def unique(pairs):
    o={}
    for k,v in pairs:
        assert k not in o
        o[k]=v
    return o
DOC=json.loads(B,object_pairs_hook=unique)
MAX_NODES=10000
MAX_EVENTS=4000
MAX_CALLS=128

def bits(x):
    assert type(x)==int and x>=0
    return max(1,x.bit_length())

def preflight(d):
    assert set(d)=={"batch","start","context","pool","admissions","offered","grant","declarations","program","selection","builtin_pool"}
    c=d["context"]
    assert set(c)=={"admission","admission_map","build","descriptors","export","program","schedule","scope"}
    assert c["descriptors"]=={"canonical":"K0","hash":"H0","profile":"a3b-pair"}
    assert (c["scope"],c["export"],c["schedule"])==("serial-root","b","no-external-interruption")
    assert d["declarations"]==[] and d["offered"]==["input"]
    assert set(d["admissions"])=={"input"} and set(d["grant"])=={"W","C"}
    for v in d["grant"].values(): bits(v)
    raw=d["pool"]; stack=set(); decoded={}
    def pool(k):
        assert k in raw and k not in stack
        if k in decoded: return decoded[k]
        stack.add(k); x=raw[k]
        if type(x)==int: bits(x); r=x
        elif x==["tuple",[]]: r=("tuple",)
        else:
            assert x[:4]==["case","option",2,0] and len(x)==5
            r=("case","option",2,0,pool(x[4]))
            assert r[-1]==("tuple",)
        stack.remove(k); decoded[k]=r; return r
    for k in raw: pool(k)
    assert len(set(decoded.values()))==len(decoded)
    for k in d["builtin_pool"]: assert k in decoded
    assert decoded[d["admissions"]["input"]]==0
    assert d["builtin_pool"]==["empty","none"]
    defs=d["program"]["definitions"]
    assert set(d["program"])=={"entry","definitions"}
    entry=d["program"]["entry"]
    assert len(defs[entry]["parameters"])==1
    def good(s): return type(s)==str and s and "." not in s and s!="entry"
    form_counts=Counter(); checked=[]
    for f,definition in defs.items():
        assert good(f)
        assert set(definition)=={"parameters","sites","root"}
        params=definition["parameters"]; sites=definition["sites"]
        assert params and len(set(params))==len(params)
        assert all(good(p) and p not in sites for p in params)
        seen=set()
        def walk(s,scope):
            assert good(s) and s in sites and s not in seen
            seen.add(s); node=sites[s]; tag=node[0]; form_counts[tag]+=1
            def child(k,ctx=scope): walk(k,ctx)
            if tag=="local":
                assert len(node)==2 and node[1] in scope
            elif tag=="literal":
                assert len(node)==2 and node[1] in decoded
            elif tag=="call":
                assert len(node)==3 and len(node[2])==len(defs[node[1]]["parameters"])>0
                for k in node[2]: child(k)
            elif tag=="prim":
                assert len(node)==3 and node[1] in ("compare","add","sub") and len(node[2])==2
                for k in node[2]:
                    # B14: a live primitive operand may not peel through lets to an analysis.
                    end=sites[k]
                    while end[0]=="let": end=sites[end[2]]
                    assert end[0]!="case_of"
                    child(k)
            elif tag=="let":
                assert len(node)==3
                child(node[1]); child(node[2],scope|{f+"."+s})
            elif tag=="case_of":
                assert len(node)==5 and node[2]=="order"
                child(node[1])
                numbers=[n for n,b in node[3]]
                assert len(numbers)==len(set(numbers)) and all(0<=n<3 for n in numbers)
                for j,(n,b) in enumerate(node[3]):
                    child(b,scope|{f+"."+s+".b"+str(j)})
                if node[4] is None: assert set(numbers)=={0,1,2}
                else: child(node[4])
            else: raise AssertionError(tag)
        walk(definition["root"],{f+"."+p for p in params})
        assert set(sites)==seen
        checked.extend((f,s) for s in seen)
    assert len(checked)<=MAX_NODES
    assert d["selection"]==[entry,"entry",1]
    return decoded, form_counts

@dataclass
class Obtained:
    content: object
    name: tuple
    origin: int

class Cut(Exception):
    def __init__(self,axis): self.axis=axis

class Desk:
    def __init__(self,d):
        self.d=d
        self.pool,self.forms=preflight(d)
        self.W=d["grant"]["W"]; self.C=d["grant"]["C"]
        self.defs=d["program"]["definitions"]
        self.events=[]; self.structural=[]; self.activations=[]
        self.used=set(); self.visits=Counter()
        self.names={v:(("canonical","natural-zero") if v==0 else ("pool",k)) for k,v in self.pool.items()}
        self.misses=0; self.next_activation=0; self.sample=None
    def name(self,val):
        if val not in self.names:
            self.misses+=1
            self.names[val]=("formed",self.misses)
        return self.names[val]
    def record(self,f,s,act,row,w,c,operands=(),value=None,form=False,call_target=None):
        assert len(self.events)<MAX_EVENTS
        key=(f,s); self.visits[key]+=1; v=self.visits[key]
        ev=dict(n=len(self.events)+1,definition=f,occurrence=s,visit=v,
                activation=act,row=row,requested=[w,c],before=[self.W,self.C],
                operands=[dict(value=o.content,name=o.name,origin=o.origin) for o in operands])
        if call_target is not None:
            origins=[o.origin for o in operands]
            assert all(1<=i<=len(self.events) and i not in self.used for i in origins)
            assert len(origins)==len(set(origins))
            for o in operands:
                assert self.events[o.origin-1]["outcome"]=="commit"
                assert self.events[o.origin-1]["result_name"]==o.name
                assert self.events[o.origin-1]["result_value"]==o.content
            ev["target"]=call_target
            ev["assigned_origins"]=origins
        if self.W<w or self.C<c:
            ev["outcome"]="cut"; ev["after"]=ev["before"]; ev["debit"]=[0,0]
            ev["axis"]="work" if self.W<w else "construction"
            # Only the selected axis is needed for the cut control; no
            # claim of an exact arithmetic refusal width set from this model.
            self.events.append(ev); raise Cut(ev["axis"])
        self.W-=w; self.C-=c
        ev["outcome"]="commit"; ev["after"]=[self.W,self.C]; ev["debit"]=[w,c]
        if value is not None:
            ev["interned_hit"]=value in self.names if form else None
            name=self.name(value)
            ev["result_name"]=name; ev["result_value"]=value
        if call_target is not None: self.used.update(origins)
        self.events.append(ev)
        if [f,s,v]==self.d["selection"]: self.sample=([w,c],[self.W,self.C])
        if value is not None: return Obtained(value,name,ev["n"])
        return ev["n"]
    def enter(self,f,args):
        self.next_activation+=1
        assert self.next_activation<=MAX_CALLS
        act=self.next_activation
        defn=self.defs[f]
        self.activations.append(dict(activation=act,definition=f,arguments=[o.content for o in args]))
        env={f+"."+p:o for p,o in zip(defn["parameters"],args)}
        return self.eval(f,defn["root"],act,env)
    def eval(self,f,s,act,env):
        node=self.defs[f]["sites"][s]; tag=node[0]
        if tag=="local": return self.record(f,s,act,"local.read",1,0,value=env[node[1]].content)
        if tag=="literal": return self.record(f,s,act,"literal.read",1,0,value=self.pool[node[1]])
        if tag=="let":
            o=self.eval(f,node[1],act,env)
            self.structural.append(dict(activation=act,site=f+"."+s,kind="let",origin=o.origin))
            return self.eval(f,node[2],act,env|{f+"."+s:o})
        if tag=="case_of":
            o=self.eval(f,node[1],act,env)
            assert o.content[:3]==("case","order",3)
            j=o.content[3]
            for pos,(n,b) in enumerate(node[3]):
                if j==n:
                    self.structural.append(dict(activation=act,site=f+"."+s,kind="branch",ordinal=j,body=b))
                    payload=Obtained(o.content[4],self.name(o.content[4]),o.origin)
                    return self.eval(f,b,act,env|{f+"."+s+".b"+str(pos):payload})
            self.structural.append(dict(activation=act,site=f+"."+s,kind="else",ordinal=j,body=node[4]))
            return self.eval(f,node[4],act,env)
        if tag=="call":
            args=[self.eval(f,k,act,env) for k in node[2]]
            event=self.record(f,s,act,"call.ordinary",1,0,args,call_target=node[1])
            result=self.enter(node[1],args)
            return Obtained(result.content,result.name,event)
        assert tag=="prim"
        args=[self.eval(f,k,act,env) for k in node[2]]
        x,y=[v.content for v in args]
        a,b=bits(x),bits(y); m=max(a,b); p=bits(2*(a+b+2))
        op=node[1]
        if op=="compare":
            w=a+b+3+4*p+1+(2*m if a==b else 0); c=2
            value=("case","order",3,0 if x<y else (1 if x==y else 2),("tuple",))
            row="compare.same-width" if a==b else "compare.different-width"
        else:
            assert op in ("add","sub")
            value=x+y if op=="add" else max(0,x-y)
            c=bits(value); R=m+1 if op=="add" else a
            w=a+b+R+4*p+2*(m+1); row=op+".natural"
        return self.record(f,s,act,row,w,c,args,value=value,form=True)
    def run(self, observer):
        main=self.d["program"]["entry"]; val=self.pool[self.d["admissions"]["input"]]
        proj={"public_actions":[],"later_readable_state":{}}
        try:
            inp=self.record(main,"entry",1,"top.entry",1,0,value=val)
            result=self.enter(main,[inp]); proj["result"]=result.content
        except Cut as cut:
            proj["stop"]={"axis":cut.axis}
        if observer=="linked-exact":
            pair,avail=self.sample if self.sample else ([0,0],[self.W,self.C])
            proj.update(selected_debit=pair,available=avail)
        return proj
    def stats(self):
        out=Counter(e["row"] for e in self.events)
        sums={}
        for r in out:
            sums[r]=[sum(e["debit"][axis] for e in self.events if e["row"]==r) for axis in range(2)]
        return dict(reached=len(self.events),commits=sum(e["outcome"]=="commit" for e in self.events),
                    debit=[self.d["grant"]["W"]-self.W,self.d["grant"]["C"]-self.C],
                    remaining=[self.W,self.C],counts=dict(sorted(out.items())),
                    row_debits=sums,structural=len(self.structural),activations=len(self.activations),
                    static_forms=dict(self.forms),witness_assignments=len(self.used),formations_missed=self.misses)

def main():
    a,b=Desk(DOC),Desk(DOC)
    p=a.run("ordinary"); q=b.run("linked-exact")
    assert p["result"]==q["result"]==1
    assert a.events==b.events and a.structural==b.structural
    assert q["selected_debit"]==[1,0] and q["available"]==[49999,10000]
    assert a.stats()==b.stats()
    assert a.stats()["commits"]==a.stats()["reached"]
    assert [sum(e["debit"][j] for e in a.events) for j in (0,1)]==a.stats()["debit"]
    for previous,current in zip(a.events,a.events[1:]): assert previous["after"]==current["before"]
    assert all(e["requested"]==e["debit"] for e in a.events)
    # Small negative result control: alter our own literal threshold,
    # leaving the program, recurrence and start shape alone.
    neg=deepcopy(DOC);neg["pool"]["n126"]=4
    c=Desk(neg); pn=c.run("ordinary")
    assert pn["result"]==0 and c.activations[-1]["arguments"]==[2,4,5]
    # Distinguish no completed result from false.
    cut=deepcopy(DOC);cut["grant"]["W"]=0
    d=Desk(cut); pd=d.run("linked-exact")
    assert pd=={"public_actions":[],"later_readable_state":{},"stop":{"axis":"work"},"selected_debit":[0,0],"available":[0,10000]}
    result={"start_sha256":hashlib.sha256(B).hexdigest(),"start_bytes":len(B),
            "grant":DOC["grant"],"ordinary":p,"linked_exact":q,"stats":a.stats(),
            "negative_threshold4":{"projection":pn,"stats":c.stats(),"last_activation":c.activations[-1]},
            "zero_grant":{"projection":pd,"stats":d.stats()},
            "limits":{"max_reached_per_run":MAX_EVENTS,"max_activations_per_run":MAX_CALLS,
                      "static_nodes":MAX_NODES}}
    for file,rows in [("EVENTS-1.jsonl",a.events[:667]),("EVENTS-2.jsonl",a.events[667:]),("ACTIVATIONS.jsonl",a.activations),("STRUCTURAL.jsonl",a.structural)]:
        Path(file).write_text("".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows),encoding="utf-8")
    Path("DESK.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()
