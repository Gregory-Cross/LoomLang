"""Finite separating-start grammar for survivors of the frozen panel.

No search for vulnerabilities: these are tiny authored functional starts.
Order: written site count, pool entries, shape key, W, C, observer. A
minimum in this grammar is not an all-program minimum. Paired observations
and private trace checks remain distinct outputs.
"""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import json
from blind_cases import start
from score import m_frozen_slice,different_public,public_delta,desk_private
import evaluator_v1
from mutants import spec,module,PAIRS

MAX_W=46
MAX_C=7

def templates():
    t=[]
    def push(k,ast,p=0,pool=None,*,profile='a2-pair',sel='n0',visit=1,defs=None,change=None):
        d=start(ast,0,0,p=p,pool=pool,label=k,profile=profile,sel=sel,visit=visit,
                extra_defs=defs)
        d['batch']='E2-AUTHORED'
        d['context'].update(build='B0',admission='A0',admission_map='Map01')
        d['context']['descriptors'].update(canonical='K0',hash='H0')
        if change:
            change(d)
        q=sum(len(f['sites']) for f in d['program']['definitions'].values())
        t.append(((q,len(d['pool']),k),d))
    leaf={'n0':['local','d0.x']}
    unit={'n0':['tuple',[]]}
    for a in (0,1,2,3,4,7,8,15,16):
        push('local-'+str(a),leaf,p=a)
        push('empty-form-'+str(a),unit,p=a,profile='a2-tuple-pair')
    for i in (-1,0,1,2):
        push('local-numbered-selection-'+str(i),leaf,sel='entry',visit=i+1)
    push('local-unknown-selection',leaf,sel='absent')
    push('local-zero-and-unknown',leaf,sel='absent',visit=0)
    push('catalogue-dangling-dead',leaf,pool={'bad':['tuple',['absent']]})
    push('catalogue-cycle-dead',leaf,pool={'bad':['tuple',['bad']]})
    push('catalogue-equal-dead',leaf,pool={'bad':0})
    push('catalogue-empty-unrooted-A2a',unit,pool={'u':['tuple',[]]},profile='a2-tuple-pair')
    push('catalogue-empty-rooted-A2b',unit,p=['tuple',[]])
    push('catalogue-empty-rooted-A2a',unit,p=['tuple',[]],profile='a2-tuple-pair')
    for kind in ('get','length'):
        for j in range(5):
            val=(['tuple',['one','alternate'][:j%2]+['one']*(j-j%2)]
                 if j>0 else ['tuple',[]])
            for ix in ((0,1,2,3,4,7,8) if kind=='get' else (0,)):
                p={'one':1,'alternate':2}
                index=next((z for z in p if p[z]==ix),'idx')
                if index=='idx':p['idx']=ix
                g={'n0':[kind,'n1','n2'] if kind=='get' else [kind,'n1'],
                   'n1':['local','d0.x']}
                if kind=='get': g['n2']=['literal',index]
                else: p.pop('idx',None)
                push(kind+'-tuple-'+str(j)+'-'+str(ix),g,p=val,pool=p)
        wp={'n0':[kind,'n1','n2'] if kind=='get' else [kind,'n1'],'n1':['local','d0.x']}
        if kind=='get':
            wp['n2']=['literal','z']
            push(kind+'-wrong-natural',wp,p=3,pool={'z':0})
            push(kind+'-wrong-index-tuple',wp,p=['tuple',['a']],
                 pool={'z':['tuple',[]],'a':0})
            push(kind+'-wrong-index-none',{**wp,'n2':['length','n3'],'n3':['literal','z']},
                 p=['tuple',['a']],pool={'z':1,'a':0})
        else:
            push(kind+'-wrong-natural',wp,p=3)
            push(kind+'-wrong-none',
                 {**wp,'n1':['length','n2'],'n2':['local','d0.x']},p=2)
    for size in (1,2,3):
        for a,b in ((0,0),(0,1),(1,0),(1,1),(1,2),(2,1),(2,3),(3,2),(3,8)):
            use=['n'+str(j) for j in range(1,size+1)]
            pool={'b':b} if a!=b else {}
            s={'n0':['tuple',use],**{k:['local','d0.x'] if ix%2==0 or a==b else
                                     ['literal','b'] for ix,k in enumerate(use)}}
            push('formed-'+str(size)+f'-{a}-{b}',s,p=a,pool=pool)
    braid={'n0':['let','n1','n4'],'n1':['tuple',['n2','n3']],
           'n2':['local','d0.x'],'n3':['literal','b'],'n4':['tuple',['n5','n6']],
           'n5':['literal','b'],'n6':['local','d0.x']}
    push('two-pairs-twisted',braid,pool={'b':1})
    push('two-pairs-equal',{**braid,'n5':['local','d0.x'],'n6':['literal','b']},pool={'b':1})
    push('alleged-extra-site',{'n0':['local','d0.x'],'n1':['local','d0.x']})
    push('same-written-site',{'n0':['tuple',['n1','n1']],'n1':['local','d0.x']})
    push('nested-tuple-two-cells',{'n0':['tuple',['n1']],'n1':['tuple',['n2']],'n2':['local','d0.x']},p=2)
    push('nested-repeat-slots',{'n0':['tuple',['n1','n2']],'n1':['tuple',['n3']],
         'n2':['tuple',['n4']],'n3':['local','d0.x'],'n4':['local','d0.x']},p=0)
    push('let-unused',{'n0':['let','n1','n2'],'n1':['literal','b'],'n2':['local','d0.x']},pool={'b':1})
    push('let-obtained',{'n0':['let','n1','n2'],'n1':['literal','b'],'n2':['local','d0.n0']},pool={'b':1})
    f0={'parameters':['a'],'root':'n0','sites':{'n0':['local','f.a']}}
    f2={'parameters':['a','b'],'root':'n0','sites':{'n0':['local','f.b']}}
    fempty={'parameters':[],'root':'n0','sites':{'n0':['literal','b']}}
    push('call-zero',{'n0':['call','f',[]]},pool={'b':1},defs={'f':fempty})
    push('call-two',{'n0':['call','f',['n1','n2']],'n1':['local','d0.x'],'n2':['literal','b']},
         pool={'b':1},defs={'f':f2})
    for subject in ('d0.x','d0.n1'):
        push('call-let-'+subject,{'n0':['call','f',['n1']],
                'n1':['let','n2','n3'],'n2':['literal','b'],'n3':['local',subject]},pool={'b':1},
             defs={'f':f0})
    push('call-as-argument',{'n0':['call','f',['n1']],'n1':['call','f',['n2']],'n2':['local','d0.x']},
         defs={'f':f0})
    push('call-sites-repeat',{'n0':['call','d0',['n1']],'n1':['local','d0.x']},sel='n0',visit=2)
    push('dead-unsupported',leaf,pool={'b':1},profile='a2-tuple-pair',defs={'f':{
        'parameters':['a'],'root':'n0','sites':{'n0':['length','n1'],'n1':['local','f.a']}}})
    push('multiple-missing-rows',{'n0':['length','n1'],'n1':['length','n2'],'n2':['local','d0.x']},
         profile='a2-tuple-pair')
    for ch in ('unknown','option'):
        push('two-grounds-case-'+ch,{'n0':['case',ch,2,'n1'],'n1':['tuple',[]]})
    for op in ('add','sub'):
        for a,b in ((0,0),(0,1),(0,2),(1,0),(1,1),(1,3),(2,0),(2,1),(2,2),(2,3),
                    (3,2),(3,8),(4,1),(5,4),(7,7),(8,1),(8,7),(8,8),(9,6),(16,2)):
            p={'b':b} if a!=b else {}
            x='input' if a==b else 'b'
            push(op+f'-{a}-{b}',{'n0':[op,'n1','n2'],'n1':['local','d0.x'],'n2':['literal',x]},
                 p=a,pool=p)
        push(op+'-wrong-left',{'n0':[op,'n1','n2'],'n1':['local','d0.x'],'n2':['literal','z']},
             p=['tuple',['z']],pool={'z':1})
        push(op+'-wrong-right',{'n0':[op,'n1','n2'],'n1':['local','d0.x'],'n2':['literal','x']},
             p=0,pool={'x':['tuple',[]]})
        push(op+'-wrong-none',{'n0':[op,'n1','n2'],'n1':['local','d0.x'],
                              'n2':['length','n3'],'n3':['local','d0.x']},p=1)
    push('held-sample-followed-by-cut',{'n0':['tuple',['n1','n2','n3']],
         'n1':['tuple',[]],'n2':['local','d0.x'],'n3':['literal','b']},pool={'b':1},sel='n1')
    push('one-missing-grant',leaf,change=lambda d:d['grant'].pop('C'))
    push('one-unadmitted',leaf,change=lambda d:d['admissions'].pop('h'))
    return sorted(t)

def find(alt, candidates):
    spent=0
    first_private=None
    # Stop as soon as a *public* minimum is found; private minimum remains
    # the first one tested. If no public minimum exists, finish the grammar.
    for size,d0 in candidates:
        for W in range(MAX_W+1):
            for C in range(MAX_C+1):
                d=deepcopy(d0);d['grant']={'W':W,'C':C}
                if d0['start']=='one-missing-grant':
                    d['grant'].pop('C')
                for obs in ('ordinary','linked-exact'):
                    spent+=1
                    b=m_frozen_slice(evaluator_v1.evaluate(d,obs))
                    g=m_frozen_slice(alt.evaluate(deepcopy(d),obs))
                    if g['class']=='CAPPED' or b['class']=='CAPPED':
                        continue
                    changes=different_public(g,b)
                    private=desk_private(g,b)
                    if changes or (private and first_private is None):
                        hit={'size':size,'grant':d['grant'],'observer':obs,
                             'expected':{k:b[k] for k in ('class','public','paid','available','first_stop','grounds','count') if k in b},
                             'altered':{k:g[k] for k in ('class','public','paid','available','first_stop','grounds','count') if k in g},
                             'change':public_delta(g,b) if changes else private,'start':d}
                        if first_private is None:
                            first_private=hit
                        if changes:
                            return {'checked_projections':spent,'smallest':first_private,
                                    'smallest_public':hit}
    return {'checked_projections':spent,'smallest':first_private,'smallest_public':None}

def paired_controls():
    relevant=[d for _,d in templates() if d['start'] in (
        'formed-2-0-1','formed-2-1-0','nested-tuple-two-cells')]
    rows=[]
    for a,b,why in PAIRS:
        for raw in relevant:
            d=deepcopy(raw); d['grant']={'W':32,'C':8}
            outcomes={}
            for label,keys in (('baseline',()),('a',(a,)),('b',(b,)),('pair',(a,b))):
                o=m_frozen_slice(module(keys).evaluate(deepcopy(d),'linked-exact'))
                outcomes[label]={k:o[k] for k in ('class','public','paid','available','first_stop') if k in o}
                outcomes[label]['stage_slots']=[v['slots'] for v in o.get('events',()) if 'slots' in v]
            rows.append({'pair':[a,b],'reason':why,'case':d,'outcomes':outcomes})
    return rows

def main():
    catalog=json.loads(Path('MUTATION-RESULTS.json').read_text())
    cases=templates()
    out=[]
    for x in catalog['single']:
        if any(x['first'][k] is not None for k in ('ordinary','linked-exact','frozen-private')):
            continue
        name=x['ids'][0]; meaning=spec(name)['standing']
        if meaning=='equivalent':
            v={'checked_projections':0,'smallest':None,'smallest_public':None,
               'reason':'equivalence by algebra/order on exact naturals; panel executed separately'}
        else:
            v=find(module([name]),cases)
        out.append({'id':name,'standing':meaning,**v})
        print(name,v['checked_projections'],
              v['smallest']['start']['start'] if v['smallest'] else 'NONE',flush=True)
    orphan=deepcopy(next(d for _,d in cases if d['start']=='alleged-extra-site'))
    orphan['grant']={'W':2,'C':0}
    no_extra=deepcopy(orphan)
    no_extra['program']['definitions']['d0']['sites'].pop('n1')
    no_extra['start']='remove-sole-orphan-control'
    a=m_frozen_slice(evaluator_v1.evaluate(orphan,'ordinary'))
    b=m_frozen_slice(module(['IN_IGNORE_UNREACHED_SITE']).evaluate(orphan,'ordinary'))
    c=m_frozen_slice(evaluator_v1.evaluate(no_extra,'ordinary'))
    assert a['class']=='document-error' and c['public']==b['public']=={'result':0}
    results=lambda o:{k:v for k,v in o.items() if k not in ('events','reaches')}
    result={'grammar':{'templates':len(cases),'work':[0,MAX_W],'construction':[0,MAX_C],
                       'order':'written sites, pool entries, template ID, W, C, ordinary before linked-exact'},
            'survivors':out,'masking_controls':paired_controls(),
            'orphan_funded_control':{'negative_start':orphan,'passing_start':no_extra,
                                     'normal':results(a),'mutant':results(b),'control':results(c)}}
    Path('WITNESSES.json').write_text(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False)+'\n',
                                     encoding='utf-8')
if __name__=='__main__':
    main()
