"""Paper ledger, not a wire reader or installed interpreter.
Run on the generated small 50-document census only.
"""
import json,copy,itertools,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent
T= lambda *xs: ("tuple",tuple(xs))
C= lambda name,j,payload: ("case",name,j,payload)
NONE=C("option",0,T())
def bits(x): return max(1,x.bit_length())
def h(v): return bits(v) if isinstance(v,int) else 1
def is_tuple(v): return not isinstance(v,int) and v[0]=="tuple"
def is_case(v): return not isinstance(v,int) and v[0]=="case"
def show(v):
    if isinstance(v,int): return str(v)
    if is_tuple(v): return "⟨"+",".join(show(x) for x in v[1])+"⟩"
    return v[1]+"."+str(v[2])+"("+show(v[3])+")"
def projected(v): return v if isinstance(v,int) else show(v)
def form(node): return node[1] if node[0]=="prim" else node[0]
def children(node):
    op=node[0]
    if op in ("local","literal"):return []
    if op in ("call","prim"):return node[2]
    if op=="let":return node[1:3]
    if op=="tuple":return node[1]
    if op=="case":return [node[3]]
    if op=="length":return [node[1]]
    if op=="get":return node[1:3]
    if op=="case_of":return [node[1]]+[p[1] for p in node[3]]+([] if node[4] is None else [node[4]])
    raise AssertionError(op)
class Ending(Exception):
    def __init__(self,data):self.data=data
def tool(reason,**extras): return {"end":"tool-error","reason":reason,**extras}
def report(doc,cause,category,locus,**extra):
    r={"category":category,"cause":cause,"detail":cause,"phase":"pre-entry","subject":{"kind":"program","program":doc["context"]["program"]},"locus":locus,**extra}
    return {"end":"pre-entry","report":r}
def admission(doc,observer):
    dd=doc["program"]["definitions"]; entry=doc["program"]["entry"]
    for d,defn in dd.items():
        params=defn["parameters"]; sites=defn["sites"]
        if len(set(params))!=len(params):return tool("duplicate-parameter-name",definition=d)
        roots=[defn["root"]] if "root" in defn else [r["body"] for r in defn["rules"]]
        seen=set(); active=set()
        def walk(o):
            assert o in sites
            if o in seen: raise AssertionError("shared site in constructed tree")
            seen.add(o);active.add(o)
            node=sites[o]
            if node[0]=="call":
                if len(node[2])==0:raise Ending(tool("nullary-call",site=d+"."+o))
                assert len(node[2])==len(dd[node[1]]["parameters"])
            for z in children(node):walk(z)
            active.remove(o)
        try:
            for root in roots:walk(root)
        except Ending as e:return e.data
        if seen!=set(sites):return tool("disconnected-site",definition=d,sites=sorted(set(sites)-seen))
    grounds=[]
    if set(doc["grant"])!={"W","C"}:
        grounds.append(report(doc,"missing-required-grant","configuration",{"kind":"export","export":"b"}))
    d,o,v=doc["selection"]
    if observer=="linked-exact":
        if v==0:grounds.append(report(doc,"visit-zero","configuration",{"kind":"selection","selection":doc["selection"]}))
        if d not in dd or (o not in dd[d]["sites"] and not (d==entry and o=="entry")):
            grounds.append(report(doc,"unknown-occurrence","configuration",{"kind":"selection","selection":doc["selection"]}))
        elif o!="entry" and dd[d]["sites"][o][0] in ("let","case_of"):
            grounds.append(report(doc,"structural-selection","admission",{"kind":"selection","selection":doc["selection"]}))
    choices={"option":2,"order":3,"truth":2};choices.update(dict(doc["declarations"]))
    for d,defn in dd.items():
        for o,n in defn["sites"].items():
            if n[0]=="case" and n[1] not in choices:
                grounds.append(report(doc,"undeclared-choice","admission",{"kind":"constructor","definition":d,"occurrence":o},choice=n[1],alternative=n[2]))
    if len(grounds)>1:return tool("multiple-grounds",count=len(grounds),grounds=grounds)
    if grounds:return grounds[0]
    # B14 live syntactic fixed point; only body trees through first all-variable head.
    done=set()
    def live(d):
        if d in done:return
        done.add(d);df=dd[d];sites=df["sites"]
        roots=[]
        if "root" in df: roots=[df["root"]]
        else:
            for r in df["rules"]:
                roots.append(r["body"])
                if all(p[0]=="var" for p in r["patterns"]):break
        def scan(o):
            n=sites[o]
            if n[0] in ("prim","get","length"):
                for z in children(n):
                    while sites[z][0]=="let":z=sites[z][2]
                    if sites[z][0]=="case_of":raise Ending(tool("B14-live-analysis-primitive-operand",site=d+"."+o,operand=d+"."+z))
            if n[0]=="call":live(n[1])
            for z in children(n):scan(z)
        for root in roots:scan(root)
    try:live(entry)
    except Ending as e:return e.data
    return None

class Trial:
    def __init__(self,doc,grant):
        self.doc=doc;self.remaining=[grant["W"],grant["C"]]
        self.initial=self.remaining[:]; self.paid=[]; self.visits=collections.Counter()
        self.forms=collections.Counter();self.rows=collections.Counter()
        self.structural=[];self.used=set();self.activation=0
        self.schedule=doc["context"]["schedule"]; self.stop=None
        self.defs=doc["program"]["definitions"]; self.pool={}
        def value(k):
            if k in self.pool:return self.pool[k]
            n=doc["pool"][k]
            if isinstance(n,int):v=n
            elif n[0]=="natural":v=int(n[2][::-1],2)
            elif n[0]=="tuple":v=T(*(value(c) for c in n[1]))
            else:v=C(n[1],n[3],value(n[4]))
            self.pool[k]=v;return v
        for k in doc["pool"]:value(k)
    def target(self,key,visit,phase):
        s=self.schedule
        return s!="no-external-interruption" and s["selection"]==[*key,visit] and s["after"]==phase
    def event(self,d,o,a,row,q,v=None,suppliers=(),nat=None,transfer=None):
        key=(d,o);self.visits[key]+=1;visit=self.visits[key]
        site=d+"."+o;pre=self.remaining[:];w,c=q
        common={"site":site,"visit":visit,"activation":a,"row":row,"before":pre,"prior_paid":len(self.paid)}
        if self.target(key,visit,"before-quote"):
            raise Ending({"end":"interruption","stop":{**common,"cause":self.schedule["cause"],"after":"before-quote","outstanding_at_stop":[0,0],"requested":None}})
        self.rows[row]+=1
        if suppliers:
            ids=[s for s in suppliers]
            assert all(isinstance(p,int) and 1<=p<=len(self.paid) and p not in self.used for p in ids)
            assert len(set(ids))==len(ids)
            self.used.update(ids); common["ordered_call_suppliers"]=ids
        if pre[0]<w:
            evidence={"requested":[w,c],"deficits":[w-pre[0],max(0,c-pre[1])],"sizing_reached":False}
            if nat:
                op,aa,bb=nat;m=max(aa,bb)
                if op=="add":S=[aa+1] if aa==bb and aa>=2 else sorted({m,m+1})
                elif aa<bb:S=[1]
                elif aa==bb:S=list(range(1,max(1,aa-1)+1))
                elif aa==bb+1:S=list(range(1,aa+1))
                else:S=[aa-1,aa]
                D=sorted({max(0,s-pre[1]) for s in S})
                evidence={"requested":[w,S[0] if len(S)==1 else None],"deficits":[w-pre[0],D[0] if len(D)==1 else None],"S":S,"D":D,"minimum_construction_deficit":min(D),"construction_status":"sufficient" if max(D)==0 else "short" if min(D)>0 else "undetermined","symbolic_construction_deficit":"max(0,bits("+op+"(operand1,operand2))-C)","sizing_reached":False}
            raise Ending({"end":"work-cut","stop":{**common,**evidence,"outstanding_after":[0,0],"event_debit":[0,0]}})
        if pre[1]<c:
            raise Ending({"end":"construction-cut","stop":{**common,"requested":[w,c],"deficits":[0,c-pre[1]],"sizing_reached":bool(nat),"released_work_hold":[w,0] if nat else [0,0],"outstanding_after":[0,0],"event_debit":[0,0]}})
        if self.target(key,visit,"hold"):
            raise Ending({"end":"interruption","stop":{**common,"cause":self.schedule["cause"],"after":"hold","requested":q,"outstanding_at_stop":q,"released":q,"outstanding_after":[0,0]}})
        self.remaining=[pre[0]-w,pre[1]-c]
        # id is a 1-based local index, not an E3 event wire ID.
        line={"id":len(self.paid)+1,**common,"debit":q,"available":self.remaining[:]}
        if transfer:line["transfer"]=transfer
        else:line["value"]=projected(v)
        self.paid.append(line);idx=line["id"]
        if self.target(key,visit,"commit"):
            raise Ending({"end":"interruption","stop":{**common,"cause":self.schedule["cause"],"after":"commit","requested":q,"outstanding_at_stop":[0,0],"committed_event":idx}})
        return idx
    def match(self,p,v):
        if p[0]=="var":return {p[1]:v}
        if not is_case(v) or (v[1],v[2])!=(p[1],p[2]):return None
        if not p[3]:return {} if v[3]==T() else None
        return self.match(p[3][0],v[3])
    def invoke(self,target,args,parent,site,callidx,tail):
        self.activation+=1;a=self.activation; f=self.defs[target]
        if "root" in f:
            env={target+"."+p:v for p,v in zip(f["parameters"],args)}
            root=f["root"]
        else:
            self.forms["rule-selection"]+=1
            rejected=[]
            for ri,r in enumerate(f["rules"]):
                env={};failed=None
                for pi,(p,v) in enumerate(zip(r["patterns"],args),1):
                    b=self.match(p,v)
                    if b is None:
                        failed=pi;break
                    env.update((target+".r"+str(ri)+"."+q,z) for q,z in b.items())
                if failed is not None:rejected.append([ri,failed])
                else:
                    self.structural.append({"kind":"first-match","call_event":callidx,"definition":target,"activation":a,"tail_replacement":tail and target==parent,"rejected_head_first_failed_position":rejected,"rule":ri,"bindings":{q:projected(z) for q,z in env.items()}})
                    root=r["body"];break
            else:
                self.structural.append({"kind":"unmatched","call_event":callidx,"definition":target,"activation":a,"rejected_head_first_failed_position":rejected})
                raise Ending({"end":"failure","failure":{"held":[],"payload":{"definition":target,"arguments":[projected(v) for v in args]}}})
        v,origin=self.eval(target,root,env,a,True)
        return v,callidx
    def eval(self,d,o,env,a,tail=False):
        n=self.defs[d]["sites"][o];op=n[0];self.forms[form(n)]+=1
        def child(z,ta=False):return self.eval(d,z,env,a,ta)
        if op=="let":
            v,_=child(n[1]);return self.eval(d,n[2],{**env,d+"."+o:v},a,tail)
        if op=="case_of":
            v,s=child(n[1]); self.structural.append({"kind":"analysis","site":d+"."+o,"activation":a,"subject":projected(v),"supplier":s})
            if is_case(v) and v[1]==n[2]:
                for bi,(j,z) in enumerate(n[3]):
                    if v[2]==j:
                        self.structural[-1]["branch"]=bi
                        return self.eval(d,z,{**env,d+"."+o+".b"+str(bi):v[3]},a,tail)
                self.structural[-1]["branch"]="else";return self.eval(d,n[4],env,a,tail)
            self.structural[-1]["branch"]="outside";return NONE,s
        if op in ("literal","local"):
            v=self.pool[n[1]] if op=="literal" else env[n[1]]
            row="literal.read" if op=="literal" else "local.read"
            return v,self.event(d,o,a,row,[1,0],v)
        pairs=[child(z) for z in children(n)];vs=[v for v,s in pairs]
        if op=="call":
            idx=self.event(d,o,a,"call.ordinary",[1,0],suppliers=[s for v,s in pairs],transfer=n[1])
            return self.invoke(n[1],vs,d,o,idx,tail)
        natural=None
        if op=="tuple":v=T(*vs);j=len(vs);row="tuple.form";q=[sum(map(h,vs))+j+1,j+1]
        elif op=="case":v=C(n[1],n[2],vs[0]);row="case.form";q=[h(vs[0])+2,2]
        elif op=="length":
            t=vs[0]
            if is_tuple(t):v=len(t[1]);row="length.tuple";q=[1+bits(v),bits(v)]
            else:v=NONE;row="length.wrong-kind";q=[h(t)+1,0]
        elif op=="get":
            t,i=vs
            if is_tuple(t) and isinstance(i,int):
                if i<len(t[1]):v=t[1][i];row="get.inside"
                else:v=NONE;row="get.outside"
            else:v=NONE;row="get.wrong-kind"
            q=[h(t)+h(i)+1,0]
        elif op=="prim":
            x,y=vs;f=n[1]
            if not isinstance(x,int) or not isinstance(y,int):
                v=NONE;q=[h(x)+h(y)+1,0];row=f+".wrong-kind"
            else:
                aa,bb=bits(x),bits(y);m=max(aa,bb);p=bits(2*(aa+bb+2))
                if f=="add":v=x+y;q=[aa+bb+3*(m+1)+4*p,bits(v)];row="add.natural";natural=(f,aa,bb)
                elif f=="sub":v=max(0,x-y);q=[aa+bb+aa+4*p+2*(m+1),bits(v)];row="sub.natural";natural=(f,aa,bb)
                else:v=C("order",0 if x<y else 1 if x==y else 2,T());q=[aa+bb+3+4*p+1+(2*m if aa==bb else 0),2];row="compare.same-width" if aa==bb else "compare.different-width"
        else:raise AssertionError(op)
        idx=self.event(d,o,a,row,q,v,nat=natural);return v,idx
    def run(self):
        d=self.doc["program"]["entry"];self.forms["entry"]+=1
        self.activation=1;v=self.pool[self.doc["admissions"][self.doc["offered"][0]]]
        try:
            self.event(d,"entry",1,"top.entry",[1,0],v)
            f=self.defs[d]
            val,_=self.eval(d,f["root"],{d+"."+f["parameters"][0]:v},1,True)
            end={"end":"returned","result":projected(val)}
        except Ending as e:end=e.data
        sel=self.doc["selection"]
        matches=[p for p in self.paid if [*p["site"].split("."),p["visit"]]==sel];assert len(matches)<=1
        selected={"selected_debit":matches[0]["debit"],"available":matches[0]["available"]} if matches else {"selected_debit":[0,0],"available":self.remaining[:]}
        spent=[self.initial[j]-self.remaining[j] for j in (0,1)]
        assert spent==[sum(p["debit"][j] for p in self.paid) for j in (0,1)]
        return {**end,"grant":self.initial,"committed_pair":spent,"available":self.remaining,
                "paid_count":len(self.paid),"paid":self.paid,"structural":self.structural,
                "reached_forms":dict(self.forms),"quote_rows":dict(self.rows),
                "ordinary":{**{k:end[k] for k in ("result","failure") if k in end},**({"stop":{"axis":"work" if end["end"]=="work-cut" else "construction"}} if end["end"] in ("work-cut","construction-cut") else {"stop":{"cause":end["stop"]["cause"]}} if end["end"]=="interruption" else {}),"public_actions":[],"later_readable_state":{}},"linked_exact_sample":selected}

def evaluate(doc,grant,observer='linked-exact'):
    d=copy.deepcopy(doc);d["grant"]=grant
    adm=admission(d,observer)
    if adm is not None:return {**adm,"paid_count":0,"paid":[],"reached_forms":{},"quote_rows":{},"projection":None}
    ans=Trial(d,grant).run()
    if observer=='ordinary':ans.pop('linked_exact_sample',None)
    return ans

def syntactic_forms(d):
    c=collections.Counter({"entry":1})
    for f in d["program"]["definitions"].values():
        if "rules" in f:c["rule-selection"]+=1
        c.update(form(n) for n in f["sites"].values())
    return c

def run_all():
    docs=[json.loads(l) for l in (HERE/"STARTS.jsonl").read_text().splitlines()]
    bounds=json.loads((HERE/"GRANT-BOUNDS.json").read_text())
    panels=[];index=[];count=collections.Counter();ordinary_count=collections.Counter();observer_differences=[];wf=collections.Counter();rf=collections.Counter();qr=collections.Counter();wp=set();rp=set();rows=collections.Counter()
    for d in docs:
        sid=d["start"];F=bounds[sid];actual=evaluate(d,d["grant"]); ordinary=evaluate(d,d["grant"],"ordinary");variants={}
        ordinary_e=ordinary["end"]
        if ordinary_e=="interruption":ordinary_e+=":"+ordinary["stop"]["after"]
        ordinary_count[ordinary_e]+=1
        comparable={k:v for k,v in actual.items() if k!="linked_exact_sample"}
        override=None if ordinary==comparable else ordinary
        if override is not None:observer_differences.append(sid)
        if F is not None:
            for label,w,c in (("full",*F),("work_minus_one",F[0]-1,F[1]),("construction_minus_one",F[0],F[1]-1)):
                variants[label]=({"invalid_grant":"negative axis"} if min(w,c)<0 else evaluate(d,{"W":w,"C":c}))
        ordinary_bound=None; ordinary_variants={}
        if F is None and ordinary["end"]=="returned":
            ordinary_bound=ordinary["committed_pair"]
            for label,w,c in (("full",*ordinary_bound),("work_minus_one",ordinary_bound[0]-1,ordinary_bound[1]),("construction_minus_one",ordinary_bound[0],ordinary_bound[1]-1)):
                ordinary_variants[label]={"invalid_grant":"negative axis"} if min(w,c)<0 else evaluate(d,{"W":w,"C":c},"ordinary")
        syn=syntactic_forms(d); reached=actual["reached_forms"]
        wf.update(syn.keys()); rf.update(reached.keys())
        wp.update(itertools.combinations(sorted(syn),2));rp.update(itertools.combinations(sorted(reached),2))
        qr.update(actual["quote_rows"].keys());rows.update(actual["quote_rows"])
        ec=actual["end"]
        if ec=="interruption":ec+=":"+actual["stop"]["after"]
        count[ec]+=1
        panels.append({"start":sid,"written_forms":dict(syn),"minimum_sufficient":F,"actual":actual,"ordinary_override":override,"ordinary_minimum_if_linked_refused":ordinary_bound,"ordinary_grant_replays_if_linked_refused":ordinary_variants,"derived_grant_replays":variants})
    # Pack by whole answers, never split a JSON record in the middle.
    current=[];size=0;chunk=1
    def flush():
        nonlocal current,size,chunk
        if not current:return
        name=f"ANSWERS-{chunk:02}.jsonl"
        with (HERE/name).open("w",encoding="utf-8",newline="\n") as f:f.writelines(line for sid,line in current)
        index.extend({"start":sid,"file":name,"line":j} for j,(sid,line) in enumerate(current,1))
        current=[];size=0;chunk+=1
    for p in panels:
        line=json.dumps(p,ensure_ascii=False,separators=(",",":"))+"\n";s=len(line.encode("utf-8"));assert s<240000
        if size+s>240000:flush()
        current.append((p["start"],line));size+=s
    flush()
    (HERE/"ANSWER-INDEX.json").write_text(json.dumps(index,indent=2)+"\n")
    coverage={"ending_counts":dict(count),"ordinary_ending_counts":dict(ordinary_count),"observer_differences":observer_differences,"written_form_documents":dict(wf),"reached_form_documents":dict(rf),
              "written_pairs":[list(p) for p in sorted(wp)],"reached_pairs":[list(p) for p in sorted(rp)],"quote_row_documents":dict(qr),"quote_row_attempts":dict(rows),"actual_paid_count":sum(p["actual"]["paid_count"] for p in panels),
              "total_derived_replays":sum(sum("end" in v for v in p["derived_grant_replays"].values()) for p in panels)}
    (HERE/"COVERAGE.json").write_text(json.dumps(coverage,indent=2)+"\n")
    print(json.dumps({k:v for k,v in coverage.items() if not k.endswith("pairs")},indent=2))
if __name__=="__main__":run_all()
