"""Bounded logical ticket model. No actual storage ownership or runtime code.
SOURCE basis E3 EDITION 19-55,59-71,114-126; PI 109-135,210-222.
PROPOSED owner ledger conventions: see HOLDERS.md. Only healthy normal and allowance
cuts. The value store is a mathematical catalogue of immutable keys until teardown.
"""
from collections import defaultdict
from itertools import combinations
import json

KINDS = "P L F T C A B V R".split()
# Stable holder roles. M11 tests a phase-only bookkeeping discrepancy.
MUTATIONS = {
 "M01":"entry local retain omitted", "M02":"local read result retain omitted",
 "M03":"let move destination retain omitted", "M04":"let exit debit omitted",
 "M05":"finished operand destination retain omitted", "M06":"second equal argument retain omitted",
 "M07":"second equal tuple field retain omitted", "M08":"case slot teardown debit omitted",
 "M09":"rule variable retain omitted", "M10":"arm exit debit doubled",
 "M11":"earlier operand debit moved before sibling evaluation (restored at real release)",
 "M12":"pending call argument cut cleanup debit omitted"
}
class Cut(Exception):
    def __init__(self, item): self.item=item
class Failure(Exception):
    def __init__(self, d, refs): self.d=d; self.refs=refs

def bits(x): return max(1,x.bit_length())
def pairs(owners):
    groups=defaultdict(list)
    for token,kind,value in owners:
        groups[value].append((kind,token))
    for value, group in groups.items():
        for (k,a),(j,b) in combinations(group,2):
            yield tuple(sorted((k,j))),value,a,b

class Eval:
    def __init__(self, doc, grant, mutation=None, save_trace=True):
        self.doc=doc
        self.grant=tuple(grant); self.remaining=list(grant)
        self.mutation=mutation; self.save_trace=save_trace
        self.names={}; self.keys={}
        self.poolnames={}; self.counter=1
        self.live={}; self.ledger=defaultdict(int); self.seq=0; self.tnum=0
        self.trace=[]; self.intervals={}; self.owner_history=[]; self.pair_first={}
        self.reached=[]; self.paid=[]; self.visits=defaultdict(int); self.activation=0
        self.diff=None; self.diff_steps=0; self.early=set(); self.designated=set()
        self.event_cap=200; self.action_cap=10000
        self.capture_pair_live_at_cut=[]

    def snapshot(self, action, site, changes):
        self.seq+=1
        if self.seq>self.action_cap: raise AssertionError("action cap")
        counts=defaultdict(int)
        for k,v in self.live.values(): counts[v]+=1
        mismatch={k:[counts[k],self.ledger[k]] for k in set(counts)|set(self.ledger) if counts[k]!=self.ledger[k]}
        if mismatch:
            self.diff_steps+=1
            if self.diff is None: self.diff={"step":self.seq,"action":action,"site":site,"counts":mismatch}
        if self.mutation is None: assert not mismatch,(action,site,mismatch)
        live=[(t,k,v) for t,(k,v) in self.live.items()]
        for kp,v,t1,t2 in pairs(live):
            if kp not in self.pair_first: self.pair_first[kp]={"step":self.seq,"site":site,"value":v,"tickets":[t1,t2],"action":action}
        if self.save_trace:
            self.trace.append({"step":self.seq,"site":site,"action":action,"changes":changes,
                 "owner_counts":dict(sorted(counts.items())),"ledger_counts":{k:v for k,v in sorted(self.ledger.items()) if v},
                 "remaining":self.remaining[:]})
        return live

    def new(self, kind, ref, tag):
        self.tnum+=1
        token=f"{kind}{self.tnum}"
        return token,kind,ref,tag

    def edit(self, action, site, adds=(), drops=()):
        """Adds/drops atomic in the logical owner map. Mutations affect only independent counts."""
        delta=[]; initial=dict(self.live)
        for t,k,v,tag in adds:
            assert t not in self.live and v in self.names
            self.live[t]=(k,v)
            self.intervals[t]={"kind":k,"value":v,"start":self.seq+1,"start_site":site,"start_action":action}
            skip=(self.mutation=="M01" and tag=="entry" or
                  self.mutation=="M02" and tag=="local-read" or
                  self.mutation=="M03" and tag=="let-bound" or
                  self.mutation=="M05" and tag=="operand" or
                  self.mutation=="M06" and tag=="argument" and any(kk=="A" and vv==v for kk,vv in initial.values()) or
                  self.mutation=="M07" and tag=="field-alias" or
                  self.mutation=="M09" and tag=="rule-bind")
            if not skip:self.ledger[v]+=1
            delta.append(["+",t,k,v,tag])
        for t,tag in drops:
            assert t in self.live,(t,tag)
            k,v=self.live.pop(t)
            self.intervals[t].update(end=self.seq+1,end_site=site,end_action=action)
            skip=(self.mutation=="M04" and tag=="let-exit" or
                  self.mutation=="M08" and tag=="payload-teardown" or
                  self.mutation=="M12" and tag=="argument-cut")
            if t in self.early: skip=True; self.early.remove(t)
            if not skip: self.ledger[v]-= 2 if self.mutation=="M10" and tag=="arm-exit" else 1
            delta.append(["-",t,k,v,tag])
        self.snapshot(action,site,delta)

    def retain(self,kind,ref,tag,site):
        t=self.new(kind,ref,tag);self.edit("retain-"+tag,site,[t]);return t[0]
    def ref(self,t): return self.live[t][1]
    def move(self,t,kind,tag,site):
        v=self.ref(t);u=self.new(kind,v,tag);self.edit("move-"+tag,site,[u],[(t,"move")]);return u[0]
    def drop(self,t,tag,site):self.edit("drop-"+tag,site,[],[(t,tag)])
    def atom(self, site, action):self.snapshot(action,site,[])
    def make_name(self,key,label=None,seed=False):
        if key in self.keys:return self.keys[key],True
        if label is None:label="formed:"+str(self.counter);self.counter+=1
        self.keys[key]=label;self.names[label]=key
        adds=[]
        if seed:adds.append(self.new("P",label,"pool"))
        if key[0]=="t":
            seen=set()
            for c in key[1:]:
                adds.append(self.new("T",c,"field-alias" if c in seen else "field"));seen.add(c)
        elif key[0]=="c":adds.append(self.new("C",key[3],"payload"))
        if adds:self.edit("install-seed" if seed else "install-key",label,adds)
        return label,False
    def seed(self):
        # Starts use small decimal naturals, all compound labels actually rooted.
        todo=set(self.doc["pool"])
        while todo:
            before=len(todo)
            for l in sorted(todo):
                v=self.doc["pool"][l]
                if isinstance(v,int):
                    key=("n",v); name="canonical:natural-zero" if v==0 else "pool:"+l
                elif v[0]=="tuple":
                    if not all(x in self.poolnames for x in v[1]): continue
                    key=("t",*(self.poolnames[x] for x in v[1]));name="pool:"+l
                else:
                    assert v[0]=="case" and len(v)==5
                    if v[4] not in self.poolnames:continue
                    key=("c",v[1],v[3],self.poolnames[v[4]]);name="pool:"+l
                ref,hit=self.make_name(key,name,seed=True)
                assert not hit
                self.poolnames[l]=ref;todo.remove(l)
            assert len(todo)<before,"cycle"
        self.empty,_=self.make_name(("t",),"builtin:empty-tuple",seed=True)
        self.none,_=self.make_name(("c","option",0,self.empty),"builtin:none",seed=True)
    def content(self,r):
        k=self.names[r]
        if k[0]=="n":return k[1]
        if k[0]=="t":return ["tuple",*[self.content(v) for v in k[1:]]]
        return ["case",k[1],k[2],self.content(k[3])]
    def h(self,r):
        k=self.names[r];return bits(k[1]) if k[0]=="n" else 1
    def visit(self,d,o):
        self.visits[(d,o)]+=1;return self.visits[(d,o)]
    def paid_event(self,d,o,a,q,tag,refs=(),arg_suppliers=()):
        v=self.visit(d,o)
        if len(self.reached)>=self.event_cap:raise AssertionError("priced event cap")
        before=self.remaining[:]
        cumulative=[x-y for x,y in zip(self.grant,before)]
        item={"site":d+"."+o,"visit":v,"activation":a,"row":tag,"request":list(q),"before":before,
                 "prefix":cumulative,"refs":list(refs),"suppliers":list(arg_suppliers),
                 "alive":[[t,k,r] for t,(k,r) in self.live.items()]}
        self.reached.append(item)
        ds=[max(0,x-y) for x,y in zip(q,before)]
        if any(ds):
            item.update(terminal="refusal",axis="W" if ds[0] else "C",model_deficits=ds,debit=[0,0])
            self.capture_pair_live_at_cut=sorted(set(kp for kp,_,_,_ in pairs(item["alive"])))
            self.atom(item["site"],"refusal")
            raise Cut(item)
        self.remaining=[y-x for x,y in zip(q,before)]
        item.update(terminal="commit",debit=list(q),after=self.remaining[:])
        self.paid.append(item)
        self.atom(item["site"],"payment-microstep-before-destination")
        return len(self.paid)
    def operand_seq(self,d,sites,a,env,kind):
        ts=[]; suppliers=[]
        for s in sites:
            if self.mutation=="M11" and kind=="F" and ts:
                t=ts[-1]
                self.ledger[self.ref(t)]-=1
                self.early.add(t)
                self.snapshot("early-debit",d+"."+s,[])
            t,supplier=self.eval_site(d,s,a,env)
            ts.append(self.move(t,kind,"argument" if kind=="A" else "operand",d+"."+s))
            suppliers.append(supplier)
        return ts,suppliers
    def result(self,ref,tag,site,supplier):
        return self.retain("R",ref,tag,site),supplier
    def match(self,pat,r):
        if pat[0]=="var":return {pat[1]:r}
        k=self.names[r]
        if k[0]!="c" or k[1]!=pat[1] or k[2]!=pat[2]:return None
        if not pat[3]:return {} if k[3]==self.empty else None
        return self.match(pat[3][0],k[3])

    def eval_site(self,d,o,a,env):
        n=self.doc["program"]["definitions"][d]["sites"][o];op=n[0];site=d+"."+o
        if op in ("local","literal"):
            ref=self.ref(env[n[1]]) if op=="local" else self.poolnames[n[1]]
            p=self.paid_event(d,o,a,(1,0),op,[ref])
            return self.result(ref,op+"-read",site,p)
        if op=="let":
            t,p=self.eval_site(d,n[1],a,env)
            b=self.move(t,"L","let-bound",site)
            out=self.eval_site(d,n[2],a,{**env,site:b})
            self.drop(b,"let-exit",site);return out
        if op=="case_of":
            assert self.doc["context"]["descriptors"]["profile"]=="a3b-pair"
            self.visit(d,o);self.atom(site,"analysis-enter")
            t,s=self.eval_site(d,n[1],a,env);k=self.names[self.ref(t)]
            if k[0]!="c" or k[1]!=n[2]:
                r=self.result(self.none,"structural-none",site,s)
                self.drop(t,"subject-exit",site);return r
            for i,(j,bod) in enumerate(n[3]):
                if j==k[2]:
                    b=self.retain("B",k[3],"arm-bind",site)
                    self.drop(t,"subject-exit",site)
                    out=self.eval_site(d,bod,a,{**env:site+".b"+str(i):b})
                    self.drop(b,"arm-exit",site);return out
            self.drop(t,"subject-exit",site)
            return self.eval_site(d,n[4],a,env)
        if op=="call":
            ts,ss=self.operand_seq(d,n[2],a,env,"A");rs=[self.ref(t) for t in ts]
            assert all(x is not None for x in ss) and len(ss)==len(set(ss)) and not set(ss)&self.designated
            self.designated.update(ss)
            p=self.paid_event(d,o,a,(1,0),"call",rs,ss)
            target=n[1];defn=self.doc["program"]["definitions"][target]
            self.activation+=1;ca=self.activation
            if "root" in defn:
                args=[self.new("L",r,"parameter") for r in rs]
                self.edit("call-transfer",site,args,[(t,"argument-transfer") for t in ts])
                body_env={target+"."+pn:x[0] for pn,x in zip(defn["parameters"],args)}
                out,supplier=self.eval_site(target,defn["root"],ca,body_env)
                for b in reversed(args):self.drop(b[0],"parameter-exit",site)
                return out,p
            assert self.doc["context"]["descriptors"]["profile"]=="a3b-pair"
            for i,ru in enumerate(defn["rules"]):
                sub={}
                for pat,r in zip(ru["patterns"],rs):
                    x=self.match(pat,r)
                    if x is None:break
                    assert not set(x)&set(sub)
                    sub.update(x)
                else:
                    bs=[self.new("V",r,"rule-bind") for r in sub.values()]
                    if bs:self.edit("rule-acquire",site,bs)
                    self.edit("rule-transfer",site,[],[(t,"argument-transfer") for t in ts])
                    out,supplier=self.eval_site(target,ru["body"],ca,{target+".r"+str(i)+"."+k:b[0] for k,b in zip(sub,bs)})
                    for b in reversed(bs):self.drop(b[0],"rule-exit",site)
                    return out,p
            raise Failure(target,rs)
        if op in ("tuple","case","prim","length","get"):
            children=n[1] if op=="tuple" else [n[3]] if op=="case" else n[2] if op=="prim" else n[1:]
            ts,_=self.operand_seq(d,children,a,env,"F");rs=[self.ref(t) for t in ts]
            h=[self.h(r) for r in rs];key=None;ref=None
            if op=="tuple":
                key=("t",*rs);q=(sum(h)+len(h)+1,len(h)+1);row="tuple.form"
            elif op=="case":
                key=("c",n[1],n[2],rs[0]);q=(h[0]+2,2);row="case.form"
            elif op=="length":
                k=self.names[rs[0]]
                if k[0]=="t":
                    x=len(k)-1;key=("n",x);q=(1+bits(x),bits(x));row="length.tuple"
                else:ref=self.none;q=(h[0]+1,0);row="length.wrong-kind"
            elif op=="get":
                k,l=(self.names[r] for r in rs)
                if k[0]=="t" and l[0]=="n" and l[1]<len(k)-1:
                    ref=k[1+l[1]];q=(2+bits(l[1]),0);row="get.inside"
                else:
                    ref=self.none;q=(sum(h)+1,0);row="get.outside" if k[0]=="t" and l[0]=="n" else "get.wrong-kind"
            else:
                k,l=(self.names[r] for r in rs);prim=n[1]
                if k[0]!="n" or l[0]!="n":
                    ref=self.none;q=(sum(h)+1,0);row=prim+".wrong-kind"
                else:
                    x,y=k[1],l[1];aa,bb=bits(x),bits(y);m=max(aa,bb);p0=bits(2*(aa+bb+2))
                    if prim=="add":z=x+y;key=("n",z);q=(aa+bb+3*(m+1)+4*p0,bits(z));row="add.natural"
                    elif prim=="sub":z=max(0,x-y);key=("n",z);q=(aa+bb+aa+4*p0+2*(m+1),bits(z));row="sub.natural"
                    else:key=("c","order",0 if x<y else 1 if x==y else 2,self.empty);q=(aa+bb+4+4*p0+(2*m if aa==bb else 0),2);row="compare.same-width" if aa==bb else "compare.different-width"
            p=self.paid_event(d,o,a,q,row,rs)
            hit=None
            if key is not None:ref,hit=self.make_name(key)
            self.paid[-1].update(result_name=ref,interned=hit)
            out=self.result(ref,"produced",site,p)
            for t in reversed(ts):self.drop(t,"operand-exit",site)
            return out
        raise AssertionError(op)
    def run(self):
        self.seed(); d=self.doc["program"]["entry"];defn=self.doc["program"]["definitions"][d]
        self.activation=1
        try:
            admitted=self.poolnames[self.doc["admissions"][self.doc["offered"][0]]]
            self.paid_event(d,"entry",1,(1,0),"entry",[admitted])
            b=self.retain("L",admitted,"entry",d+".entry")
            t,p=self.eval_site(d,defn["root"],1,{d+"."+defn["parameters"][0]:b})
            self.drop(b,"entry-exit",d+".entry")
            self.outcome={"kind":"return","name":self.ref(t),"value":self.content(self.ref(t))}
            self.atom("terminal","project-return")
        except Cut as c:
            self.outcome={"kind":"stop","axis":c.item["axis"],"site":c.item["site"],"visit":c.item["visit"]}
            # PI 218: unwind controlled cut holders before projecting axis.
            for t,(k,r) in reversed(list(self.live.items())):
                if k not in "PTC": self.drop(t,"argument-cut" if k=="A" else "terminal-cleanup","terminal")
            self.atom("terminal","project-cut")
        except Failure as f:
            self.outcome={"kind":"failure","definition":f.d,"arguments":[self.content(r) for r in f.refs],"held":[]}
            self.atom("terminal","project-failure")
        # The internal microsteps are not physical/native publication boundaries.
        # Symbolic sampled record. Not a native/wire encoding.
        sel=self.doc["selection"]
        selected=next((e for e in self.paid if e["site"]==sel[0]+"."+sel[1] and e["visit"]==sel[2]),None)
        self.sample=[selected["debit"],selected["after"]] if selected else [[0,0],self.remaining[:]]
        # Controlled terminal cleanup: logical tickets reverse insertion, then model store teardown.
        for t,(k,r) in reversed(list(self.live.items())):
            if k not in "PTC": self.drop(t,"argument-cut" if k=="A" and self.outcome["kind"]=="stop" else "terminal-cleanup","terminal")
        # Distinguish surviving store counts from final teardown. Store order is proposed, not a spec claim.
        self.store_live=list(self.live.items()); self.atom("terminal","store-remains")
        for t,(k,r) in reversed(list(self.live.items())):
            self.drop(t,"payload-teardown" if k=="C" else "store-teardown","teardown")
        assert not self.live
        final_nonzero={k:v for k,v in self.ledger.items() if v}
        if not self.mutation:assert not final_nonzero
        return {"outcome":self.outcome,"sample":self.sample,"reached":self.reached,"committed":len(self.paid),
                "debit":[x-y for x,y in zip(self.grant,self.remaining)],"remaining":self.remaining,
                "trace":self.trace,"event_count":len(self.reached),
                "pairs":{"-".join(k):v for k,v in sorted(self.pair_first.items())},
                "intervals":self.intervals,"store_live":self.store_live,"final_nonzero":final_nonzero,
                "first_difference":self.diff,"difference_steps":self.diff_steps,"cut_pairs":[list(k) for k in self.capture_pair_live_at_cut]}
