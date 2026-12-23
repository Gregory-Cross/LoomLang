# Printer only: every value below was worked out by hand from the page; this sorts members and writes JSON.
import json,sys
Z=["canonical","natural-zero"]; F=lambda k:["formed",k]
def dump(o): return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'))
class R:
    def __init__(s,start,obs,grant,sel,sched="no-external-interruption",cover=None,batch="P4",entry="d",inp="x"):
        s.obs=obs; s.start=start; s.batch=batch; s.g=grant; s.lines=[]
        cover=cover or {}
        s.sc={"admission":"A","admission_map":"M","admitted_input":inp,"build":"B","choices":{"option":2,"order":3,"truth":2},
          "descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"entry":entry,"export":"b","grant":{"C":grant[1],"W":grant[0]},
          "meaning_manifest":{"head_coverage":cover,"possible_effects":["unmatched-call"] if "coverage-unestablished" in cover.values() else []},
          "offered":["h"],"program":"P","schedule":sched,"scope":"serial-root","selection":sel}
    def add(s,**k): s.lines.append(dict(batch=s.batch,start=s.start,observer=s.obs,**k))
    def ev(s,occ,event,before,settled,cp,pre,after,latest,requested,deficits,phase,frags,source,terminal,act=1,reached=(),released=(),primitive=None,pa=(),pp=(),pc=(),paid=None):
        o=dict(activation=act,attempted_debit=paid,balances_before=before,committed_pair=cp,committed_prefix_after=after,committed_prefix_before=pre,
          debit_attempted=paid is not None,deficits=deficits,definition="d",event=event,event_debit=paid or [0,0],fragments=frags,held_account=[],
          holds_consumed=[paid] if paid else [],holds_reached=list(reached),holds_released=list(released),initial=s.g,kind="private-event",latest_debit=latest,
          occurrence=occ,outstanding=[0,0],pending_arguments=list(pa),phase=phase,request_prefix=[],requested=requested,settled=settled,site="d."+occ,
          source=source,start_context=s.sc,terminal=terminal,trail_prefix=[],visit=1)
        if primitive: o["primitive"]=primitive
        if pp: o["pending_primitives"]=list(pp)
        if pc: o["pending_construction"]=list(pc)
        s.add(**o)
def paid(occ,n,act=1): return {"activation":act,"commit_ordinal":n,"definition":"d","occurrence":occ,"site":"d."+occ,"visit":1}
def place(occ,d="d"): return {"definition":d,"occurrence":occ,"site":d+"."+occ}
def opd(pos,ref,occ,n,by=None): return {"paid_event":paid(by or occ,n),"position":pos,"reference":ref,"site":place(occ)}
def commit(pair,occ,n,stage): return [dict(stage,phase="Stage"),{"debit":pair,"paid_event":paid(occ,n),"phase":"Commit","publication":stage}]
def one(r,occ,event,W,C,n,total,source,stage,**k):   # the [1,0] events
    r.ev(occ,event,[W,C],[W-1,C],total,n-1,n,[1,0],[1,0],[0,0],"Commit",
      k.pop("quote",[{"phase":"Quote","requested":[1,0]}])+[{"affordable":True,"phase":"WorkCheck"},{"pair":[1,0],"phase":"FullHold","unreserved":[W-1,C]}]+commit([1,0],occ,n,stage),
      source,{"commit":paid(occ,n)},reached=[[1,0]],paid=[1,0],**k)
def entry(r):
    W,C=r.g
    one(r,"entry","entry",W,C,1,[1,0],{"binder":"d.p","handle":"h","reference":"x"},
      {"activation":1,"bindings":[{"binder":"d.p","bound_by_commit":1,"reference":"x"}],"definition":"d"},act=None)
def readp(r,occ,W,C,n,total,**k): one(r,occ,"local",W,C,n,total,{"binder":"d.p","bound_by_commit":1,"reference":"x"},{"reference":"x"},**k)
def readl(r,occ,lab,W,C,n,total,**k): one(r,occ,"literal",W,C,n,total,{"literal":lab,"reference":lab},{"reference":lab},**k)
def frame(occ,event,child,pos,completed=()): return {"activation":1,"child":child,"completed":list(completed),"definition":"d","event":event,"occurrence":occ,"position":pos,"site":"d."+occ}
def hd(pos,ref,h,kind="natural"):
    o={"access":"operand-header","contribution":h,"kind":kind,"phase":"Quote","position":pos,"reference":ref}
    if kind=="natural": o["width"]=h
    return o
def rng(pos,ref,first,last,sweep): return {"first":first,"last":last,"position":pos,"reference":ref,"sweep":sweep}
def contrib(pos,ref,h): return {"access":"argument-contribution","contribution":h,"phase":"OperandObtained","position":pos,"reference":ref}
def proj(r,p,acc=()):
    r.add(kind="public-projection",private_projection_accesses=list(acc),projection=dict(p,later_readable_state={},public_actions=[]))
UN={"position_check":"unreached","result_source":"unreached","route":"unreached"}
def stopobj(occ,axis,phase): return {"axis":axis,"definition":"d","limiting_scope":"serial-root","occurrence":occ,"phase":phase,"site":"d."+occ,"visit":1}
def divcl(ref): return {"classification":"positive","method":"validated-width","reference":ref}
def simple2(r,op,occ,**k):  # entry, read a, read b
    W,C=r.g
    entry(r)
    readp(r,"a",W-1,C,2,[2,0],pp=[frame(occ,op,"a",1)],**k)
    readl(r,"b","y",W-2,C,3,[3,0],pp=[frame(occ,op,"b",2,[opd(1,"x","a",2)])],**k)
    return {"operands":[opd(1,"x","a",2),opd(2,"y","b",3)]}
def sym(op,C,expr,row): return {"C":C,"definition":"d","expression":expr,"occurrence":op,"operands":["x","y"],"price_row":row,"profile":"a4-pair","site":"d."+op,"visit":1}

# --- example of E4-i, as a check of the printer
r=R("s","ordinary",[200,20],["d","n",1],batch="B"); s=simple2(r,"divmod","n")
dr=[rng(1,"x",3,0,"dividend"),rng(2,"y",1,0,"compare"),rng(2,"y",0,1,"subtract")]; wd={"quotient":3,"remainder":1}
st={"construction":7,"digit_ranges":dr,"header":{"arity":2,"kind":"tuple"},"natural_stages":[{"binary_digits":"100","natural":4,"reference":F(1),"role":"quotient","width":3},{"binary_digits":"1","natural":1,"reference":F(2),"role":"remainder","width":1}],"reference":F(3),"slots":[F(1),F(2)],"widths":wd}
r.ev("n","divmod",[197,20],[67,13],[133,7],3,4,[130,7],[130,7],[0,0],"Commit",[{"e4_price":{"K":3,"L":2,"R":8,"T":43,"a":4,"alpha":6,"b":2,"divisor_classification":divcl("y"),"gamma":73,"p":5,"route":"divmod.funded"},"operand_headers":[hd(1,"x",4),hd(2,"y",2)],"phase":"Quote","requested":[130,None]},{"affordable":True,"phase":"WorkCheck"},{"pair":[130,0],"phase":"WorkHold","unreserved":[67,20]},{"construction":7,"digit_ranges":dr,"phase":"SizePass","widths":wd},{"pair":[130,7],"phase":"FullHold","replaces":[130,0],"unreserved":[67,13]}]+commit([130,7],"n",4,st),s,{"commit":paid("n",4)},reached=[[130,0],[130,7]],paid=[130,7],primitive={"position_check":"unreached","result_source":{"kind":"formed-tuple","reference":F(3)},"route":"divmod.funded"})
ex=[l.strip() for l in open("compiler/m2/editions/E4/EDITION.md",encoding="utf-8") if l.startswith('{"activation":1,')][0]
print("example line equal:",dump(r.lines[-1])==ex)

# --- 05
r=R("05","ordinary",[12,1],["d","m",1]); s=simple2(r,"shl","m")
P=lambda m,p,k:{"minus":m,"plus":p,"power":k}
ev={"classification":"undetermined","deficit_image":{"kind":"point-interval","lower":P(1,1,5),"point":0,"upper":P(2,1,6)},"exact_deficit":None,"exact_width":None,"minimum":0,
 "possible_widths":{"kind":"point-interval","lower":P(0,1,5),"point":1,"upper":P(1,1,6)},"symbolic_deficit":sym("m",1,"max(0,bits(left<<right)-C)","shl.natural")}
ws=sym("m",0,"a+b+R+T+gamma-W","shl.natural"); del ws["C"]; ws["W"]=9
fr=[{"e4_price":{"a":1,"alpha":7,"b":6,"route":"shl.natural"},"operand_headers":[hd(1,"x",1),hd(2,"y",6)],"phase":"Quote","requested":[None,None]},
 {"affordable":False,"phase":"WorkCheck","size_pass":"unreached","width_evidence":ev,"work_certificate":{"available":9,"power":5,"row":"shl.natural","symbolic_deficit":ws,"width":6}}]
r.ev("m","shl",[9,1],[9,1],[3,0],3,3,[1,0],[None,None],[None,None],"WorkCheck",fr,s,{"stop":stopobj("m","work","WorkCheck")},primitive=UN)
proj(r,{"stop":{"axis":"work"}}); r05=r

# --- 09
r=R("09","ordinary",[150,4],["d","q",1]); s=simple2(r,"divmod","q")
ev={"classification":"short","deficit_image":{"kind":"interval","lower":1,"upper":8},"exact_deficit":None,"exact_width":None,"minimum":1,"possible_widths":{"kind":"interval","lower":5,"upper":12},
 "symbolic_deficit":sym("q",4,"max(0,3+bits(quotient)+bits(remainder)-C)","divmod.funded")}
fr=[{"e4_price":{"K":5,"L":4,"R":12,"T":45,"a":8,"alpha":12,"b":4,"divisor_classification":divcl("y"),"gamma":181,"p":5,"route":"divmod.funded"},"operand_headers":[hd(1,"x",8),hd(2,"y",4)],"phase":"Quote","requested":[250,None]},
 {"affordable":False,"phase":"WorkCheck","size_pass":"unreached","width_evidence":ev}]
r.ev("q","divmod",[147,4],[147,4],[3,0],3,3,[1,0],[250,None],[103,None],"WorkCheck",fr,s,{"stop":stopobj("q","work","WorkCheck")},primitive=UN)
proj(r,{"stop":{"axis":"work"}}); r09=r

# --- 06
r=R("06","linked-exact",[200,9],["d","q",1],sched={"after":"commit","cause":"power","selection":["d","q",1]})
t=dict(frame("t","tuple","q",1),contribution_reads=[]); s=simple2(r,"divmod","q",pc=[t])
st={"construction":6,"digit_ranges":[rng(1,"x",1,0,"remainder-emission")],"header":{"arity":2,"kind":"tuple"},
 "natural_stages":[{"binary_digits":"0","natural":0,"reference":F(1),"role":"quotient","width":1},{"binary_digits":"11","natural":3,"reference":F(2),"role":"remainder","width":2}],
 "reference":F(3),"slots":[F(1),F(2)],"widths":{"quotient":1,"remainder":2}}
fr=[{"e4_price":{"K":1,"L":2,"R":6,"T":40,"a":2,"alpha":6,"b":4,"divisor_classification":divcl("y"),"gamma":12,"p":5,"route":"divmod.short"},"operand_headers":[hd(1,"x",2),hd(2,"y",4)],"phase":"Quote","requested":[64,6]},
 {"construction_affordable":True,"phase":"PairCheck","work_affordable":True},{"pair":[64,6],"phase":"FullHold","unreserved":[133,3]}]+commit([64,6],"q",4,st)
r.ev("q","divmod",[197,9],[133,3],[67,6],3,4,[64,6],[64,6],[0,0],"Commit",fr,s,
 {"commit":paid("q",4),"stop":{"after":"commit","cause":"power","committed_pair":[67,6],"committed_prefix":4,"definition":"d","occurrence":"q","outstanding_at_stop":[0,0],"phase":"HostStop","scheduled_stage":"after_commit","site":"d.q","visit":1}},
 reached=[[64,6]],paid=[64,6],primitive={"position_check":"unreached","result_source":{"kind":"formed-tuple","reference":F(3)},"route":"divmod.short"},pc=[t])
proj(r,{"available":[133,3],"selected_debit":[64,6],"stop":{"cause":"power"}}); r06=r

# --- 08
N=["builtin","none"]; E=["builtin","empty-tuple"]
r=R("08","ordinary",[100,10],["d","c",1],cover={"f":"coverage-unestablished"})
ca={"activation":1,"child":"o","completed":[],"definition":"d","occurrence":"c","position":1,"site":"d.c","target":"f"}
tf=dict(frame("t","tuple","a1",1),contribution_reads=[])
entry(r)
readp(r,"a1",99,10,2,[2,0],pa=[ca],pp=[frame("o","or","t",1)],pc=[tf])
r.ev("t","tuple",[98,10],[94,8],[6,2],2,3,[4,2],[4,2],[0,0],"Commit",
 [{"arity":1,"contribution_reads":[contrib(1,"x",2)],"phase":"Quote","requested":[4,2]},{"construction_affordable":True,"phase":"PairCheck","work_affordable":True},{"pair":[4,2],"phase":"FullHold","unreserved":[94,8]}]
 +commit([4,2],"t",3,{"header":{"arity":1,"kind":"tuple"},"reference":F(1),"slots":["x"]}),
 {"operands":[opd(1,"x","a1",2)]},{"commit":paid("t",3)},reached=[[4,2]],paid=[4,2],pa=[ca],pp=[frame("o","or","t",1)])
readp(r,"a",94,8,4,[7,2],pa=[ca],pp=[frame("o","or","a",2,[opd(1,F(1),"t",3)])])
r.ev("o","or",[93,8],[89,8],[11,2],4,5,[4,0],[4,0],[0,0],"Commit",
 [{"e4_price":{"R":0,"T":0,"alpha":3,"contributions":[1,2],"gamma":1,"route":"or.wrong-kind"},"operand_headers":[hd(1,F(1),1,"tuple"),hd(2,"x",2)],"phase":"Quote","requested":[4,0]},
  {"affordable":True,"phase":"WorkCheck"},{"pair":[4,0],"phase":"FullHold","unreserved":[89,8]}]+commit([4,0],"o",5,{"construction":0,"reference":N}),
 {"operands":[opd(1,F(1),"t",3),opd(2,"x","a",4)]},{"commit":paid("o",5)},reached=[[4,0]],paid=[4,0],pa=[ca],
 primitive={"position_check":"unreached","result_source":{"kind":"admitted-none","reference":N},"route":"or.wrong-kind"})
arg=[{"paid_event":paid("o",5),"position":1,"reference":N}]
one(r,"c","call",89,8,6,[12,2],{"child_sites":["o"],"formals":["f.q"],"target":"f"},{"activation":2,"bindings":[{"binder":"f.q","bound_by_commit":6,"reference":N}],"definition":"f"},
 quote=[{"phase":"Quote","prepayment":arg,"requested":[1,0]}])
r.add(kind="private-structure",activation=1,available=[88,8],call_commit_ordinal=6,callee_activation=2,committed_prefix=6,definition="d",
 failure={"argument_references":[N],"definition":"f","held":[]},occurrence="c",phase="RuleSelection",ready_arguments=arg,
 rejected=[{"accesses":[{"access":"pattern-header","header":{"alternative":0,"choice":"option","count":2,"kind":"case"},"parameter_position":1,"payload_depth":0,"phase":"RuleSelection","reference":N}],
  "discarded_bindings":[],"failing_position":1,"failure":{"expected":["option",2,1],"observed":["option",2,0],"payload_depth":0,"reason":"different-tag"},"rule":0}],
 selection="unmatched",site="d.c",start_context=r.sc,target="f",transition="rule-selection",visit=1)
acc=lambda **k:dict(k,failure_argument=1,observer="ordinary",phase="Projection")
proj(r,{"failure":{"held":[],"payload":{"arguments":["option.0(⟨⟩)"],"definition":"f"}}},
 [acc(access="construction-header",reference=N),acc(access="construction-slot",reference=N,obtained_reference=E,position=1),acc(access="construction-header",reference=E)]); r08=r
for n,r in (("05",r05),("06",r06),("08",r08),("09",r09)):
    open("answers/%s.jsonl"%n,"w",encoding="utf-8",newline="\n").write("".join(dump(l)+"\n" for l in r.lines))
    for l in r.lines: print(n,l["kind"],l.get("site"),l.get("balances_before"),l.get("settled"),len(l))
