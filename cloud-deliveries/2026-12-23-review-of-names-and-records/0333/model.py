"""My own small evaluator for starts without arithmetic, get or length, written from EDITION.md (decided names).
It writes whole records with the member layouts of hand.py, which was frozen and checked first. It does not use the
reference or the author's code. FAULT names one wrong decision, to see which starts notice it.
Usage: model.py DOCS.jsonl OUTDIR"""
import json,sys,os
from hand import R,dump,site,paid,arg,hdr,slot,emp,case,frame,NAT
FAULT=None
class Stop(Exception): pass
class Fail(Exception): pass
class Void(Exception): pass
BUILTIN={"option":2,"order":3,"truth":2}
def grounds(d):
    """Only the grounds and document errors that the starts here can have."""
    G=[];ch=dict(BUILTIN);ch.update(map(tuple,d["declarations"]));defs=d["program"]["definitions"];prof=d["context"]["descriptors"]["profile"]
    for n,f in defs.items():
        def walk(k,env):
            s=f["sites"][k];t=s[0]
            if t=="local":
                if s[1] not in env: raise Void("scope")
            elif t=="let": walk(s[1],env);walk(s[2],env|{n+"."+k})
            elif t=="call":
                if len(s[2])!=len(defs[s[1]]["parameters"]): raise Void("arity")
                for x in s[2]: walk(x,env)
            elif t=="tuple":
                for x in s[1]: walk(x,env)
            elif t=="case": walk(s[3],env)
            elif t=="prim":
                for x in s[2]: walk(x,env)
            elif t=="case_of":
                walk(s[1],env)
                if s[4]: walk(s[4],env)
                for i,(j,b) in enumerate(s[3]): walk(b,env|{"%s.%s.b%d"%(n,k,i)})
        if "root" in f: walk(f["root"],{n+"."+p for p in f["parameters"]});continue
        if prof=="a3a-pair": G.append(dict(category="profile",cause="missing-operation-row",locus={"kind":"definition","definition":n},operation="rule-selection",profile=prof))
        if not f["rules"]: G.append(dict(category="admission",cause="empty-rule-definition",locus={"kind":"definition","definition":n}))
        for i,r in enumerate(f["rules"]):
            L={"kind":"rule-head","definition":n,"rule":i};seen=set();ps=r["patterns"]
            if len(ps)!=len(f["parameters"]): G.append(dict(category="admission",cause="rule-head-arity",locus=L,expected=len(f["parameters"]),observed=len(ps)))
            for pos,p in enumerate(ps,1):
                dep=0
                while 1:
                    at=dict(L,parameter_position=pos,payload_depth=dep)
                    if p[0]=="var":
                        if p[1] in seen: G.append(dict(category="admission",cause="duplicate-pattern-variable",locus=at,variable=p[1]))
                        seen.add(p[1]);break
                    if p[1] not in ch: G.append(dict(category="admission",cause="undeclared-pattern-choice",locus=at,choice=p[1]))
                    elif p[2]>=ch[p[1]]: G.append(dict(category="admission",cause="pattern-alternative-out-of-range",locus=at,choice=p[1],alternative=p[2],count=ch[p[1]]))
                    if not p[3]: break
                    p=p[3][0];dep+=1
            walk(r["body"],{"%s.r%d.%s"%(n,i,x) for x in seen})
    # E3-d, B14: an analysis directly under live arithmetic, seen through lets only
    def an(f,k): s=f["sites"][k];return an(f,s[2]) if s[0]=="let" else s[0]=="case_of"
    live=set();todo=[d["program"]["entry"]]
    while todo and not G:
        n=todo.pop()
        if n in live: continue
        live.add(n);f=defs[n];roots=[f["root"]] if "root" in f else []
        for r in f.get("rules",[]):
            roots.append(r["body"])
            if all(p[0]=="var" for p in r["patterns"]): break
        while roots:
            s=f["sites"][roots.pop()];t=s[0]
            kids={"let":s[1:3],"call":s[2:] and s[2],"tuple":s[1],"case":s[3:],"prim":s[2:] and s[2]}.get(t,[]) if t!="case_of" else [s[1]]+[b for _,b in s[3]]+([s[4]] if s[4] else [])
            if t=="call": todo.append(s[1])
            if t=="prim" and any(an(f,x) for x in kids): raise Void("analysis under arithmetic")
            roots+=kids
    return G
class M(R):
    def __init__(s,d,obs):
        s.d=d;s.P=d["pool"];s.D=d["program"]["definitions"];s.act=0;s.vis={};s.av_an={};s.cons=[];s.prims=[];s.args=[];s.open=[];s.heap={};s.formed=0;s.resume={}
        cov={n:"all-variable-head" if any(all(p[0]=="var" for p in r["patterns"]) for r in f["rules"]) else "coverage-unestablished" for n,f in s.D.items() if "rules" in f}
        R.__init__(s,d["start"],obs,d["grant"]["W"],d["grant"]["C"],dict(map(tuple,d["declarations"])),d["selection"],cov,d["context"]["schedule"])
        s.base["batch"]=d["batch"]
        roots=[d["admissions"][d["offered"][0]]]+d["builtin_pool"]+[x[1] for f in s.D.values() for x in f["sites"].values() if x[0]=="literal"];rooted=set()
        def go(l):
            rooted.add(l);v=s.P[l]
            if not isinstance(v,int): [go(x) for x in (v[1] if v[0]=="tuple" else [v[4]])]
        for l in roots: go(l)
        s.label={l:["canonical","natural-zero"] if v==0 else l for l,v in s.P.items()}
        for l,v in s.P.items():
            if isinstance(v,int): s.heap[dump(s.label[l])]=(NAT,[],v)
            elif v[0]=="tuple": s.heap[dump(l)]=({"kind":"tuple","arity":len(v[1])},[s.label[x] for x in v[1]],None)
            else: s.heap[dump(l)]=(case(v[1],v[2],v[3]),[s.label[v[4]]],None)
        em=[l for l in rooted if s.P[l]==["tuple",[]]];s.empty=em[0] if em else ["builtin","empty-tuple"]
        no=[l for l in rooted if em and s.P[l]==["case","option",2,0,em[0]]];s.none=no[0] if no else ["builtin","none"]
        s.heap.setdefault(dump(s.empty),({"kind":"tuple","arity":0},[],None));s.heap.setdefault(dump(s.none),(case("option",2,0),[s.empty],None))
        s.ctx.update({"entry":d["program"]["entry"],"offered":d["offered"],"admitted_input":s.label[roots[0]],"program":d["context"]["program"]})
        if 0 in [v for v in s.P.values() if isinstance(v,int)]: s.ctx["canonical_zero"]=["canonical","natural-zero"]
    def h(s,r): return s.heap[dump(r)]
    def wide(s,r): x=s.h(r);return max(1,x[2].bit_length()) if x[0] is NAT else 1
    def do(s,kind,act,d,o,source,quote,pub,q=(1,0)):
        v=s.vis[(d,o)]=s.vis.get((d,o),0)+1;sc=s.ctx["schedule"];mode="pay"
        t=isinstance(sc,dict) and sc["selection"]==[d,o,v]
        if t and sc["after"]=="before-quote": mode="before-quote"
        elif q[0]>s.av[0]: mode="work"
        elif t: mode=sc["after"]
        assert q[1]<=s.av[1]
        r=s.ev(kind,act,d,o,source,quote,pub,q,list(s.args),list(s.cons),v,mode,sc["cause"] if t else None)
        if s.prims: s.out[-1]["pending_primitives"]=list(s.prims)
        if mode=="commit": r=s.out[-1]["terminal"]["stop"]
        if mode!="pay": raise Stop(mode,r)
        return r
    def scan(s,f,i,r,vec,p,at,new):
        """one head: accesses, bindings, (position, failure) or None"""
        acc=[];bs=[]
        for pos,(pat,(ref,pd,org)) in enumerate(zip(r["patterns"],vec),1):
            dep=0;cur=ref
            while 1:
                if pat[0]=="var":
                    bs.append(dict({"activation":new,"argument_paid_event":pd,"argument_reference":ref,"binder":"%s.r%d.%s"%(f,i,pat[1]),"bound_at_prefix":at,"parameter_position":pos,"payload_depth":dep,"reference":cur,"rule":i},**({"argument_origin":org} if org else {})));break
                H,S,_=s.h(cur);acc.append(hdr(pos,dep,cur,H));cnt=dict(BUILTIN,**dict(map(tuple,s.d["declarations"])))[pat[1]]
                if H["kind"]!="case": return acc,bs,(pos,{"payload_depth":dep,"reason":"non-case"})
                if [pat[1],pat[2]]!=[H["choice"],H["alternative"]] and not (FAULT=="built-in tags alike" and pat[1]=="option"):
                    return acc,bs,(pos,{"payload_depth":dep,"reason":"different-tag","expected":[pat[1],cnt,pat[2]],"observed":[H["choice"],H["count"],H["alternative"]]})
                acc.append(slot(pos,dep,cur,S[0]));cur=S[0];dep+=1
                if not pat[3]:
                    H,S,_=s.h(cur);acc.append(emp(pos,dep,cur,H))
                    if H!={"kind":"tuple","arity":0} and not (FAULT=="any tuple counts as empty" and H["kind"]=="tuple") and not (FAULT=="a case payload counts as empty" and H["kind"]=="case"): return acc,bs,(pos,{"payload_depth":dep,"reason":"non-empty-payload"})
                    break
                pat=pat[3][0]
        return acc,bs,None
    def run(s,act,d,env,k):
        """returns (reference, payment, structural origin or None)"""
        t=s.D[d]["sites"][k];st=site(d,k)
        if t[0]=="literal": r=s.label[t[1]];return r,s.do("literal",act,d,k,{"literal":t[1],"reference":r},{},{"reference":r}),None
        if t[0]=="local": r,src=env[t[1]];return r,s.do("local",act,d,k,src,{},{"reference":r}),None
        if t[0]=="let":
            r,p,o=s.run(act,d,env,t[1]);b=d+"."+k;w={"initializer_origin":o} if o else {"initializer_paid_event":p};m=dict({"binder":b,"bound_at_prefix":s.n,"let_site":st,"reference":r},**w)
            s.line("let-extension",act,d,k,**m);return s.run(act,d,dict(env,**{b:(r,dict(m,activation=act))}),t[2])
        if t[0]=="case_of":
            v=s.av_an[(d,k)]=s.av_an.get((d,k),0)+1;cn=dict(BUILTIN,**dict(map(tuple,s.d["declarations"])))[t[2]]
            four=dict(visit=v,choice=[t[2],cn],subject_site=site(d,t[1]),subject_prefix_before=s.n);s.line("analysis-enter",act,d,k,**four);s.open.append((act,d,k,four))
            r,p,o=s.run(act,d,env,t[1]);s.open.pop();H,S,_=s.h(r);acc=[{"access":"subject-header","phase":"AnalysisSelection","reference":r}]
            def sel(x): s.line("analysis-select",act,d,k,**four,accesses=acc,selection=x,subject_header=H,subject_origin=o or p,subject_reference=r)
            if H["kind"]!="case" or H["choice"]!=t[2]:
                sel({"kind":"Q-CaseNone","reference":s.none});return s.none,p,dict({"activation":act,"origin":"Q-CaseNone","visit":v},**st)
            for i,(j,b) in enumerate(t[3]):
                if j==H["alternative"]:
                    acc.append({"access":"payload-reference","phase":"AnalysisSelection","reference":r,"obtained_reference":S[0]});n="%s.%s.b%d"%(d,k,i)
                    e={"activation":act,"analysis_site":st,"analysis_visit":v,"binder":n,"bound_at_prefix":s.n,"branch_position":i,"reference":S[0],"subject_origin":o or p,"subject_reference":r}
                    sel({"kind":"branch","position":i,"binding":e,"body":site(d,b)});return s.run(act,d,dict(env,**{n:(S[0],e)}),b)
            sel({"kind":"else","body":site(d,t[4])});return s.run(act,d,env,t[4])
        if t[0] in("tuple","case","prim"):
            kids=t[1] if t[0]=="tuple" else [t[3]] if t[0]=="case" else t[2];ops=[];reads=[];S=[];kind=t[1] if t[0]=="prim" else t[0]
            for i,x in enumerate(kids,1):
                f=dict({"activation":act,"child":x,"completed":list(ops),"event":kind,"position":i},**st)
                if t[0]=="prim": s.prims.append(f)
                else: f["contribution_reads"]=list(reads);s.cons.append(f)
                r,p,o=s.run(act,d,env,x);(s.prims if t[0]=="prim" else s.cons).pop()
                ops.append(dict({"origin":o} if o else {"paid_event":p},position=i,reference=r,site=site(d,x)));S.append(r)
                reads.append({"access":"argument-contribution","contribution":s.wide(r),"phase":"OperandObtained","position":i,"reference":r})
            assert t[0]!="prim","arithmetic is outside this model"
            tag={} if t[0]=="tuple" else dict(choice=t[1],count=dict(BUILTIN,**dict(map(tuple,s.d["declarations"])))[t[1]],alternative=t[2])
            H=dict({"kind":t[0]},**(tag or {"arity":len(S)}));a=sum(x["contribution"] for x in reads);new=["formed",s.formed+1]
            p=s.do(t[0],act,d,k,dict(tag,operands=ops),{"arity":len(S),"contribution_reads":reads},{"header":H,"reference":new,"slots":S},(a+len(S)+1,len(S)+1))
            s.formed+=1;s.heap[dump(new)]=(H,S,None);return new,p,None
        f=t[1];F=s.D[f];ready=[];vec=[]
        for i,x in enumerate(t[2],1):
            s.args.append(frame(act,d,k,f,i,x,[dict({"origin":o} if o else {"paid_event":p},position=n,reference=r) for n,(r,p,o) in enumerate(vec,1)]))
            v=s.run(act,d,env,x);s.args.pop();vec.append(v);ready.append(dict(arg(i,v[0],v[1]),**({"origin":v[2]} if v[2] else {})))
        ps=[f+"."+x for x in F["parameters"]];m=lambda:dict(visit=s.vis[(d,k)],target=f,ready_arguments=ready)
        bd=[{"binder":x,"bound_by_commit":s.n+1,"reference":v[0]} for x,v in zip(ps,vec)];new=s.act+1
        try: c=s.do("call",act,d,k,{"child_sites":t[2],"formals":ps,"target":f},{"prepayment":ready},{"activation":new,"definition":f,"bindings":bd})
        except Stop as e:
            if e.args[0]=="work" and "rules" in F: s.line("rule-selection",act,d,k,**m(),phase="WorkCheck",selection="unreached")
            raise
        s.act=new;at=s.n
        if "root" in F: r,_,_=s.run(new,f,{b["binder"]:(b["reference"],b) for b in bd},F["root"]);return r,c,None
        rej=[];mm=dict(m(),phase="RuleSelection",callee_activation=new,call_commit_ordinal=at,rejected=rej)
        for i,r in enumerate(F["rules"]):
            if FAULT=="a later call goes on from the rule chosen last" and i<s.resume.get(f,0): continue
            acc,bs,no=s.scan(f,i,r,vec,c,at,new)
            if no:
                rej.append({"rule":i,"failing_position":no[0],"accesses":acc,"discarded_bindings":[] if FAULT=="bindings under a constructor are not listed when dropped" and any(b["payload_depth"] for b in bs) else bs,"failure":no[1]});continue
            s.resume[f]=i;s.line("rule-selection",act,d,k,**mm,selection="matched",selected={"rule":i,"body":site(f,r["body"]),"accesses":acc,"substitution":bs})
            r,_,o=s.run(new,f,{b["binder"]:(b["reference"],b) for b in bs},r["body"])
            return r,c,(o if FAULT=="a none returned by a call keeps its origin" else None)
        s.line("rule-selection",act,d,k,**mm,selection="unmatched",failure={"definition":f,"argument_references":[v[0] for v in vec],"held":[]})
        raise Fail(f,[v[0] for v in vec])
    def text(s,r,acc,x):
        H,S,v=s.h(r)
        if H is NAT: acc.append(dict(x,access="natural-payload",reference=r));return v
        acc.append(dict(x,access="construction-header",reference=r));o=[]
        for i,y in enumerate(S,1): acc.append(dict(x,access="construction-slot",position=i,reference=r,obtained_reference=y));o.append(str(s.text(y,acc,x)))
        return "⟨"+",".join(o)+"⟩" if H["kind"]=="tuple" else "%s.%d(%s)"%(H["choice"],H["alternative"],o[0])
    def all(s):
        d=s.d;e=d["program"]["entry"];E=s.D[e];b=e+"."+E["parameters"][0];x=s.ctx["admitted_input"];bd={"binder":b,"bound_by_commit":1,"reference":x};acc=[]
        try:
            s.do("entry",None,e,"entry",{"binder":b,"handle":d["offered"][0],"reference":x},{},{"activation":1,"definition":e,"bindings":[bd]});s.act=1
            r,_,_=s.run(1,e,{b:(x,bd)},E["root"]);out={"result":s.text(r,acc,{})}
        except Stop as z:
            for a,q,k,four in reversed(s.open): s.line("analysis-subject-cut",a,q,k,**four,stop=z.args[1])
            out={"stop":{"axis":"work"} if z.args[0]=="work" else {"cause":s.ctx["schedule"]["cause"]}}
        except Fail as z:
            if FAULT=="a failure cuts the open subjects":
                for a,q,k,four in reversed(s.open): s.line("analysis-subject-cut",a,q,k,**four,stop={})
            v=[s.text(r,acc,{"failure_argument":i}) for i,r in enumerate(z.args[1],1)];out={"failure":{"held":[],"payload":{"definition":z.args[0],"arguments":v}}}
        return s.close(acc,out)
def records(d,obs):
    """(exit, bytes)"""
    try: G=grounds(d)
    except Void: return 2,b""
    if len(G)>1: return 2,b""
    if G: g=G[0];return 0,dump({"batch":d["batch"],"start":d["start"],"observer":obs,"kind":"pre-entry","report":dict(g,detail=g["cause"],phase="pre-entry",subject={"kind":"program","program":d["context"]["program"]})}).encode()
    return 0,M(d,obs).all()
if __name__=="__main__":
    os.makedirs(sys.argv[2],exist_ok=True)
    for l in open(sys.argv[1]):
        d=json.loads(l)
        for obs in("ordinary","linked-exact"): c,b=records(d,obs);open("%s/%s.%s.%d"%(sys.argv[2],d["start"],obs,c),"wb").write(b)
