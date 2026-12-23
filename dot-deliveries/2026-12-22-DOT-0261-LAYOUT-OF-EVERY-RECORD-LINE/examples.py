"""Three independent small hand-transcribed streams.
These are synthetic source readings, not captured compiler outputs.
"""
from pathlib import Path
from check_layout import canon,check,compare
from copy import deepcopy
ROOT=Path(__file__).parent
Z=[0,0]
def site(d,o): return dict(definition=d,occurrence=o,site=d+"."+o)
def paid(d,o,k,a=1): return dict(site(d,o),activation=a,commit_ordinal=k,visit=1)
def binding(d,p,k,r): return dict(binder=d+"."+p,bound_by_commit=k,reference=r)
def base_ctx(name,grant,sel):
    return dict(admission="admitted",admission_map="a",admitted_input="one",build="desk",choices={"option":2,"order":3,"truth":2},descriptors={"canonical":"K0","hash":"H0","profile":"a3a-pair"},entry="main",export="b",grant=dict(W=grant[0],C=grant[1]),offered=["offer"],program=name,schedule="no-external-interruption",scope="root",selection=sel)
def plus(a,b): return [x+y for x,y in zip(a,b)]
def minus(a,b): return [x-y for x,y in zip(a,b)]
class Hand:
    def __init__(self,name,grant,sel,observer="ordinary"):
        self.name=name;self.grant=grant;self.ctx=base_ctx(name,grant,sel);self.obs=observer;self.rows=[];self.spent=Z;self.latest=Z;self.n=0;self.sample=None
    def common(self): return dict(batch="desk",start=self.name,observer=self.obs)
    def avail(self): return minus(self.grant,self.spent)
    def event(self,d,o,event,source,publication,q=(1,0),activation=1,quote=None,check_fragment=None,fragments=None,holds=None,extra=None):
        q=list(q);p=paid(d,o,self.n+1,activation or 1);after=plus(self.spent,q);before=self.avail()
        quote=dict(quote or {},phase="Quote",requested=(quote or {}).get("requested",q))
        if fragments is None:
            fragments=[quote,check_fragment or dict(phase="WorkCheck",affordable=True),dict(phase="FullHold",pair=q,unreserved=minus(before,q))]
        fragments=fragments+[dict(publication,phase="Stage"),dict(phase="Commit",debit=q,paid_event=p,publication=publication)]
        row=dict(self.common(),**site(d,o),activation=activation,attempted_debit=q,balances_before=before,committed_pair=after,committed_prefix_after=self.n+1,committed_prefix_before=self.n,debit_attempted=True,deficits=Z,event=event,event_debit=q,fragments=fragments,held_account=[],holds_consumed=[q],holds_reached=holds or [q],holds_released=[],initial=self.grant,kind="private-event",latest_debit=q,outstanding=Z,pending_arguments=[],phase="Commit",request_prefix=[],requested=q,settled=minus(self.grant,after),source=source,start_context=self.ctx,terminal={"commit":p},trail_prefix=[],visit=1)
        row.update(extra or {})
        self.rows.append(row);self.n+=1;self.spent=after;self.latest=q
        if self.ctx["selection"]==[d,o,1]: self.sample=(q,self.avail())
        return p
    def start(self):
        return self.event("main","entry","entry",dict(binder="main.x",handle="offer",reference="one"),dict(activation=1,definition="main",bindings=[binding("main","x",1,"one")]),activation=None)
    def project(self,result,accesses):
        p=dict(later_readable_state={},public_actions=[],result=result)
        if self.obs=="linked-exact":
            p["selected_debit"],p["available"]=self.sample or (Z,self.avail())
        self.rows.append(dict(self.common(),kind="public-projection",private_projection_accesses=accesses,projection=p))
    def access(self,kind,r,**kw):return dict(access=kind,reference=r,observer=self.obs,phase="Projection",**kw)
def operand(d,o,pos,p,r):return dict(paid_event=p,position=pos,reference=r,site=site(d,o))
def arg(pos,p,r):return dict(paid_event=p,position=pos,reference=r)
def pframe(d,o,event,pos,child,completed):
    return dict(site(d,o),activation=1,event=event,position=pos,child=child,completed=completed)
def add():
    h=Hand("add-one-one",[27,2],["main","sum",1],"linked-exact");h.start()
    a=h.event("main","left","literal",dict(literal="one",reference="one"),dict(reference="one"),extra={"pending_primitives":[pframe("main","sum","add",1,"left",[])]})
    a=operand("main","left",1,a,"one")
    b=h.event("main","right","literal",dict(literal="one",reference="one"),dict(reference="one"),extra={"pending_primitives":[pframe("main","sum","add",2,"right",[a])]})
    b=operand("main","right",2,b,"one")
    # Hand arithmetic: a=b=m=1, R=2, p=bits(8)=4, T=16, work=24.
    # low bit reads left/right once each; carry is emitted, not read.
    q=[24,2];r=["formed",1]
    headers=[dict(access="operand-header",contribution=1,kind="natural",phase="Quote",position=i,reference="one",width=1) for i in [1,2]]
    reads=[dict(digit=1,index=0,position=i,reference="one") for i in [1,2]]
    publication=dict(accesses=[dict(access="natural-payload",phase="Stage",position=i,reference="one") for i in [1,2]],binary_digits="10",interned=False,natural=2,reference=r,width=2)
    fragments=[dict(phase="Quote",requested=[24,None],natural_add_price=dict(R=2,T=16,left_width=1,m=1,p=4,right_width=1,work=24),operand_headers=headers),dict(phase="WorkCheck",affordable=True),dict(phase="WorkHold",pair=[24,0],unreserved=[0,2]),dict(phase="SizePass",construction=2,digit_reads=reads),dict(phase="FullHold",pair=q,replaces=[24,0],unreserved=Z)]
    h.event("main","sum","add",dict(operands=[a,b]),publication,q=q,fragments=fragments,holds=[[24,0],q],extra={"primitive":dict(position_check="unreached",result_source=dict(kind="constructed-sum",reference=r),route="natural-add")})
    h.project(2,[h.access("natural-payload",r)])
    return h.rows
def call_tuple():
    # This table is a layout sketch conditional on the pending frame fields
    # transcribed below; not a statement about runtime ticket or name allocation.
    h=Hand("call-tuple",[10,3],["main","call",1]);h.start()
    pending=dict(activation=1,definition="main",occurrence="call",site="main.call",position=1,child="local",completed=[],target="pack")
    p=h.event("main","local","local",dict(binder="main.x",bound_by_commit=1,reference="one"),dict(reference="one"),extra={"pending_arguments":[pending]})
    h.event("main","call","call",dict(child_sites=["local"],formals=["pack.y"],target="pack"),dict(activation=2,definition="pack",bindings=[binding("pack","y",3,"one")]),quote={"prepayment":[arg(1,p,"one")]})
    completed=[]; contrib=[]
    for pos,child in [(1,"l"),(2,"r")]:
        frame=dict(site("pack","pair"),activation=2,event="tuple",child=child,position=pos,completed=list(completed),contribution_reads=list(contrib))
        p=h.event("pack",child,"local",dict(binder="pack.y",bound_by_commit=3,reference="one"),dict(reference="one"),activation=2,extra={"pending_construction":[frame]})
        completed.append(operand("pack",child,pos,p,"one"))
        contrib.append(dict(access="argument-contribution",contribution=1,phase="OperandObtained",position=pos,reference="one"))
    r=["formed",1];h.event("pack","pair","tuple",dict(operands=completed),dict(header={"arity":2,"kind":"tuple"},interned=False,reference=r,slots=["one","one"]),activation=2,q=[5,3],quote={"arity":2,"contribution_reads":contrib},check_fragment={"phase":"PairCheck","work_affordable":True,"construction_affordable":True})
    h.project("⟨1,1⟩",[h.access("construction-header",r),h.access("construction-slot",r,position=1,obtained_reference="one"),h.access("natural-payload","one"),h.access("construction-slot",r,position=2,obtained_reference="one"),h.access("natural-payload","one")])
    return h.rows
def refused():
    return [dict(batch="desk",start="missing-grant",observer="ordinary",kind="pre-entry",report=dict(category="configuration",cause="missing-required-grant",detail="missing-required-grant",locus={"kind":"export","export":"b"},phase="pre-entry",subject={"kind":"program","program":"missing-grant"}))]
def refused_step():
    h=Hand("entry-work-cut",[0,0],["main","entry",1],"linked-exact")
    stop=dict(site("main","entry"),axis="work",limiting_scope="root",phase="WorkCheck",visit=1)
    row=dict(h.common(),**site("main","entry"),activation=None,attempted_debit=None,balances_before=Z,committed_pair=Z,committed_prefix_after=0,committed_prefix_before=0,debit_attempted=False,deficits=[1,0],event="entry",event_debit=Z,fragments=[{"phase":"Quote","requested":[1,0]},{"phase":"WorkCheck","affordable":False}],held_account=[],holds_consumed=[],holds_reached=[],holds_released=[],initial=Z,kind="private-event",latest_debit=Z,outstanding=Z,pending_arguments=[],phase="WorkCheck",request_prefix=[],requested=[1,0],settled=Z,source={"binder":"main.x","handle":"offer","reference":"one"},start_context=h.ctx,terminal={"stop":stop},trail_prefix=[],visit=1)
    projection=dict(h.common(),kind="public-projection",private_projection_accesses=[],projection=dict(available=Z,later_readable_state={},public_actions=[],selected_debit=Z,stop={"axis":"work"}))
    return [row,projection]
def stream(rows):return b"".join(canon(r) for r in rows)
def run():
    examples={"add":add(),"call-tuple":call_tuple(),"work-cut":refused_step(),"pre-entry":refused()}
    for name,rows in examples.items():
        data=stream(rows);(ROOT/(name+".jsonl")).write_bytes(data)
        result=check(data);print(name,len(rows),"lines",len(data),"bytes",result);assert result.startswith("OK")
    data=stream(examples["add"]);rows=deepcopy(examples["add"])
    # Ordinary layout contrasts, not compiler mutations or hostile inputs.
    rows[-1]["observer"]="ordinary"
    print("projection observer contrast",check(stream(rows)))
    assert check(stream(rows)).startswith("line 5:")
    rows=deepcopy(examples["call-tuple"]);del rows[5]["fragments"][1]["construction_affordable"]
    print("paired-check missing-field contrast",check(stream(rows)))
    assert check(stream(rows)).startswith("line 6:")
    print("incomplete ordinary stream",check(data.rsplit(b"\n",2)[0]+b"\n"))
    assert check(data.rsplit(b"\n",2)[0]+b"\n").startswith("line 5:")
    print("pre-entry followed by result contrast",check(stream(examples["pre-entry"]+examples["add"][-1:])))
    assert check(stream(examples["pre-entry"]+examples["add"][-1:])).startswith("line 2:")
    print("equal benign pair",compare(data,data))
    assert compare(data,data).startswith("OK")
    rr=deepcopy(examples["pre-entry"]);rr[0]["start"]="other-missing-grant"
    print("different benign purchases",compare(stream(examples["pre-entry"]),stream(rr)))
    assert compare(stream(examples["pre-entry"]),stream(rr)).startswith("line 1, byte ")
    print("10/10 bounded layout outcomes matched")
if __name__=="__main__":run()
