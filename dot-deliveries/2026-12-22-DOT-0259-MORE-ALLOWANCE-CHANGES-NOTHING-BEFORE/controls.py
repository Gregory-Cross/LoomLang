import json,hashlib
from pathlib import Path
from collections import Counter
from desk import B,Engine,transform,render,plus,population,EMPTY,c,t
P=Path(__file__).resolve().parent
def prg(label,b,root,offered=0,selection=None,sched=None):
    q=b.program(label,offered,root,selection,sched,profile='a3b-pair');q['id']=label;q['extra_catalogue']=[];return q
def endview(q,grant,observer):
    r=Engine(q,grant).run()
    return json.loads(render(r,observer)[-1])
def maximum(q):
    rr=Engine(q,[512,32]).run()
    last=next(x for x in reversed(rr) if x['kind']=='event')
    need=last['terminal'].get('stop',{}).get('outstanding_at_stop',[0,0])
    return Engine(q,plus(rr[-1]['committed'],need)).run()
controls=[]
b=B();p=prg('one-literal',b,b.lit(0));controls.append(p)
g=[1,0];H=[2,0]
short=Engine(p,g).run();long=Engine(p,H).run()
assert short[1]['terminal']==long[1]['terminal']=={'commit':1}
assert short[1]['pre']==g and long[1]['pre']==H
assert short[1]['remaining']==[0,0] and long[1]['remaining']==[1,0]
assert transform(long,g)==short
# The public result and the selected-entry sample of these distinct small starts coincide.
b=B();q=prg('extra-read',b,b.let('u',b.lit(1),b.lit(0)));controls.append(q)
obs={}
for observer in ['ordinary','linked-exact']:
    assert endview(p,[3,0],observer)==endview(q,[3,0],observer)
    assert endview(p,[2,0],observer)!=endview(q,[2,0],observer)
    obs[observer]={'large_public':endview(p,[3,0],observer),'short_p':endview(p,[2,0],observer),'short_q':endview(q,[2,0],observer)}
b=B();x=b.lit(2);rr=b.pr('add',x,x);controls.append(prg('repeated-written-prim-child',b,rr,selection=['main',x[0],2]))
b=B();loc=b.loc('u');b.define('f',['u'],loc);rr=b.tup(b.cal('f',b.lit(1)),b.cal('f',b.lit(1)));controls.append(prg('two-activations',b,rr,selection=['f',loc[0],2]))
b=B();r=b.ana(b.lit(0),'option',[[1,'x',b.loc('x')]],b.lit(2));none=prg('free-none-with-zero-W',b,r);controls.append(none)
tr=Engine(none,[2,0]).run();assert tr[-1]['result']=={'case':['option',0,{'tuple':[]}]} and tr[-1]['settled']==[0,0]
for k in ['first','fallback','unmatched-two']:
    b=B()
    if k=='first':
        b.rules('f',['u'],[[[['con','option',0,None]],b.lit(7)],[[['var','v']],b.loc('v')]])
        rr=b.cal('f',b.lit(c('option',0,EMPTY)))
    elif k=='fallback':
        b.rules('f',['u'],[[[['con','option',0,None]],b.lit(7)],[[['var','v']],b.loc('v')]])
        rr=b.cal('f',b.lit(4))
    else:
        b.rules('f',['u','v'],[[[['var','v1'],['con','option',1,None]],b.loc('v1')]])
        rr=b.cal('f',b.lit(2),b.lit(2))
    controls.append(prg(k,b,rr))
for phase in ['before-quote','hold','commit']:
    b=B();r=b.N('get',b.lit(t(1,2)),b.lit(0));rr=b.ana(r,'option',[[1,'x',b.loc('x')]],b.lit(3));controls.append(prg('get:'+phase,b,rr,sched={'selection':['main',r[0],1],'after':phase,'cause':'planned'}))
    b=B();b.rules('f',['u'],[[[['var','v']],b.loc('v')]]);rr=b.cal('f',b.lit(2));controls.append(prg('ruled:'+phase,b,rr,sched={'selection':['main',rr[0],1],'after':phase,'cause':'planned'}))
count=Counter(); outcomes=Counter()
for prog in controls:
    full=maximum(prog);W,C=full[0]['grant']
    for w in range(W+1):
        for cc in range(C+1):
            rr=Engine(prog,[w,cc]).run();ss=transform(full,[w,cc]);assert rr==ss
            count['grant_pairs']+=1
            for observer in ['ordinary','linked-exact']:
                a=render(rr,observer);z=render(ss,observer);assert a==z
                count['observer_comparisons']+=1;count['lines']+=len(a)
            end=rr[-1]
            outcomes[next(iter(k for k in ('result','failure','stop') if k in end))]+=1
# A shorter transcript may be derived from an already-cut longer transcript: compatible grants only.
partial_count=0
base=population()
chosen=[next(p for p in base if p['family']==n) for n in (2,3,14,20,23)]
for prog in chosen:
    full=maximum(prog);W,C=full[0]['grant']
    for larger in {(W,C),(max(0,W-1),C),(W,max(0,C-1)),(min(2,W),0)}:
        lt=Engine(prog,larger).run()
        for w in range(larger[0]+1):
            for cc in range(larger[1]+1):
                assert transform(lt,[w,cc])==Engine(prog,[w,cc]).run();partial_count+=1
# Explicit admission/presence controls based on E3-d; no attempt to infer full admission from syntax.
def admission(known_grounds,grant,screen=False,observer='linked-exact'):
    gs=[g for g in known_grounds if observer=='linked-exact' or g not in ('visit-zero','unknown-occurrence','structural-selection')]
    if 'W' not in grant or 'C' not in grant:gs.append('missing-required-grant')
    if len(gs)>1:return (2,[],len(gs))
    if gs:return (0,[{'kind':'pre-entry','phase':'pre-entry','cause':gs[0]}],1)
    if screen:return (2,[],0)
    return ('enter',[],0)
admit_count=0
for gs,screen in [(['missing-operation-row'],False),(['unadmitted-handle'],False),(['visit-zero'],False),(['unadmitted-handle','visit-zero'],False),([],True)]:
    q=admission(gs,{'W':3,'C':2},screen)
    for w in range(4):
        for cc in range(3):
            assert admission(gs,{'W':w,'C':cc},screen)==q;admit_count+=1
assert admission([],{'W':0})!=admission([],{'W':0,'C':0})
assert admission(['visit-zero'],{'W':0,'C':0},observer='ordinary')==('enter',[],0)
assert admission(['visit-zero'],{'W':0,'C':0},observer='linked-exact')[1][0]['cause']=='visit-zero'
report={'supplement_programs':len(controls),'comparisons':dict(count),'outcome_count':dict(outcomes),
        'already_cut_or_stopped_longer_transcripts':partial_count,'static_admission_comparisons':admit_count,'missing_axis_vs_zero':True,'ordinary_ignores_selection_fault_after_syntax':True,
        'smallest_raw_separator':{'small_grant':g,'large_grant':H,'small_entry':short[1],'large_entry':long[1]},
        'public_projection_insufficient':obs,
        'no_additional_payment_free_none':tr[-1]}
(P/'CONTROLS.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k not in ('smallest_raw_separator','public_projection_insufficient','no_additional_payment_free_none')},indent=2))
