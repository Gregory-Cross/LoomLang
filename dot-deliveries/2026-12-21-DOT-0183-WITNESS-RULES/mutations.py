"""Finite source-indexed one-change alternatives, authored in this delivery.

A named replacement changes one condition or transition and its mechanically
required plumbing. Validation is exact: an old anchor must occur only once.
No lowered compiler, repository code or capture is executed.
"""
from collections import namedtuple
from pathlib import Path
import json

Fault=namedtuple("Fault","key hook text rule before after")
M=[]
def add(key,hook,txt,rule,before,after):
    M.append(Fault(key,hook,txt,rule,before,after))
def put(key,hook,txt,rule,before,after):
    add(key,hook,txt,rule,before,after)

# M1: first whole match; not a priced event; never observe an untested field.
put("HEAD_LAST","select","try later heads first","MATCH:3,13,36",
    'for i,row in enumerate(self.ds[d]["rules"]):',
    'for i,row in reversed(list(enumerate(self.ds[d]["rules"]))):')
put("POSITION_REVERSED_INSPECTION","select","inspect positions in reverse but retain their numbers","MATCH:13,36",
    'for j,(p,a) in enumerate(zip(row["patterns"],positions),1):',
    'for j,(p,a) in reversed(list(enumerate(zip(row["patterns"],positions),1))):')
put("POSITION_SWAPPED_VALUES","select","associate each pattern with the reversed argument vector","MATCH:3,13",
    'zip(row["patterns"],positions)',
    'zip(row["patterns"],reversed(positions))')
put("ONLY_FIRST_POSITION","select","accept a successful first position despite later mismatch","MATCH:3,13",
    'if reason:\n                    rejected.append',
    'if reason and j==1:\n                    rejected.append')
put("FIRST_FAILED_HEAD_ENDS","select","end selection after the first rejected head","MATCH:13",
    '"discarded":{v:q[1] for v,q in trial.items()},"reads":reads})\n                    break',
    '"discarded":{v:q[1] for v,q in trial.items()},"reads":reads})\n                    return None,{},[],rejected')
put("INSPECT_LATER_HEAD_AFTER_MATCH","select","inspect next written head after committing to first complete match","MATCH:13,36",
    'return i,trial,reads,rejected',
    'if i+1<len(self.ds[d]["rules"]):\n                    later=self.ds[d]["rules"][i+1]["patterns"][0]\n                    self.match(later,positions[0][:2],{},reads,[1,"later-unreached-head"])\n                    reads.append({"operation":"later-head-tested","rule":i+1})\n                return i,trial,reads,rejected')
put("REJECT_POSITION_ZERO_BASED","select","record failing position starting at zero","MATCH:13,36",
    '"rule":i,"failing_position":j,"reason":reason',
    '"rule":i,"failing_position":j-1,"reason":reason')
put("LOSE_DISCARDED_SUBSTITUTION","select","erase rejected head's tentative bindings in the record","MATCH:36",
    '"discarded":{v:q[1] for v,q in trial.items()},"reads":reads',
    '"discarded":{},"reads":reads')
# One binder-policy replacement covers both storing and consulting stale names.
put("STALE_DISPLAY_NAME_BINDING","select","a stale name from a rejected head wins over its later binding","MATCH:13",
    '''        rejected=[]
        for i,row in enumerate(self.ds[d]["rules"]):
            trial={}
            reads=[]
            for j,(p,a) in enumerate(zip(row["patterns"],positions),1):
                reason=self.match(p,a[:2],trial,reads,[j])
                if reason:
                    rejected.append({"rule":i,"failing_position":j,"reason":reason,"discarded":{v:q[1] for v,q in trial.items()},"reads":reads})
                    break
            else:
                return i,trial,reads,rejected
        return None,{},[],rejected''',
    '''        rejected=[]
        stale={}
        for i,row in enumerate(self.ds[d]["rules"]):
            trial={}
            reads=[]
            for j,(p,a) in enumerate(zip(row["patterns"],positions),1):
                reason=self.match(p,a[:2],trial,reads,[j])
                if reason:
                    stale.update(trial)
                    rejected.append({"rule":i,"failing_position":j,"reason":reason,"discarded":{v:q[1] for v,q in trial.items()},"reads":reads})
                    break
            else:
                return i,{n:stale.get(n,r) for n,r in trial.items()},reads,rejected
        return None,{},[],rejected''')
put("LOG_WRONG_RULE_ID","select","retained rule index is offset; body selection unchanged","MATCH:13,36",
    'chosen=chosen,bindings=',
    'chosen=None if chosen is None else chosen+1,bindings=')
put("LOSE_REJECTED_ROWS","select","omit all rejected-head records, retaining chosen body","MATCH:36",
    'reads=reads,rejected=rejected)',
    'reads=reads,rejected=[])')
put("MATCH_WRONG_KIND_AS_MATCH","pattern","treat a noncase as the constructor (bind whole to a variable subpattern)","MATCH:11",
    '''        if natural(value) or value[0]!="case":
            return "non-case"''',
    '''        if natural(value) or value[0]!="case":
            return self.match(p[3][0],ref,trial,reads,address+[0]) if p[3] else None''')
put("MATCH_OMIT_NAME","pattern","use count and ordinal but not choice name","MATCH:9–11; CHOICE:12",
    'if value[1:3]!=expected[:2]:',
    'if value[2]!=expected[1]:')
put("MATCH_OMIT_COUNT","pattern","use same choice name and ordinal but not count at runtime only","MATCH:9–11; CHOICE:9–12,46",
    'if value[1:3]!=expected[:2]:',
    'if value[1]!=expected[0]:')
put("MATCH_OMIT_ORDINAL","pattern","use descriptor but not alternative ordinal","MATCH:11",
    'if value[3]!=expected[2]:',
    'if False:')
put("MATCH_NO_EMPTY_PAYLOAD_TEST","pattern","treat a constructor with no subpattern as ignoring its field","MATCH:11; PROGRAM-INPUT:46",
    'return None if inner==EMPTY else "non-empty-payload"',
    'return None')
put("MATCH_EMPTY_IMPOSSIBLE","pattern","always reject a no-subpattern constructor after matching its tag","MATCH:11",
    'return None if inner==EMPTY else "non-empty-payload"',
    'return "non-empty-payload"')
put("VARIABLE_READS_HEADER","pattern","inspect value header when a variable should only bind","PROGRAM-INPUT:135; MATCH:13",
    'trial[p[1]]=ref\n            return None',
    'reads.append({"operation":"header","address":address,"ref":r,"descriptor":desc(value)})\n            trial[p[1]]=ref\n            return None')
put("VARIABLE_BINDS_CASE_PAYLOAD","pattern","bind a variable to a case's payload instead of the whole obtained reference","MATCH:11,13",
    'trial[p[1]]=ref\n            return None',
    'trial[p[1]]=(value[4],self.hits[value[4]]) if not natural(value) and value[0]=="case" else ref\n            return None')
put("PAYLOAD_VARIABLE_BINDS_WHOLE_CASE","pattern","take admitted reference rather than held reference at the variable subpattern","MATCH:11,13; PROGRAM-INPUT:135",
    'return self.match(p[3][0],(inner,ir),trial,reads,deep)',
    'return self.match(p[3][0],ref if p[3][0][0]=="var" else (inner,ir),trial,reads,deep)')
put("NESTED_CONSTRUCTOR_NOT_TESTED","pattern","unwrap a nested case without its nested tag test","MATCH:11",
    'return self.match(p[3][0],(inner,ir),trial,reads,deep)',
    'sub=p[3][0]\n        if sub[0]=="con" and not natural(inner) and inner[0]=="case" and sub[3]:\n            held=inner[4]\n            return self.match(sub[3][0],(held,self.hits[held]),trial,reads,deep+[0])\n        return self.match(sub,(inner,ir),trial,reads,deep)')
put("SLOT_BEFORE_TAG","pattern","access the held slot before the tag has matched","PROGRAM-INPUT:135; MATCH:11,34",
    '''        if value[1:3]!=expected[:2]:
            return "choice"
        if value[3]!=expected[2]:
            return "ordinal"
        inner=value[4]
        ir=self.hits[inner]
        deep=address+[0]
        reads.append({"operation":"slot","address":deep,"ref":ir})''',
    '''        inner=value[4]
        ir=self.hits[inner]
        deep=address+[0]
        reads.append({"operation":"slot","address":deep,"ref":ir})
        if value[1:3]!=expected[:2]:
            return "choice"
        if value[3]!=expected[2]:
            return "ordinal"''')
put("MATCH_HEADER_OMITTED","pattern","matcher report drops required constructor header observation","MATCH:34; PROGRAM-INPUT:135",
    'reads.append({"operation":"header","address":address,"ref":r,"descriptor":desc(value)})',
    'pass # emitted matcher header evidence absent')
put("MATCH_CHARGES_EXTRA_UNIT","select","attach one separate paid selection event after call Commit","MATCH:19; PROGRAM-INPUT:129,135",
    'chosen,trial,reads,rejected=self.select(f,args)',
    'self.pay(d,n+"::select",act,"wrong-match-fee",(1,0),{"callee":f})\n                chosen,trial,reads,rejected=self.select(f,args)')

# M2: price and phase of calls, ordered operands, returned witnesses, visits.
put("ARGS_REVERSE_EVALUATION","eval","evaluate named argument sites backwards but assign results to their original positions","CALL:9,11; MATCH:3,17",
    '''        for j,child in enumerate(kids):
            try:
                args.append(self.eval(d,child,env,act,depth))''',
    '''        for j,child in (reversed(list(enumerate(kids))) if k=="call" else enumerate(kids)):
            try:
                item=self.eval(d,child,env,act,depth)
                if k=="call":
                    args.insert(0,item)
                else:
                    args.append(item)''')
put("CALL_EARLY_AFFORDABILITY","eval","refuse at the call before evaluating its first argument when W=0","MATCH:17; CALL:9–11",
    "        args=[]\n        for j,child",
    '        if k=="call" and self.W==0:\n            self.pay(d,n,act,k,(1,0),{"callee":x[1]})\n        args=[]\n        for j,child')
put("CALL_ARITY_RATE","pay","charge arity units of W in place of one","CALL:17; CASES-MATCH:245",
    'i=self.pay(d,n,act,k,(1,0),{"callee":f,"parameters":binds},args)',
    'i=self.pay(d,n,act,k,(len(args),0),{"callee":f,"parameters":binds},args)')
put("CALL_CONSTRUCTION_ONE","pay","charge one cell for binding references","CALL:17; CASES-MATCH:245",
    'i=self.pay(d,n,act,k,(1,0),{"callee":f,"parameters":binds},args)',
    'i=self.pay(d,n,act,k,(1,1),{"callee":f,"parameters":binds},args)')
put("CALL_FREE","pay","do not charge the reference-binding unit","CALL:17; MATCH:17",
    'i=self.pay(d,n,act,k,(1,0),{"callee":f,"parameters":binds},args)',
    'i=self.pay(d,n,act,k,(0,0),{"callee":f,"parameters":binds},args)')
put("CALL_DOUBLE_ENTRY","pay","charge an additional Top in the callee","CALL:13; CASES-MATCH:247",
    '            y,r,body_origin=self.eval(f,body,callee,a,depth+1)',
    '            self.pay(f,"entry",a,"entry",(1,0),{"callee":f})\n            y,r,body_origin=self.eval(f,body,callee,a,depth+1)')
put("CALL_STAGE_REVERSED_SLOTS","pay","reverse the staged parameter evidence without changing argument evaluation","CALL:11,33; CASES-MATCH:247",
    '{"callee":f,"parameters":binds},args)',
    '{"callee":f,"parameters":list(reversed(binds))},args)')
put("CALL_REFUSED_SELECTS","select","try heads even when the call WorkCheck refused; no body is entered","MATCH:17,32,36",
    'self.record("rule-selection",site=[d,n],visit=self.visit[d,n],caller_activation=act,callee=f,status="unreached")',
    'chosen,trial,reads,rejected=self.select(f,args)\n                    self.record("rule-selection",site=[d,n],visit=self.visit[d,n],caller_activation=act,callee=f,status="matched" if chosen is not None else "unmatched",chosen=chosen,reads=reads,rejected=rejected)')
put("CALL_REFUSED_STAGES","pay","record staged bindings on refusing quote, with unchanged payment","CALL:11; MATCH:32",
    '"stage":None if axis else stage,',
    '"stage":None if axis and k!="call" else stage,')
put("CALL_REFUSED_DROPS_WITNESSES","pay","drop ordered supplying Commit witnesses only in refused call evidence","CALL:25,31; MATCH:36",
    '"positions":[{"ref":r,"commit":i} for _,r,i in positions],',
    '"positions":[] if axis and k=="call" else [{"ref":r,"commit":i} for _,r,i in positions],')
put("ALIASED_ARGUMENTS_COLLAPSE","pay","collapse two independent argument-evaluation witnesses with equal reference","CALL:11,25–31; CASES-MATCH:247",
    '"positions":[{"ref":r,"commit":i} for _,r,i in positions],',
    '"positions":[{"ref":r,"commit":i} for r,i in (dict((r,i) for _,r,i in positions).items() if k=="call" else [(r,i) for _,r,i in positions])],')
put("NESTED_CALL_WRONG_WITNESS","eval","use the returned body's Commit as enclosing argument's witness","CALL:27",
    'i=self.pay(d,n,act,k,(1,0),{"callee":f,"parameters":binds},args)',
    'wrong=[(value,ref,self.body_origins.get(i,i)) for value,ref,i in args]\n                i=self.pay(d,n,act,k,(1,0),{"callee":f,"parameters":binds},wrong)')
put("LET_WRONG_WITNESS","eval","a returned let names initializer's witness rather than body's witness","CALL:27; LET:9–15",
    'return self.eval(d,x[2],env|{binder:((y,r),self.commits)},act,depth)',
    'v,rr,_=self.eval(d,x[2],env|{binder:((y,r),self.commits)},act,depth)\n            return v,rr,i')
put("RETURN_ARGUMENT_INSTEAD_OF_BODY","eval","return first argument, not the selected rule body result","CALL:11; MATCH:19",
    'y,r,body_origin=self.eval(f,body,callee,a,depth+1)\n            self.body_origins[i]=body_origin\n            return y,r,i',
    'y,r,body_origin=self.eval(f,body,callee,a,depth+1)\n            self.body_origins[i]=body_origin\n            return args[0][0],args[0][1],i')
put("LOGICAL_ACTIVATION_REUSED","eval","reuse a logical activation identity on self-call","MATCH:19,34; CALL:13",
    'a=self.activations\n            self.max_depth=',
    'a=act if f==d else self.activations\n            self.max_depth=')
put("SITE_VISIT_RESET_PER_ACTIVATION","pay","number visits per activation rather than per site within the run","MATCH:19,34; CASES-MATCH:13",
    'key=d,n\n        self.visit[key]+=1\n        v=self.visit[key]',
    'key=d,n\n        self.visit[key]+=1\n        self.visit[d,n,act]+=1\n        v=self.visit[d,n,act]')
put("SECOND_RULE_TAIL_WRONG_FRAME","eval","mistakenly reuse the logical caller identity only at a self-call written in the second rule","MATCH:19; CALL:13",
    'a=self.activations\n            self.max_depth=',
    'is_rule_two=(f==d and len(target.get("rules",[]))>1 and n==target["rules"][1]["body"])\n            a=act if is_rule_two else self.activations\n            self.max_depth=')
put("ENTRY_FREE","pay","omit the top entry work unit","MATCH:27,32; CASES-MATCH:217–219",
    'i=self.pay(d,"entry",1,"entry",(1,0),{"binder":alias,"ref":r})',
    'i=self.pay(d,"entry",1,"entry",(0,0),{"binder":alias,"ref":r})')
put("LOCAL_FREE","pay","lose the separate work unit for a reached local read","MATCH:29,32; CASES-MATCH:231–235",
    'i=self.pay(d,n,act,k,(1,0),{"binder":x[1],"ref":r,"binding_origin":bound})',
    'i=self.pay(d,n,act,k,(0,0),{"binder":x[1],"ref":r,"binding_origin":bound})')
put("LITERAL_DOUBLE","pay","charge two rather than one for a literal read","MATCH:28,32; CASES-MATCH:225–227",
    'i=self.pay(d,n,act,k,(1,0),{"literal":x[1],"ref":r})',
    'i=self.pay(d,n,act,k,(2,0),{"literal":x[1],"ref":r})')
put("LET_EXTRA_DEBIT","pay","make let extension a priced event","CASES-MATCH:255–263; PROGRAM-INPUT:82,133",
    'binder=d+"."+n\n            self.record("let-extension"',
    'binder=d+"."+n\n            self.pay(d,n,act,"wrong-let",(1,0),{"binder":binder,"ref":r})\n            self.record("let-extension"')

# M3: commits/failure propagation, local evidence and linked sample.
put("UNMATCHED_REFUND_CALL","failure","refund the committed ready call after a rejected whole vector","UNMATCHED:5,7,9",
    'if chosen is None:\n                    raise Failed(f,args)',
    'if chosen is None:\n                    self.W+=1\n                    raise Failed(f,args)')
put("UNMATCHED_BEFORE_AFFORDABILITY","failure","report inspected failure instead of WorkCheck stop when both are possible","MATCH:17,36; UNMATCHED:5,9",
    '            try:\n                i=self.pay(d,n,act,k,(1,0),{"callee":f,"parameters":binds},args)',
    '            if self.W==0 and "rules" in target and self.select(f,args)[0] is None:\n                raise Failed(f,args)\n            try:\n                i=self.pay(d,n,act,k,(1,0),{"callee":f,"parameters":binds},args)')
put("UNMATCHED_PAYLOAD_REVERSED","failure","return the failing references in reverse parameter order","UNMATCHED:3,7,13",
    '"arguments":[show(a[0]) for a in f.positions]',
    '"arguments":[show(a[0]) for a in reversed(f.positions)]')
put("UNMATCHED_PAYLOAD_DROP_LAST","failure","drop one retained argument although no use-once sort applies","UNMATCHED:3,7",
    '"arguments":[show(a[0]) for a in f.positions]',
    '"arguments":[show(a[0]) for a in f.positions[:-1]]')
put("UNMATCHED_INVENT_HELD","failure","record a held argument in ordinary B14 failure","UNMATCHED:3,7,13",
    '"held":[]}}',
    '"held":[show(f.positions[0][0])]}}')
put("UNMATCHED_FAILING_WRAPPER_ID","failure","name the enclosing callee instead of the nearest unmatched one","UNMATCHED:7,11",
    '            y,r,body_origin=self.eval(f,body,callee,a,depth+1)\n            self.body_origins[i]=body_origin\n            return y,r,i',
    '            try:\n                y,r,body_origin=self.eval(f,body,callee,a,depth+1)\n            except Failed as failed:\n                raise Failed(f,failed.positions)\n            self.body_origins[i]=body_origin\n            return y,r,i')
put("UNMATCHED_RETURNS_NONE","failure","project a returned option-none in place of public failure","UNMATCHED:13",
    'ordinary={"failure":{"definition":f.definition,"arguments":[show(a[0]) for a in f.positions],"held":[]}}',
    'ordinary={"result":show(NONE)}')
put("FAILED_ARG_RUNS_LATER","failure","execute later arguments after a committed failure in one argument","CALL:9; UNMATCHED:11",
    'except Failed as failure:\n                self.pending.append',
    'except Failed as failure:\n                if k=="call":\n                    for later in kids[j+1:]:\n                        self.eval(d,later,env,act,depth)\n                self.pending.append')
put("FAILED_ARG_MAKES_OUTER_QUOTE","failure","synthesize a non-paid enclosing call quote after failing argument","MATCH:17; UNMATCHED:11",
    'except Failed as failure:\n                self.pending.append',
    'except Failed as failure:\n                if k=="call":\n                    self.record("wrong-enclosing-call-quote",site=[d,n],activation=act,prefix=self.commits)\n                self.pending.append')
put("FAILED_ARG_LOSES_OBTAINED_PREFIX","failure","recover pending position but lose earlier obtained operands","UNMATCHED:11,17",
    '"obtained":[{"ref":r,"commit":i} for _,r,i in args]})',
    '"obtained":[]})')
put("UNWIND_ADDS_RECORD","failure","append a fabricated unwind event on caught failure","UNMATCHED:11,19",
    'except Failed as failure:\n                self.pending.append',
    'except Failed as failure:\n                self.record("wrong-unwind",site=[d,n],activation=act)\n                self.pending.append')
put("LET_BINDS_AFTER_FAIL","failure","fabricate a let binding after initializer fails","UNMATCHED:11; CASES-MATCH:255–263",
    '            y,r,i=self.eval(d,x[1],env,act,depth)\n            binder=d+"."+n',
    '            try:\n                y,r,i=self.eval(d,x[1],env,act,depth)\n            except Failed:\n                self.record("wrong-let-extension",site=[d,n],activation=act)\n                raise\n            binder=d+"."+n')
put("STOP_REATTRIBUTION","failure","overwrite a propagated child stop's source with the enclosing operand-consuming site","CALL:9,11; MATCH:17",
    '                args.append(self.eval(d,child,env,act,depth))\n            except Failed',
    '                args.append(self.eval(d,child,env,act,depth))\n            except Stop as cut:\n                cut.event["site"]=[d,n]\n                if self.evidence[-1]["kind"]=="event":\n                    self.evidence[-1]["site"]=[d,n]\n                raise\n            except Failed')
put("STOP_DISCARDS_PREFIX","failure","zero the retained private paid prefix on a work check refusal","MATCH:32,34; UNMATCHED:9",
    'self.record("event",**e)\n            raise Stop(e)',
    'e["prefix"]=0\n            self.record("event",**e)\n            raise Stop(e)')
put("SAMPLE_TIME_FINAL","observer","use end balance instead of immediately after selected Commit","LINKED-EXACT:5",
    'sample=self.sample if self.sample is not None else ([0,0],[self.W,self.C])',
    'sample=(self.sample[0],[self.W,self.C]) if self.sample is not None else ([0,0],[self.W,self.C])')
put("SAMPLE_DEBIT_ZERO_WHEN_PAID","observer","keep sample time but erase actual selected committed debit","LINKED-EXACT:5",
    'self.sample=(e["debit"],e["after"])',
    'self.sample=([0,0],e["after"])')
put("SAMPLE_CANCEL_ON_LATER_FAIL","observer","discard already purchased sample when run later fails","LINKED-EXACT:5; UNMATCHED:13",
    'sample=self.sample if self.sample is not None else ([0,0],[self.W,self.C])',
    'sample=self.sample if self.sample is not None and "failure" not in ordinary else ([0,0],[self.W,self.C])')
put("SAMPLE_IGNORE_VISIT","observer","buy the last Commit at the named site regardless of visit","LINKED-EXACT:3–6",
    'if self.selection==(d,n,v):',
    'if self.selection[:2]==(d,n):')
put("SAMPLE_LATEST_PAID_WHEN_UNREACHED","observer","invent last committed unit for an uncommitted selection","LINKED-EXACT:6",
    'sample=self.sample if self.sample is not None else ([0,0],[self.W,self.C])',
    'sample=self.sample if self.sample is not None else ([1,0] if self.commits else [0,0],[self.W,self.C])')
put("SAMPLE_REFUSED_QUOTE_AS_DEBIT","observer","sample the unpaid selected Quote as a debit","LINKED-EXACT:6",
    'self.record("event",**e)\n            raise Stop(e)',
    'self.record("event",**e)\n            if self.selection==(d,n,v):\n                self.sample=(list(q),[self.W,self.C])\n            raise Stop(e)')
put("UNCONDITIONAL_ANY_VARIABLE","manifest","call a mixed head unconditional because it has one variable","MATCH:42; PROGRAM-INPUT:67,135",
    'all(p[0]=="var" for p in r["patterns"])',
    'any(p[0]=="var" for p in r["patterns"])')
put("MANIFEST_OMITS_POSSIBLE_UNMATCHED","manifest","lose possible unmatched-call effect when coverage unproved","MATCH:42,56; PROGRAM-INPUT:135",
    '(["unmatched-call"] if "coverage-unestablished" in self.manifest.values() else [])',
    '[]')

# M4: exact source-level admission boundaries. A changed resolver returns
# a competing refusal projection where documented; no host diagnostic bytes.
def omit_fault(key,cause,txt,rule):
    put(key,"admission",txt,rule,
        '        grounds.append({"kind":kind,"cause":cause,"locus":locus})',
        '        if cause!='+repr(cause)+':\n            grounds.append({"kind":kind,"cause":cause,"locus":locus})')
omit_fault("ADMIT_EMPTY_RULES","empty-rule-list","let a definition with no rule enter","MATCH:42; PROGRAM-INPUT:60")
omit_fault("ADMIT_DUPLICATE_HEAD_NAMES","duplicate-head-variable","admit repeated head variable across the vector","MATCH:44; PROGRAM-INPUT:60")
omit_fault("ADMIT_PATTERN_ORDINAL","pattern-ordinal-out-of-range","ignore pattern ordinal's admitted count","MATCH:44; PROGRAM-INPUT:60")
omit_fault("ADMIT_HEAD_ARITY","head-arity","allow a head of wrong length and match its available prefix","MATCH:44; PROGRAM-INPUT:60")
omit_fault("ADMIT_UNKNOWN_PROFILE","unknown-profile","treat unknown profile as the same priced trial","PROGRAM-INPUT:57")
omit_fault("ADMIT_UNKNOWN_SELECTION","unknown-selection","keep nonexistent selected event in linked execution","PROGRAM-INPUT:57")
omit_fault("ADMIT_ZERO_SELECTION_VISIT","zero-selection-visit","accept selected visit zero","PROGRAM-INPUT:57; LINKED-EXACT:3")
omit_fault("ADMIT_STRUCTURAL_SELECTION","structural-selection","buy a structural let as though it were an event","PROGRAM-INPUT:58; LINKED-EXACT:3")
put("ADMIT_REPEATED_DECLARATION","admission","permit a repeated program declaration, but still reject a built-in name","CHOICE:9–11,25; PROGRAM-INPUT:59",
    '        grounds.append({"kind":kind,"cause":cause,"locus":locus})',
    '        if cause!="duplicate-declaration" or locus[-1] in BUILTINS:\n            grounds.append({"kind":kind,"cause":cause,"locus":locus})')
put("ADMIT_BUILTIN_REDECLARATION","admission","permit a declaration of a built-in name, but still reject repeated user declarations","CHOICE:9–11,26; PROGRAM-INPUT:59",
    '        grounds.append({"kind":kind,"cause":cause,"locus":locus})',
    '        if cause!="duplicate-declaration" or locus[-1] not in BUILTINS:\n            grounds.append({"kind":kind,"cause":cause,"locus":locus})')
omit_fault("ADMIT_ROOT_WRONG_DESCRIPTOR","rooted-choice-descriptor","admit case whose rooted name/count does not match declarations","CHOICE:19,44–46; PROGRAM-INPUT:59")
omit_fault("ADMIT_ROOT_WRONG_ORDINAL","rooted-case-ordinal","admit case whose tag exceeds its own count","CHOICE:12,19; PROGRAM-INPUT:59")
omit_fault("ADMIT_CONSTRUCTOR_UNKNOWN","undeclared-constructor-choice","ignore a written constructor's unknown choice","MATCH:50; CASE:11")
omit_fault("ADMIT_CONSTRUCTOR_ORDINAL","constructor-ordinal-out-of-range","ignore a written constructor with out-of-range ordinal","MATCH:50; CASE:11")
put("ADMIT_PHANTOM_PATTERN_CHOICE","admission","give an undeclared pattern a phantom locally resolved choice","MATCH:44; PROGRAM-INPUT:60",
    'fault("admission","undeclared-pattern-choice",loc)',
    'choices[q]=n+1')
put("ADMIT_DEFAULT_OFFER","admission","replace a missing handle by the first pool reference","CHOICE:38; PROGRAM-INPUT:58",
    'fault("admission","unadmitted-handle",["handle",ctx["admission_map"],offered[0]])',
    'adm={**adm,offered[0]:next(iter(pool))}')
put("ADMIT_MISSING_W_AS_ZERO","admission","replace missing W by present zero","CHOICE:38; PROGRAM-INPUT:57",
    'if k not in grant:\n            fault("configuration","missing-grant",["export",ctx["export"],k])',
    'if k not in grant:\n            if k=="W":\n                grant[k]=0\n            else:\n                fault("configuration","missing-grant",["export",ctx["export"],k])')
put("ADMIT_MISSING_C_AS_ZERO","admission","replace missing C by present zero","CHOICE:38; PROGRAM-INPUT:57",
    'if k not in grant:\n            fault("configuration","missing-grant",["export",ctx["export"],k])',
    'if k not in grant:\n            if k=="C":\n                grant[k]=0\n            else:\n                fault("configuration","missing-grant",["export",ctx["export"],k])')
put("ADMIT_VALIDATE_ONLY_TOP_CASE","admission","skip descriptor and ordinal checks below each catalogue root","CHOICE:19,34; PROGRAM-INPUT:59",
    '''    def admit(lab,origin):
        nonlocal visits
        visits+=1
        if visits>MAX_ROOT:
            raise Capped("catalogue visits")
        rooted.add(lab)
        raw=pool[lab]; v=val(lab)
        if not natural(v) and v[0]=="case":
            n,count,j=v[1:4]
            if n not in dubious and choices.get(n)!=count:
                fault("admission","rooted-choice-descriptor",["root",origin,lab])
            if j>=count:
                fault("admission","rooted-case-ordinal",["root",origin,lab])
            admit(raw[4],origin)
        elif not natural(v):
            for x in raw[1]:
                admit(x,origin)''',
    '''    def admit(lab,origin,depth=0):
        nonlocal visits
        visits+=1
        if visits>MAX_ROOT:
            raise Capped("catalogue visits")
        rooted.add(lab)
        raw=pool[lab]; v=val(lab)
        if not natural(v) and v[0]=="case":
            n,count,j=v[1:4]
            if depth==0 and n not in dubious and choices.get(n)!=count:
                fault("admission","rooted-choice-descriptor",["root",origin,lab])
            if depth==0 and j>=count:
                fault("admission","rooted-case-ordinal",["root",origin,lab])
            admit(raw[4],origin,depth+1)
        elif not natural(v):
            for x in raw[1]:
                admit(x,origin,depth+1)''')
put("ADMIT_ALL_CATALOGUE_AS_ROOTED","admission","erroneously check every unrooted entry as well","CHOICE:34; PROGRAM-INPUT:59",
    'for origin,lab in enumerate(roots):\n        admit(lab,origin)',
    'for origin,lab in enumerate(dict.fromkeys([*roots,*pool])):\n        admit(lab,origin)')
put("ADMIT_SKIP_LATE_HEAD_GROUNDS","admission","discard faults after the earliest unconditional head","MATCH:44; PROGRAM-INPUT:60,65,67",
    'return grounds,ds,top,choices,resolved,rooted,adm.get(offered[0])',
    '''def live_ground(g):
        locus=g["locus"]
        if locus[0]!="rule-head":
            return True
        _,d,i=locus
        return not any(len(row["patterns"])==len(ds[d]["parameters"]) and all(p[0]=="var" for p in row["patterns"]) and len({p[1] for p in row["patterns"]})==len(row["patterns"]) for row in ds[d]["rules"][:i])
    return [g for g in grounds if live_ground(g)],ds,top,choices,resolved,rooted,adm.get(offered[0])''')
put("ADMIT_ONLY_ONE_INDEPENDENT_GROUND","admission","report one ground where multiple were established","PROGRAM-INPUT:55,65",
    'return {"disposition":"multiple-grounds","count":len(grounds),"grounds":grounds}',
    'return {"disposition":"pre-entry","subject":s["context"]["program"],"ground":grounds[0]}')
put("ADMIT_ORPHAN_OCCURRENCE","admission","allow a written site with no rooted path","PROGRAM-INPUT:53",
    'require(visited==set(sites),"orphan occurrence")',
    'pass # skips exact rooted-path coverage')
put("ADMIT_MULTIPLE_SUBPATTERNS","admission","accept a written constructor with more than one child","PROGRAM-INPUT:46–47,65",
    ' and len(p[3])<=1,"constructor-pattern syntax")',
    ',"constructor-pattern syntax")')
put("ADMIT_NULLARY_CALL","admission","silently extend the priced call rule to zero args","PROGRAM-INPUT:65,135; CALL:17",
    ' and bool(x[2]),"call target or arity")',
    ',"call target or arity")')

# M5: composed B4 formed records, carefully not credited to fixed B14 if unreached.
put("TUPLE_LOSE_POSITION_UNIT","formation","drop j position units from tuple work","TUPLE:11; PROGRAM-INPUT:79",
    'q=(sum(width(a[0]) for a in args)+c,c)',
    'q=(sum(width(a[0]) for a in args)+1,c)')
put("TUPLE_NO_HEADER_CELL","formation","drop tuple's header construction cell only","TUPLE:11; PROGRAM-INPUT:79",
    'q=(sum(width(a[0]) for a in args)+c,c)',
    'q=(sum(width(a[0]) for a in args)+c,c-1)')
put("TUPLE_STAGE_REVERSE","formation","keep field evaluations in order but stage and publish reverse slot order","TUPLE:11,51",
    'stage_slots=[a[1] for a in args]\n        i=self.pay(d,n,act,k,q,{"content":y,"slots":stage_slots},args)',
    'stage_slots=[a[1] for a in args]\n        if k=="tuple":\n            y=("tuple",tuple(a[0] for a in reversed(args)))\n            stage_slots.reverse()\n        i=self.pay(d,n,act,k,q,{"content":y,"slots":stage_slots},args)')
put("CASE_LOSE_SELECTION_UNIT","formation","wrong case work constant 1 rather than 2","CASE:25; PROGRAM-INPUT:80",
    'q=(width(args[0][0])+2,2)',
    'q=(width(args[0][0])+1,2)')
put("CASE_NO_HELD_SLOT_CELL","formation","case pays header but not payload reference slot","CASE:25; PROGRAM-INPUT:80",
    'q=(width(args[0][0])+2,2)',
    'q=(width(args[0][0])+2,1)')
put("INTERN_HIT_FREE_CONSTRUCTION","formation","zero construction when the formed value already has a reference","TUPLE:21; CASE:27",
    'i=self.pay(d,n,act,k,q,{"content":y,"slots":stage_slots},args)',
    'i=self.pay(d,n,act,k,(q[0],0) if y in self.hits else q,{"content":y,"slots":[a[1] for a in args]},args)')
put("PAIRCHECK_CONSTRUCTION_PRIMARY","formation","prefer construction when both dimensions refuse","TUPLE:11,47; PROGRAM-INPUT:82",
    'axis="work" if w>self.W else "construction" if c>self.C else None',
    'axis="construction" if c>self.C else "work" if w>self.W else None')
put("PAIRCHECK_REFUSED_HOLDS","formation","claim a hold at refusing pair before either debit","TUPLE:11,47; CASE:25",
    '"hold":None if axis else list(q)',
    '"hold":None if axis and k not in ("case","tuple") else list(q)')
put("PAIRCHECK_TEST_ORDER_SAME_FIELDS","formation","swap independent tests but retain the same priority, both deficits and single PairCheck fragment","TUPLE:11,47; PROGRAM-INPUT:82",
    'axis="work" if w>self.W else "construction" if c>self.C else None',
    'bad_c=(c>self.C);bad_w=(w>self.W)\n        axis="work" if bad_w else "construction" if bad_c else None')

def emit(src=Path("model.py")):
    base=src.read_text()
    if len({m.key for m in M})!=len(M):
        raise AssertionError("duplicate mutation id")
    for m in M:
        if base.count(m.before)!=1:
            raise AssertionError((m.key,base.count(m.before)))
        trial=base.replace(m.before,m.after,1)
        if trial==base:
            raise AssertionError(m.key)
        # Syntax-check authored bounded mutants; no execution at freeze.
        compile(trial,"<"+m.key+">","exec")
    return [{"id":m.key,"group":m.hook,"fault":m.text,"source":m.rule} for m in M]
if __name__=="__main__":
    print(json.dumps(emit(),indent=2,ensure_ascii=False))
