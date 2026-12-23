"""Records of twelve starts, derived by hand from EDITION.md (E3-b to E3-e) with REF's member layouts.
This is no evaluator: every start below lists its events, choices, references and amounts one by one.
The class only adds up the ledger and writes the members out. Usage: hand.py OUTDIR (writes ID.OBS.jsonl)."""
import json,sys,os
def dump(o): return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n'
def site(d,o): return {"definition":d,"occurrence":o,"site":d+"."+o}
def paid(act,n,d,o,v=1): return {"activation":act,"commit_ordinal":n,"definition":d,"occurrence":o,"site":d+"."+o,"visit":v}
def arg(pos,ref,p): return {"paid_event":p,"position":pos,"reference":ref}
class R:
    def __init__(s,id,obs,W,C,choices,sel,coverage,schedule="no-external-interruption"):
        s.base={"batch":"DOT0333","observer":obs,"start":id};s.obs=obs;s.out=[];s.av=(W,C);s.g=(W,C);s.cm=(0,0);s.n=0;s.last=(0,0);s.sel=sel;s.sample=None
        ch={"option":2,"order":3,"truth":2};ch.update(choices)
        un=any(v=="coverage-unestablished" for v in coverage.values())
        s.ctx={"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},
          "export":"b","program":"P","schedule":schedule,"scope":"serial-root","offered":["h"],"selection":sel,"choices":ch,
          "entry":"main","grant":{"W":W,"C":C},"admitted_input":"v0",
          "meaning_manifest":{"head_coverage":coverage,"possible_effects":["unmatched-call"] if un else []}}
    def ev(s,kind,act,d,o,source,quote,pub,q=(1,0),args=[],cons=[],v=1,mode="pay",cause=None):
        """mode: pay, work (refused for work), before-quote, hold, commit"""
        W,C=s.av;st=d+"."+o;q=tuple(q);pr=kind in("tuple","case")
        e=dict(s.base,activation=act,definition=d,occurrence=o,site=st,visit=v,event=kind,kind="private-event",source=source,
          start_context=s.ctx,initial=list(s.g),balances_before=[W,C],committed_prefix_before=s.n,held_account=[],
          outstanding=[0,0],pending_arguments=args,request_prefix=[],trail_prefix=[])
        if cons:e["pending_construction"]=cons
        host={"cause":cause,"site":st,"definition":d,"occurrence":o,"visit":v,"phase":"HostStop"}
        if mode=="before-quote":
            stop=dict(host,after=mode,committed_prefix=s.n,committed_pair=list(s.cm),outstanding_at_stop=[0,0])
            e.update(attempted_debit=None,committed_pair=list(s.cm),committed_prefix_after=s.n,debit_attempted=False,deficits=None,
              event_debit=[0,0],fragments=[],holds_consumed=[],holds_reached=[],holds_released=[],latest_debit=list(s.last),
              pending_loops=[],pending_primitives=[],phase="HostStop",requested=None,settled=[W,C],terminal={"stop":stop})
            s.out.append(e);return stop
        fr=[dict(quote,phase="Quote",requested=list(q)),
            {"phase":"PairCheck","work_affordable":mode!="work","construction_affordable":True} if pr else {"phase":"WorkCheck","affordable":mode!="work"}]
        if mode=="work":
            stop={"axis":"work","limiting_scope":"serial-root","phase":"PairCheck" if pr else "WorkCheck","visit":v,**site(d,o)}
            e.update(attempted_debit=None,committed_pair=list(s.cm),committed_prefix_after=s.n,debit_attempted=False,deficits=[q[0]-W,0],
              event_debit=[0,0],fragments=fr,holds_consumed=[],holds_reached=[],holds_released=[],latest_debit=list(s.last),
              phase=stop["phase"],requested=list(q),settled=[W,C],terminal={"stop":stop})
            s.out.append(e);return stop
        rest=[W-q[0],C-q[1]]
        fr.append({"phase":"FullHold","pair":list(q),"unreserved":rest})
        if mode=="hold":
            stop=dict(host,after="hold",scheduled_stage="after_full_hold",committed_prefix=s.n,committed_pair=list(s.cm),outstanding_at_stop=list(q))
            fr+=[{"phase":"HostStop","after":"hold","cause":cause,"outstanding":list(q)},{"phase":"Release","pair":list(q)}]
            e.update(attempted_debit=None,committed_pair=list(s.cm),committed_prefix_after=s.n,debit_attempted=False,deficits=[0,0],
              event_debit=[0,0],fragments=fr,holds_consumed=[],holds_reached=[list(q)],holds_released=[list(q)],latest_debit=list(s.last),
              phase="HostStop",requested=list(q),settled=[W,C],terminal={"stop":stop})
            s.out.append(e);return stop
        s.n+=1;s.cm=(s.cm[0]+q[0],s.cm[1]+q[1]);s.av=tuple(rest);s.last=q
        p=paid(1 if act is None else act,s.n,d,o,v)
        fr+=[dict(pub,phase="Stage"),{"phase":"Commit","debit":list(q),"paid_event":p,"publication":pub}]
        t={"commit":p}
        if mode=="commit":
            t["stop"]=dict(host,after="commit",scheduled_stage="after_commit",committed_prefix=s.n,committed_pair=list(s.cm),outstanding_at_stop=[0,0])
        e.update(attempted_debit=list(q),committed_pair=list(s.cm),committed_prefix_after=s.n,debit_attempted=True,deficits=[0,0],
          event_debit=list(q),fragments=fr,holds_consumed=[list(q)],holds_reached=[list(q)],holds_released=[],latest_debit=list(q),
          phase="Commit",requested=list(q),settled=rest,terminal=t)
        if [d,o,v]==s.sel:s.sample=(list(q),rest)
        s.out.append(e);return p
    def entry(s): return s.ev("entry",None,"main","entry",{"binder":"main.p","handle":"h","reference":"v0"},{},
        {"activation":1,"definition":"main","bindings":[{"binder":"main.p","bound_by_commit":1,"reference":"v0"}]})
    def lit(s,act,d,o,l,args=[]): return s.ev("literal",act,d,o,{"literal":l,"reference":l},{},{"reference":l},args=args)
    def line(s,transition,act,d,o,**m):
        s.out.append(dict(s.base,kind="private-structure",start_context=s.ctx,transition=transition,available=list(s.av),
          committed_prefix=s.n,activation=act,**site(d,o),**m))
    def call(s,act,d,o,target,formals,kids,ready,new,v=1,args=[],**kw):
        refs=[a["reference"] for a in ready]
        return s.ev("call",act,d,o,{"child_sites":kids,"formals":[target+"."+x for x in formals],"target":target},{"prepayment":ready},
          {"activation":new,"definition":target,"bindings":[{"binder":target+"."+x,"bound_by_commit":s.n+1,"reference":r} for x,r in zip(formals,refs)]},v=v,args=args,**kw)
    def end(s,acc,**outcome):
        s.close(acc,outcome)
    def close(s,acc,outcome):
        p=dict({"later_readable_state":{},"public_actions":[]},**outcome)
        if s.obs!="ordinary":
            x=s.sample or ([0,0],list(s.av));p.update(selected_debit=x[0],available=x[1])
        s.out.append(dict(s.base,kind="public-projection",private_projection_accesses=[dict(a,observer=s.obs,phase="Projection") for a in acc],projection=p))
        return ''.join(map(dump,s.out)).encode()
# --- matcher pieces
def hdr(pos,dep,ref,h): return {"access":"pattern-header","header":h,"parameter_position":pos,"payload_depth":dep,"phase":"RuleSelection","reference":ref}
def slot(pos,dep,ref,got): return {"access":"pattern-payload-reference","obtained_reference":got,"parameter_position":pos,"payload_depth":dep,"phase":"RuleSelection","reference":ref}
def emp(pos,dep,ref,h): return {"access":"empty-payload-header","header":h,"parameter_position":pos,"payload_depth":dep,"phase":"RuleSelection","reference":ref}
def case(c,n,j): return {"kind":"case","choice":c,"count":n,"alternative":j}
NAT={"kind":"natural"}; EMPTY={"kind":"tuple","arity":0}
def bind(act,p,aref,binder,at,pos,dep,ref,rule,**x): return dict({"activation":act,"argument_paid_event":p,"argument_reference":aref,"binder":binder,"bound_at_prefix":at,"parameter_position":pos,"payload_depth":dep,"reference":ref,"rule":rule},**x)
def rej(rule,pos,acc,failure,disc=[]): return {"rule":rule,"failing_position":pos,"accesses":acc,"discarded_bindings":disc,"failure":failure}
def frame(act,d,o,target,pos,child,done=[]): return {"activation":act,"child":child,"completed":done,"definition":d,"occurrence":o,"position":pos,"site":d+"."+o,"target":target}
def nat(r,**x): return dict({"access":"natural-payload","reference":r},**x)
ALL="all-variable-head"; UN="coverage-unestablished"
SEL=["main","c",1]
def matched(r,call,new,rejected,rule,body,acc,sub,ready,act=1,d="main",o="c",target="f",v=1):
    r.line("rule-selection",act,d,o,visit=v,target=target,phase="RuleSelection",ready_arguments=ready,selection="matched",
      callee_activation=new,call_commit_ordinal=call["commit_ordinal"],rejected=rejected,selected={"rule":rule,"body":site(target,body),"accesses":acc,"substitution":sub})
def unmatched(r,call,new,rejected,refs,ready,act=1,d="main",o="c",target="f",v=1):
    r.line("rule-selection",act,d,o,visit=v,target=target,phase="RuleSelection",ready_arguments=ready,selection="unmatched",
      callee_activation=new,call_commit_ordinal=call["commit_ordinal"],rejected=rejected,failure={"definition":target,"argument_references":refs,"held":[]})
def hs(sel,after): return {"selection":sel,"after":after,"cause":"review-stop"}
def frm(pos,child,done=[]): return [frame(1,"main","c","f",pos,child,done)]

def R02_R(obs):   # work 2: entry and literal paid, the call refused
    r=R("R02-R",obs,2,30,{"a":2},SEL,{"f":ALL}); r.entry(); x=r.lit(1,"main","x1","v5",frm(1,"x1")); ready=[arg(1,"v5",x)]
    r.call(1,"main","c","f",["p0"],["x1"],ready,2,mode="work")
    r.line("rule-selection",1,"main","c",visit=1,target="f",phase="WorkCheck",ready_arguments=ready,selection="unreached")
    return r.close([],{"stop":{"axis":"work"}})
def R03_B(obs):
    r=R("R03-B",obs,100,30,{"a":2,"b":2},SEL,{"f":ALL},hs(SEL,"before-quote")); r.entry(); r.lit(1,"main","x1","v5",frm(1,"x1"))
    r.ev("call",1,"main","c",{"child_sites":["x1"],"formals":["f.p0"],"target":"f"},{},{},mode="before-quote",cause="review-stop")
    return r.close([],{"stop":{"cause":"review-stop"}})
def R06_C(obs):
    r=R("R06-C",obs,100,30,{"a":2},SEL,{"f":ALL},hs(SEL,"commit")); r.entry(); x=r.lit(1,"main","x1","v4",frm(1,"x1"))
    r.call(1,"main","c","f",["p0"],["x1"],[arg(1,"v4",x)],2,mode="commit",cause="review-stop")
    return r.close([],{"stop":{"cause":"review-stop"}})
def R08_N(obs):   # a.0(7) against a.0(a.0): the inner position meets a natural
    r=R("R08-N",obs,100,30,{"a":2},SEL,{"f":ALL}); r.entry(); x=r.lit(1,"main","x1","v4",frm(1,"x1")); ready=[arg(1,"v4",x)]
    c=r.call(1,"main","c","f",["p0"],["x1"],ready,2)
    no=rej(0,1,[hdr(1,0,"v4",case("a",2,0)),slot(1,0,"v4","v0"),hdr(1,1,"v0",NAT)],{"payload_depth":1,"reason":"non-case"})
    b=bind(2,x,"v4","f.r1.x",3,1,0,"v4",1)
    matched(r,c,2,[no],1,"b1",[],[b],ready); r.ev("local",2,"f","b1",b,{},{"reference":"v4"})
    return r.close([{"access":"construction-header","reference":"v4"},{"access":"construction-slot","position":1,"reference":"v4","obtained_reference":"v0"},nat("v0")],{"result":"a.0(7)"})
def R12_N(obs):
    r=R("R12-N",obs,100,30,{},SEL,{"f":ALL}); r.entry(); x=r.lit(1,"main","x1","v0",frm(1,"x1")); a1=arg(1,"v0",x)
    y=r.lit(1,"main","x2","v1",frm(2,"x2",[a1])); a2=arg(2,"v1",y); z=r.lit(1,"main","x3","v2",frm(3,"x3",[a1,a2])); ready=[a1,a2,arg(3,"v2",z)]
    c=r.call(1,"main","c","f",["p0","p1","p2"],["x1","x2","x3"],ready,2)
    bs=[bind(2,x,"v0","f.r0.x",5,1,0,"v0",0),bind(2,y,"v1","f.r0.y",5,2,0,"v1",0),bind(2,z,"v2","f.r0.z",5,3,0,"v2",0)]
    matched(r,c,2,[],0,"b0",[],bs,ready); r.ev("local",2,"f","b0",bs[2],{},{"reference":"v2"})
    return r.close([nat("v2")],{"result":9})
def R15_N(obs):   # f(7,7) with the one head a.0,x
    r=R("R15-N",obs,100,30,{"a":2},SEL,{"f":UN}); r.entry(); x=r.lit(1,"main","x1","v0",frm(1,"x1")); a1=arg(1,"v0",x)
    y=r.lit(1,"main","x2","v0",frm(2,"x2",[a1])); ready=[a1,arg(2,"v0",y)]
    c=r.call(1,"main","c","f",["p0","p1"],["x1","x2"],ready,2)
    unmatched(r,c,2,[rej(0,1,[hdr(1,0,"v0",NAT)],{"payload_depth":0,"reason":"non-case"})],["v0","v0"],ready)
    return r.close([nat("v0",failure_argument=1),nat("v0",failure_argument=2)],{"failure":{"held":[],"payload":{"definition":"f","arguments":[7,7]}}})
def R16_N(obs):   # the values formed are 1 (the empty tuple) and 2 (the case)
    r=R("R16-N",obs,100,30,{"a":2},SEL,{"f":UN}); r.entry()
    con={"activation":1,"child":"t","completed":[],"contribution_reads":[],"definition":"main","event":"case","occurrence":"x1","position":1,"site":"main.x1"}
    t=r.ev("tuple",1,"main","t",{"operands":[]},{"arity":0,"contribution_reads":[]},{"header":EMPTY,"reference":["formed",1],"slots":[]},(1,1),frm(1,"x1"),[con])
    op={"paid_event":t,"position":1,"reference":["formed",1],"site":site("main","t")}
    x=r.ev("case",1,"main","x1",{"alternative":0,"choice":"a","count":2,"operands":[op]},
      {"arity":1,"contribution_reads":[{"access":"argument-contribution","contribution":1,"phase":"OperandObtained","position":1,"reference":["formed",1]}]},
      {"header":case("a",2,0),"reference":["formed",2],"slots":[["formed",1]]},(3,2),frm(1,"x1"))
    ready=[arg(1,["formed",2],x)]; c=r.call(1,"main","c","f",["p0"],["x1"],ready,2)
    matched(r,c,2,[],0,"b0",[hdr(1,0,["formed",2],case("a",2,0)),slot(1,0,["formed",2],["formed",1]),emp(1,1,["formed",1],EMPTY)],[],ready)
    r.lit(2,"f","b0","v4"); return r.close([nat("v4")],{"result":11})
def R17_N(obs):
    r=R("R17-N",obs,100,30,{"a":2},SEL,{"f":UN}); r.entry(); x=r.lit(1,"main","x1","v5",frm(1,"x1")); a1=arg(1,"v5",x)
    y=r.lit(1,"main","x2","v1",frm(2,"x2",[a1])); ready=[a1,arg(2,"v1",y)]; c=r.call(1,"main","c","f",["p0","p1"],["x1","x2"],ready,2)
    bs=[bind(2,x,"v5","f.r0.x",4,1,2,"v0",0),bind(2,y,"v1","f.r0.y",4,2,0,"v1",0)]
    matched(r,c,2,[],0,"b0",[hdr(1,0,"v5",case("a",2,0)),slot(1,0,"v5","v4"),hdr(1,1,"v4",case("a",2,1)),slot(1,1,"v4","v0")],bs,ready)
    r.ev("local",2,"f","b0",bs[0],{},{"reference":"v0"}); return r.close([nat("v0")],{"result":7})
def R18_IS(obs):   # the self call in rule 1 stops under its hold: no second matcher line
    s2=["f","again",1]; r=R("R18-IS",obs,100,30,{"a":2},SEL,{"f":UN},hs(s2,"hold")); r.entry(); x=r.lit(1,"main","x1","v6",frm(1,"x1")); ready=[arg(1,"v6",x)]
    c=r.call(1,"main","c","f",["p0"],["x1"],ready,2)
    no=rej(0,1,[hdr(1,0,"v6",case("a",2,1))],{"payload_depth":0,"reason":"different-tag","expected":["a",2,0],"observed":["a",2,1]})
    b=bind(2,x,"v6","f.r1.x",3,1,1,"v5",1)
    matched(r,c,2,[no],1,"again",[hdr(1,0,"v6",case("a",2,1)),slot(1,0,"v6","v5")],[b],ready)
    y=r.ev("local",2,"f","arg",b,{},{"reference":"v5"},args=[frame(2,"f","again","f",1,"arg")])
    r.call(2,"f","again","f",["p0"],["arg"],[arg(1,"v5",y)],3,mode="hold",cause="review-stop")
    return r.close([],{"stop":{"cause":"review-stop"}})
def R21_N(obs):
    return dump({"batch":"DOT0333","kind":"pre-entry","observer":obs,"start":"R21-N","report":{"category":"admission","cause":"rule-head-arity","detail":"rule-head-arity","expected":1,"observed":2,"phase":"pre-entry","subject":{"kind":"program","program":"P"},"locus":{"kind":"rule-head","definition":"f","rule":0}}}).encode()
def R23_N(obs):   # 7 is outside choice a: structural none, else is not run
    r=R("R23-N",obs,100,30,{"a":2},SEL,{"f":ALL}); r.entry(); four=dict(visit=1,choice=["a",2],subject_site=site("main","subj"),subject_prefix_before=1)
    r.line("analysis-enter",1,"main","x1",**four); s=r.lit(1,"main","subj","v0",frm(1,"x1")); none=["builtin","none"]
    r.line("analysis-select",1,"main","x1",**four,accesses=[{"access":"subject-header","phase":"AnalysisSelection","reference":"v0"}],
      selection={"kind":"Q-CaseNone","reference":none},subject_header=NAT,subject_origin=s,subject_reference="v0")
    origin={"activation":1,"origin":"Q-CaseNone","visit":1,**site("main","x1")}; ready=[dict(arg(1,none,s),origin=origin)]
    c=r.call(1,"main","c","f",["p0"],["x1"],ready,2); b=bind(2,s,none,"f.r0.x",3,1,0,none,0,argument_origin=origin)
    matched(r,c,2,[],0,"b0",[],[b],ready); r.ev("local",2,"f","b0",b,{},{"reference":none}); e=["builtin","empty-tuple"]
    return r.close([{"access":"construction-header","reference":none},{"access":"construction-slot","position":1,"reference":none,"obtained_reference":e},{"access":"construction-header","reference":e}],{"result":"option.0(⟨⟩)"})
def R24_N(obs):   # f(g(7),8): g fails, so x2 and the call c never come
    r=R("R24-N",obs,100,30,{"a":2},["main","x1",1],{"f":ALL,"g":UN}); r.entry(); inner=frame(1,"main","x1","g",1,"arg")
    x=r.lit(1,"main","arg","v0",frm(1,"x1")+[inner]); ready=[arg(1,"v0",x)]; c=r.call(1,"main","x1","g",["p0"],["arg"],ready,2,args=frm(1,"x1"))
    unmatched(r,c,2,[rej(0,1,[hdr(1,0,"v0",NAT)],{"payload_depth":0,"reason":"non-case"})],["v0"],ready,o="x1",target="g")
    return r.close([nat("v0",failure_argument=1)],{"failure":{"held":[],"payload":{"definition":"g","arguments":[7]}}})
if __name__=="__main__":
    os.makedirs(sys.argv[1],exist_ok=True)
    for f in (R02_R,R03_B,R06_C,R08_N,R12_N,R15_N,R16_N,R17_N,R18_IS,R21_N,R23_N,R24_N):
        for obs in ("ordinary","linked-exact"): open(sys.argv[1]+"/"+f.__name__.replace("_","-")+"."+obs+".jsonl","wb").write(f(obs))
