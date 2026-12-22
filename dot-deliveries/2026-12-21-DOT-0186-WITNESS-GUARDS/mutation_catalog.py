"""Each variant applies to a fresh copy of frozen model_v1; no cumulative edits."""
import re
from pathlib import Path

BASE=Path(__file__).with_name("model_v1.py").read_text()
SPEC={}
def a(name,method,old,new,channel="semantic"):
    SPEC.setdefault(name,[channel,[]])[1].append((method,old,new))
def block(s,n): return "\n".join(" "*n+ln if ln else "" for ln in s.split("\n"))
def insert(name,method,anchor,body,channel="semantic"):
    a(name,method,anchor,block(body,len(anchor)-len(anchor.lstrip()))+"\n"+anchor,channel)
def after(name,method,anchor,body,channel="semantic"):
    a(name,method,anchor,anchor+"\n"+block(body,len(anchor)-len(anchor.lstrip())),channel)
def skip(name,method,anchor,body,channel="semantic"):
    a(name,method,anchor,block(body,len(anchor)-len(anchor.lstrip())),channel)
def op(source, edits):
    for method,old,new in edits:
        i=source.index("    def "+method+"(")
        m=re.search(r"\n(?:    def |def |if __name__==)",source[i+6:])
        j=i+6+m.start() if m else len(source)
        frag=source[i:j]
        if frag.count(old)!=1: raise ValueError((method,frag.count(old),old))
        source=source[:i]+frag.replace(old,new,1)+source[j:]
    return source

ready='        self.record("ready",key=[d,s,v],activation=a,target=target,args=[x.obj() for x in args],pair=self.balances(),plan=plan_m+plan_c)'
argloop='        args=[]\n        for i,child in enumerate(children):\n            try:\n                args.append(self.eval(d,child,env,a,depth))\n            except End:\n                self.record("recoverable-pending",key=[d,s,v],activation=a,position=i+1,prior=[x.obj() for x in args])\n                raise'
guardloop='        for typ,index,definition,positions in plan_m+plan_c:\n            passed=self.test(d,s,v,a,depth,target,typ,index,definition,[args[i] for i in positions])\n            if not passed:\n                self.failure("guard",target,args,{"key":[d,s,v],"activation":a},[typ,index])'
call_quote='            q,_=self.event(d,s,v,a,"call",1,0,stage,{"target":target,"args":[x.obj() for x in args],"witness":witness})'
call_entry='        result=self.dispatch(target,args,uid,depth+1,[d,s,v])'
call_rc='        result=self.result(target,result,[d,s,v],uid,("written",d,s,v))'
fallback='            self.record("dispatch",key=[d,s,v],state="unreached",target=target)'
test_base='        base={"key":[d,label,v],"trigger":[d,s,trigger],"role":[typ,index],"name":definition,"reused":[x.obj() for x in args]}'
test_quote='            self.event(d,label,v,a,"test",1,0,stage,base)'
test_body='            x=self.dispatch(definition,args,uid,depth+1,[d,label,v])'
test_rc='            x=self.result(definition,x,[d,label,v],uid,("implicit",d,label,v))'
own_label='            label_state="test-failure" if e.role=="failure" else ("result-check-exhausted" if e.role=="result" else "body-cut")'
body_label='            label_state="test-failure" if e.role=="failure" else "body-cut"'
settle='        self.record("test-settlement",**base,state="accept" if accepted else "reject",returned=x.obj(),callee_activation=uid)'
rc_get='        disposition=self.x["result_maps"][check][out.ref]'
rc_record='        self.record("result-check",key=callkey,activation=uid,definition=target,map=check,obtained=out.obj(),disposition=disposition,pair=self.balances())'
rc_failure='            self.failure("result",target,[out],{"key":callkey,"activation":uid},"result")'
rc_stop='        raise End({"stop":"result-check-allowance"},{"key":callkey,"activation":uid,"map":check,"invocation":site_role},"result")'
witness='        witness=[x.witness for x in args]'
paid_app='        self.paid.append({"index":q,"key":[d,s,visit],"activation":act,"debit":[w,c]})'
run_stop='            public=e.public;loc=e.loc'
sample='        sample=self.sample if self.sample is not None else {"debit":[0,0],"available":self.balances()}'
missing='                            add("missing-membership-test",["call",d,s,at+1])'
reason='                return {"class":"pre-entry","public":{"report":reasons[0]},"private":None}'
roles='            if self.selection_class(d,s)=="structural":'
arg_reversed='''        got={}
        for i in reversed(range(len(children))):
            try:
                got[i]=self.eval(d,children[i],env,a,depth)
            except End:
                self.record("recoverable-pending",key=[d,s,v],activation=a,position=i+1,prior=[x.obj() for x in got.values()])
                raise
        args=[got[i] for i in range(len(children))]'''
a("ARG_REVERSED","call",argloop,arg_reversed)
for name,role in (("CUT_RUNS_LATER_ARG","cut"),("FAIL_RUNS_LATER_ARG","failure")):
    a(name,"call",argloop,argloop.replace("except End:","except End as e:").replace("                raise",block(f'''if e.role=={role!r} and i+1<len(children):
    try:
        self.eval(d,children[i+1],env,a,depth)
    except End:
        pass
raise''',16)))
early=argloop.replace('        args=[]','        args=[]\n        early=False').replace("            except End:",block('''    if i==0 and len(children)>1 and members.get("0") is not None:
        early=True
        if not self.test(d,s,v,a,depth,target,"membership",1,members["0"],[args[0]]):
            self.failure("guard",target,args,{"key":[d,s,v],"activation":a},["membership",1])
except End:''',12))
a("GUARD_BEFORE_READY","call",argloop,early)
a("GUARD_BEFORE_READY","call",guardloop,guardloop.replace("            passed=",block('''if early and typ=="membership" and index==1:
    continue
passed=''',12)))
a("READY_REVERSES_REFS","call",ready,ready.replace("for x in args","for x in reversed(args)"),"evidence")
a("READY_COLLAPSES_ORIGINS","call",ready,ready.replace("x.obj() for x in args",'{**x.obj(),"witness":next(y.witness for y in args if y.ref==x.ref),"producer":next(y.producer for y in args if y.ref==x.ref)} for x in args'),"evidence")
a("READY_WRONG_BALANCE","call",ready,ready.replace("self.balances()", '[self.grant["W"],self.grant["C"]]'),"evidence")
for nm,w,c in (("READY_EXTRA_DEBIT",1,0),("READY_CELL",0,1)):
    after(nm,"call",ready,f'self.event(d,s+".ready",v,a,"bogus-ready",{w},{c})')
for nm,plan in (("MEMBER_REVERSED","list(reversed(plan_m))+plan_c"),("CONDITIONS_FIRST","plan_c+plan_m"),("CONDITIONS_REVERSED","plan_m+list(reversed(plan_c))"),("SKIP_SECOND_MEMBER","[x for x in plan_m if x[1]!=2]+plan_c"),("SKIP_SECOND_CONDITION","plan_m+[x for x in plan_c if x[1]!=2]")):
    a(nm,"call",guardloop,guardloop.replace("plan_m+plan_c",plan))
for nm,expr in (("MEMBER_WRONG_POSITION", '[(i+1)%len(args) for i in positions] if typ=="membership" else positions'),("CONDITION_WRONG_POSITION",'[(i+1)%len(args) for i in positions] if typ=="condition" else positions'),("CONDITION_SORT_POSITIONS",'sorted(positions) if typ=="condition" else positions')):
    a(nm,"call",guardloop,guardloop.replace("for i in positions","for i in ("+expr+")"))
insert("REREAD_GUARD_ARG","test",test_quote,'''for i,x in enumerate(args):
    self.event(d,label+".reread"+str(i+1),v,a,"bogus-read",1,0,x.obj())''')
insert("MEMO_TEST","test",test_base,'''memo=(definition,tuple(x.ref for x in args))
if not hasattr(self,"memo"):
    self.memo={}
if memo in self.memo:
    return self.memo[memo]''')
insert("MEMO_TEST","test","        return accepted","self.memo[memo]=accepted")
a("ADMIT_TEST_ARITY","grounds",'if t not in self.defs or len(self.defs[t]["parameters"])!=1:',"if t not in self.defs:")
for nm,w,c in (("TEST_ZERO_WORK",0,0),("TEST_ONE_CELL",1,1)):
    a(nm,"test",test_quote,test_quote.replace('1,0,stage',f'{w},{c},stage'))
after("TEST_ASSIGNS_WITNESS","test",test_base,'base["assigned"]=[x.witness for x in args]',"evidence")
after("TEST_STAGE_BEFORE_HOLD","event",'        phases.extend(["Hold","Stage","Commit"])','if kind=="test":\n    phases[2:4]=["Stage","Hold"]',"evidence")
a("TEST_REVERSES_STAGE","test",'"bindings":[x.ref for x in args]', '"bindings":[x.ref for x in reversed(args)]',"evidence")
# Emit an incorrect Commit order without adapting execution. This is an evidence mutation only.
after("TEST_COMMIT_AFTER_BODY","test",test_body,'''self.record("bad-commit-order",key=[d,label,v],observed_after_body=True)
row=next(e for e in self.events if e["key"]==[d,label,v])
row["phases"].remove("Commit")
row["phases"].extend(["Body","Commit"])''',"evidence")
a("TEST_REUSE_ACTIVATION","test","            uid=self.allocate()","            uid=a")
a("PLAIN_TEST_SKIPS_BODY","test",test_body,test_body.replace("x=self.dispatch", 'x=self.getpool(self.index[TRUE]) if "root" in self.defs[definition] else self.dispatch'))
after("TEST_LAST_HEAD","dispatch","        rejected=[]",'''is_test=any(e["kind"]=="test" and e["key"]==callkey for e in self.events)
rule_order=list(enumerate(node["rules"]))
if is_test:
    rule_order.reverse()''')
a("TEST_LAST_HEAD","dispatch",'for i,row in enumerate(node["rules"]):','for i,row in rule_order:')
insert("TEST_FREE_BODY","event","        before=self.balances()",'''if kind!="test" and any(e["kind"]=="test" and (e.get("stage") or {}).get("callee_activation")==act for e in self.events):
    w,c=0,0''')
a("ACCEPT_TRUTH_ONE_AS_FALSE","test","        if x.val==TRUE:\n            accepted=True","        if x.val==TRUE:\n            accepted=False")
a("REJECT_TRUTH_ZERO_AS_TRUE","test","        elif x.val==FALSE:\n            accepted=False","        elif x.val==FALSE:\n            accepted=True")
a("COERCE_NONTRUTH","test","        elif x.val==FALSE:",'        elif type(x.val) is int:\n            accepted=bool(x.val)\n        elif x.val==FALSE:')
a("NONEMPTY_TRUTH_AS_VALID","test","        if x.val==TRUE:",'        if x.val==TRUE or (con(x.val) and x.val[1:4]==("truth",2,1)):')
a("ACCEPT_ENDS_TESTS","call",guardloop,guardloop+"\n            if passed:\n                break")
def guard_insert(name,lines,where='            if not passed:',channel="semantic"):
    a(name,"call",guardloop,guardloop.replace(where,where+"\n"+block(lines, len(where)-len(where.lstrip())+4)),channel)
guard_insert("REJECT_RUNS_NEXT",'''remaining=plan_m+plan_c
j=next(i for i,p in enumerate(remaining) if p[:2]==(typ,index))
if j+1<len(remaining):
    t,k,f,ps=remaining[j+1]
    try:
        self.test(d,s,v,a,depth,target,t,k,f,[args[i] for i in ps])
    except End:
        pass''')
def bogus_quote():
    return '''self.record("illegal-written-quote",key=[d,s,v],pair=self.balances(),args=[x.obj() for x in args])'''
guard_insert("REJECT_QUOTE_ONLY",bogus_quote(),channel="evidence")
a("UNPAID_AS_REJECT","test",'            self.record("test-settlement",**base,state="unpaid-test",stop=e.loc)\n            raise','            self.record("test-settlement",**base,state="unpaid-test",stop=e.loc)\n            return False')
after("UNPAID_RELABEL_STOP","test",'            self.record("test-settlement",**base,state="unpaid-test",stop=e.loc)','e.loc={**e.loc,"key":[d,s,trigger]}',"evidence")
after("BODY_CUT_AS_REJECT","test",body_label,'if e.role!="failure":\n    return False')
after("BODY_CUT_RELABEL","test",body_label,'if e.role!="failure":\n    e.loc={**e.loc,"key":[d,label,v]}',"evidence")
def wrap_test(name,body):
    at='            passed=self.test(d,s,v,a,depth,target,typ,index,definition,[args[i] for i in positions])'
    a(name,"call",guardloop,guardloop.replace(at,"            try:\n    "+at+"\n            except End as e:\n"+block(body,16)+"\n                raise"))
wrap_test("TEST_FAILURE_REWRAP",'''if e.role=="failure":
    self.failure("guard",target,args,{"key":[d,s,v],"activation":a},[typ,index])''')
wrap_test("FAILED_TEST_NEXT",'''if e.role=="failure":
    remaining=plan_m+plan_c
    j=next(i for i,p in enumerate(remaining) if p[:2]==(typ,index))
    if j+1<len(remaining):
        t,k,f,ps=remaining[j+1]
        try:
            self.test(d,s,v,a,depth,target,t,k,f,[args[i] for i in ps])
        except End:
            pass''')
wrap_test("CUT_TEST_WRITTEN_QUOTE",'''if e.role!="failure":
    '''+bogus_quote())
SPEC["CUT_TEST_WRITTEN_QUOTE"][0]="evidence"
after("NO_GUARDS_COST","call",ready,'if not (plan_m or plan_c):\n    self.event(d,s+".guard-clear",v,a,"bogus-no-guard",1,0)')
insert("QUOTE_BEFORE_TESTS","call",guardloop,'''if plan_m or plan_c:
    '''+bogus_quote(),"evidence")
a("WRITTEN_QUOTE_SWAP_REFS","call",call_quote,call_quote.replace("for x in args","for x in reversed(args)"),"evidence")
a("WRITTEN_WITNESS_TEST_EVENT","call",call_quote,call_quote.replace('"witness":witness','"witness":([len(self.paid)]+witness[1:] if plan_m or plan_c else witness)'),"evidence")
a("WRITTEN_WITNESS_COLLAPSE","call",call_quote,call_quote.replace('"witness":witness','"witness":[next(y.witness for y in args if y.ref==x.ref) for x in args]'),"evidence")
after("WRITTEN_REFUSAL_LOSES_TEST","call",fallback,'''if plan_m or plan_c:
    self.paid[:]=[p for p in self.paid if not(p["key"][0]==d and p["key"][1].startswith(s+".") and p["activation"]==a)]''',"evidence")
after("WRITTEN_REFUSAL_SELECTS","call",fallback,'''if "rules" in self.defs[target]:
    self.record("illegal-unpaid-head-inspection",key=[d,s,v],target=target)''',"evidence")
after("WRITTEN_DISPATCH_BEFORE_COMMIT","call",call_entry,'''row=next(e for e in self.events if e["kind"]=="call" and e["key"]==[d,s,v])
row["phases"].remove("Commit")
row["phases"].extend(["Select","Commit"])''',"evidence")
fal='                self.failure("guard",target,args,{"key":[d,s,v],"activation":a},[typ,index])'
for nm,new,k in (
    ("REJECTION_NAMES_TEST",fal.replace('"guard",target','"guard",definition'),"semantic"),
    ("REJECTION_MEMBER_ZERO_BASED",fal.replace("[typ,index]",'[typ,index-1 if typ=="membership" else index]'),"semantic"),
    ("REJECTION_COND_ZERO_BASED",fal.replace("[typ,index]",'[typ,index-1 if typ=="condition" else index]'),"semantic"),
    ("REJECTION_REVERSES_ARGS",fal.replace("target,args","target,list(reversed(args))"),"semantic"),
    ("REJECTION_WRONG_SITE",fal.replace("[d,s,v]",'[d,s+"."+typ+"("+str(index)+")",v]'),"evidence")):
    a(nm,"call",fal,new,k)
insert("VERDICT_CHARGE","test",settle,'self.event(d,label+".verdict",v,a,"bogus-verdict",1,0)')
guard_insert("REJECT_CELL",'self.event(d,s+".rejected",v,a,"bogus-guard-refusal",0,1)')
insert("FORWARD_CHARGE","call",'''        return Value(result.val,result.ref,q,{"event":[d,s,v],"activation":a,"body":result.obj()})''',
       'self.event(d,s+".forward",v,a,"bogus-forwarding",1,0)')
a("IMPLICIT_SITE_COLLAPSE","test",'        label=f"{s}.{typ}({index})"','        label=f"{s}.guard"')
a("IMPLICIT_VISIT_RESET","test","        v=self.visit(d,label)","        v=1")
a("ORIGIN_TRIGGER_VISIT_ONE","test",test_base,test_base.replace('[d,s,trigger]','[d,s,1]'),"evidence")
a("ORIGIN_MISSING_CHECK","test",test_base,test_base.replace('"role":[typ,index],',''),"evidence")
a("ORIGIN_REVERSES_REFS","test",test_base,test_base.replace("for x in args","for x in reversed(args)"),"evidence")
insert("UNPAID_ALLOCATES_TEST","test",'            self.record("test-settlement",**base,state="unpaid-test",stop=e.loc)','self.allocate()',"evidence")
a("READY_RECORD_LATE","call",ready+"\n"+guardloop,guardloop+"\n"+ready,"evidence")
a("VERDICT_RECORD_MERGE","test",settle,settle.replace('"accept" if accepted else "reject"','"settled"'),"evidence")
a("LOSS_OF_TEST_DISPOSITION","record",'        self.rec.append({"type":tag,**kw})','        if tag=="test-settlement" and kw.get("state") not in ("accept","reject"):\n            kw["state"]="unfinished"\n        self.rec.append({"type":tag,**kw})',"evidence")
for nm,key in (("INNER_DROP_ENCLOSING_TEST","trigger"),("INNER_DROP_CUT_ORIGIN","stop")):
    a(nm,"record",'        self.rec.append({"type":tag,**kw})',f'''        if tag=="test-settlement" and kw.get("state") in ("body-cut","result-check-exhausted"):
            kw.pop({key!r},None)
        self.rec.append({{"type":tag,**kw}})''',"evidence")
after("DROP_PRIOR_PAID_RECORD","run",run_stop,'''prior=next((i for i,p in enumerate(self.paid) if any(e["key"]==p["key"] and e["kind"]=="test" for e in self.events)),None)
if prior is not None:
    self.paid.pop(prior)''',"evidence")
for nm,key,val in (("TEST_MATCH_RULE_ID","rule","kw['rule']+1"),("TEST_MATCH_OMIT_SUBST","substitution","{}")):
    a(nm,"record",'        self.rec.append({"type":tag,**kw})',f'''        if tag=="match" and any(e["kind"]=="test" and e["key"]==kw["key"] for e in self.events):
            kw[{key!r}]={val}
        self.rec.append({{"type":tag,**kw}})''',"evidence")
after("PROJECT_PRIVATE_STOP","run",run_stop,'''if e.role=="cut" and any(r["type"]=="test-settlement" and r.get("stop")==loc for r in self.rec):
    public={**public,"privately-refused":loc}''')
a("UNKNOWN_ASSUME_YES","call",guardloop,guardloop.replace("            passed=",block('if typ=="membership":\n    continue\npassed=',12)))
a("NULL_ASSUME_YES","grounds",missing,"                            continue")
a("NULL_ASSUME_YES","call",'for i,t in sorted(members.items(),key=lambda kv:int(kv[0]))]', 'for i,t in sorted(members.items(),key=lambda kv:int(kv[0])) if t is not None]')
a("SKIP_REVISIT_MEMBER","call",guardloop,guardloop.replace("            passed=",block('if typ=="membership" and v>1:\n    continue\npassed=',12)))
a("MEMBER_REJECT_FALLTHROUGH","call",fal,'                if typ!="membership":\n    '+fal)
a("MISSING_AS_UNKNOWN","grounds",missing,missing.replace('missing-membership-test','unknown-membership-test'))
a("CONDITION_AS_MEMBERSHIP_TAG","call",fal,fal.replace('[typ,index]','["membership",index]'))
a("MISSING_WRONG_SUBJECT","grounds",missing,missing+'\n                            reasons[-1]["subject"]=t')
a("MISSING_WRONG_CALL","grounds",missing,missing.replace('"call",d,s,','"call",target,s,'))
a("MISSING_WRONG_POSITION","grounds",missing,missing.replace("at+1","at"))
a("MISSING_WRONG_CAUSE","grounds",missing,missing.replace("missing-membership-test","unknown-descriptor"))
a("DEFER_MISSING_TO_REACH","grounds",missing,"                            continue")
a("DEFER_MISSING_TO_REACH","call",guardloop,guardloop.replace("            passed=",block('''if typ=="membership" and definition is None:
    self.failure("guard",target,args,{"key":[d,s,v],"activation":a},[typ,index])
passed=''',12)))
a("PREENTRY_SUBTRACT_GRANT","run",reason,reason.replace('"private":None','"private":{"paid":[{"key":[self.entry,"entry",1],"debit":[1,0]}],"pair":[None if self.current["W"] is None else max(0,self.current["W"]-1),self.current["C"]]}'),"evidence")
a("PREENTRY_SYNTH_SAMPLE","run",reason,reason.replace('"report":reasons[0]','"report":reasons[0],**({"selected":{"debit":[0,0],"available":self.balances()}} if self.observer=="linked-exact" else {})'))
a("OMIT_GUARD_EFFECT","grounds",'"possible_guard_failure":bool(guards or any(item.get("conditions") for item in self.defs.values()))','"possible_guard_failure":False',"manifest")
for nm,old,new in (("BUILD_GUARD_WRONG_SITE",'"call":[d,s]','"call":[t,s]'),("BUILD_GUARD_WRONG_TEST",'"test":t','"test":target'),("BUILD_GUARD_WRONG_TARIFF",'"rule":"T1"','"rule":"P-Call"')):
    a(nm,"grounds",'guards.append({"call":[d,s],"position":at+1,"test":t,"rule":"T1"})','guards.append({"call":[d,s],"position":at+1,"test":t,"rule":"T1"})'.replace(old,new),"manifest")
a("TRUE_COND_BYPASSES_MEMBER","call",fal,'                if typ!="membership" or not plan_c:\n    '+fal)
# Comparison of implementation variant passing result before its disposition is recorded is represented by order evidence.
a("REACH_RESULT_LATE","call",call_rc,'''        if self.defs[target].get("result_check") is not None:
            self.record("early-release",key=[d,s,v],obtained=result.obj())
'''+call_rc,"evidence")
a("EXHAUST_AS_WORK","result",rc_stop,rc_stop.replace('"result-check-allowance"','"work"'))
a("UNMAPPED_FAKE_CHECK","result","        if check is None:\n            return out","        if check is None:\n            self.record(\"result-check\",key=callkey,activation=uid,definition=target,map=None,obtained=out.obj(),disposition=\"accepted\",pair=self.balances())\n            return out","evidence")
a("RESULT_LOOKUP_ARGUMENT","call",call_rc,call_rc.replace('("written",d,s,v))','("written",d,s,v),args[0])'))
a("RESULT_LOOKUP_ARGUMENT","test",test_rc,test_rc.replace('("implicit",d,label,v))','("implicit",d,label,v),args[0])'))
a("RESULT_LOOKUP_ARGUMENT","result","def result(self,target,out,callkey,uid,site_role):","def result(self,target,out,callkey,uid,site_role,arg):")
a("RESULT_LOOKUP_ARGUMENT","result",rc_get,rc_get.replace("[out.ref]","[arg.ref]"))
insert("RESULT_USE_FIRST_MAP","result",rc_get,'check=next(iter(self.x["result_maps"]))')
a("MERGE_RESULT_KINDS","result",rc_failure,rc_failure.replace('"result",target','"unmatched",target'))
after("RESULT_READ_TWICE","result",rc_record,rc_record.strip(),"evidence")
a("RESULT_ON_BODY_CUT","call",call_entry,'''        try:
    '''+call_entry+'''
        except End as e:
            if e.role!="failure" and self.defs[target].get("result_check") is not None:
                self.record("illegal-cut-result-check",key=[d,s,v],map=self.defs[target]["result_check"])
            raise''',"evidence")
a("RESULT_ON_BODY_FAIL","call",call_entry,'''        try:
    '''+call_entry+'''
        except End as e:
            if e.role=="failure" and self.defs[target].get("result_check") is not None:
                self.record("illegal-failed-result-check",key=[d,s,v],map=self.defs[target]["result_check"])
            raise''',"evidence")
insert("RESULT_BEFORE_BODY","call",call_entry,'''if self.defs[target].get("result_check") is not None:
    self.record("illegal-early-result-check",key=[d,s,v],map=self.defs[target]["result_check"])''',"evidence")
for nm,w,c in (("RESULT_ONE_WORK",1,0),("RESULT_ONE_CELL",0,1)):
    insert(nm,"result",rc_record,f'self.event(callkey[0],callkey[1]+".result",callkey[2],uid,"bogus-result",{w},{c})')
after("RESULT_PHANTOM_EVENT","result",rc_record,'self.record("bogus-interval-event",key=callkey,request=[0,0])',"evidence")
guard_insert("RESULT_ON_GUARD_REJECT",'''if self.defs[target].get("result_check") is not None:
    self.record("illegal-unentered-result-check",key=[d,s,v],map=self.defs[target]["result_check"])''',channel="evidence")
accepted='        if disposition=="accepted":\n            return out'
a("ACCEPT_WRONG_REF","result",accepted,accepted.replace("return out",'return self.getpool(next((ref for ref in self.cat if ref!=out.ref),out.ref))'))
a("OMIT_ACCEPTED_RECORD","result",rc_record,'        if disposition!="accepted":\n    '+rc_record,"evidence")
for nm,old,new in (("RESULT_FAIL_WRONG_DEF",'target,[out]','callkey[0],[out]'),("RESULT_FAIL_WRONG_TAG",'},"result")','},"membership")'),("RESULT_FAIL_WRONG_VALUE","[out]","[self.getpool(next((ref for ref in self.cat if ref!=out.ref),out.ref))]")):
    a(nm,"result",rc_failure,rc_failure.replace(old,new))
a("RESULT_REJECT_FORWARDS","result",rc_failure,"            return out")
a("RESULT_EXHAUSTED_FORWARDS","result",rc_stop,"        return out")
insert("EXHAUST_DISCARDS_EXECUTION_DEBIT","result",rc_stop,'self.current=dict(self.grant)')
a("RESULT_REJECT_AS_STOP","result",rc_failure,"    "+rc_stop)
a("RESULT_EXHAUST_AS_FAILURE","result",rc_stop,rc_failure[4:])
after("SAMPLE_LOSE_ON_RESULT_CUT","run",run_stop,'if e.role=="result":\n    self.sample=None')
a("EXACT_SAMPLE_AT_FINISH","run",sample,sample+'\n        sample={**sample,"available":self.balances()}')
after("PROJECT_PRIVATE_RESULT","run",run_stop,'if e.role=="result":\n    public={**public,"privately-refused":loc}')
after("RESULT_LOSE_LAST_PAID_RECORD","run",run_stop,'''if (e.role=="result" or e.public.get("failure",{}).get("kind")=="result") and self.paid:
    self.paid.pop()''',"evidence")
for nm,old,new in (("OMIT_RESULT_REJECT_EFFECT",'"rejected","exhausted"','"exhausted"'),("OMIT_RESULT_STOP_EFFECT",'"rejected","exhausted"','"rejected"'),("RESULT_MANIFEST_WRONG_ROLE",'"role":"result"','"role":"condition"'),("RESULT_MANIFEST_WRONG_TIME",'"when":"after-body-before-use"','"when":"before-body"')):
    exact='        results=[{"def":d,"role":"result","when":"after-body-before-use","possible":["rejected","exhausted"]} for d,item in self.defs.items() if item.get("result_check") is not None]'
    a(nm,"grounds",exact,exact.replace(old,new),"manifest")
a("EXACT_IGNORE_IMPLICIT_TAG","sample_commit","        if (d,s,visit)==self.selected:",'        if (d,s.split(".")[0],visit)==(self.selected[0],self.selected[1].split(".")[0],self.selected[2]):')
a("ADMIT_IMPLICIT_CONDITIONS","grounds",'            if self.defs[t].get("conditions",[]):','            if False and self.defs[t].get("conditions",[]):')
a("ACCEPT_RESULT_SELECTION","grounds",roles,'            if self.selection_class(d,s)=="structural" and not s.endswith(".result"):')
a("Test_OWN_RESULT_AS_BODY_CUT","test",own_label,body_label)
a("CONTAINING_LABELS_OWN_RESULT","test",body_label,own_label)
a("EXACT_IGNORE_VISIT","sample_commit","        if (d,s,visit)==self.selected:","        if (d,s)==self.selected[:2]:")
a("EXACT_FALLBACK_LAST_PAID","run",sample,sample.replace('"debit":[0,0]','"debit":(self.paid[-1]["debit"] if self.paid else [0,0])'))
a("EXACT_FALLBACK_INITIAL_BALANCE","run",sample,sample.replace('"available":self.balances()','"available":[self.grant["W"],self.grant["C"]]'))
a("FALSE_HEAD_FALLTHROUGH","call",guardloop,guardloop.replace("            if not passed:",'            if not passed and typ=="condition" and "rules" in self.defs[target]:\n                self.skip_head=(target,[d,s,v])\n                continue\n            if not passed:'))
insert("FALSE_HEAD_FALLTHROUGH","dispatch","            trace=[]",'if i==0 and getattr(self,"skip_head",None)==(target,callkey):\n    continue')
a("IGNORE_NESTED_GUARD","call",guardloop,guardloop.replace("            passed=",'            if depth>1:\n                continue\n            passed='))
# Extra isolations requested by the card's negative controls.
after("DOUBLE_FIRST_TEST","call",guardloop.splitlines()[1],'''if passed and index==1:
    passed=self.test(d,s,v,a,depth,target,typ,index,definition,[args[i] for i in positions])''')
a("DOUBLE_WRITTEN_QUOTE","call",call_quote,call_quote+'\n            self.event(d,s+".extra",v,a,"bogus-call-double",1,0,None)')
a("WRITTEN_DISPATCH_IGNORES_FIRST_MATCH","dispatch","        for i,row in enumerate(node[\"rules\"]):",'''        for i,row in reversed(list(enumerate(node["rules"]))) if any(e["kind"]=="call" and e["key"]==callkey for e in self.events) else enumerate(node["rules"]):''')
