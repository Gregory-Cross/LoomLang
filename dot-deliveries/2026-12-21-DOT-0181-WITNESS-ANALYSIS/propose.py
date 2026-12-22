"""Generate a finite, source-derived panel of prospective guards and controls.

No selection from captured answers. All documents are resolved JSON starts.
AQ ids cover the fixed choices/shape cells; CQ ids form an ordered, finite
size/grant grid around small natural and wrong-kind comparison boundaries.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

def fn(param,site,nodes):
    return {'parameters':[param],'root':site,'sites':nodes}

def b4(id, defs, choice, pool, offer, w, c, select, *, rule=False):
    d={'batch':'B6','start':id,'admission_mode':'program-choice-roots',
       'context':{'admission':'candidateA0','admission_map':'candidateMap','build':'candidateDeskOnly',
                  'descriptors':{'canonical':'candidateK0','hash':'candidateH0','profile':'b4-pair'},
                  'export':'b','program':id,'schedule':'no-external-interruption','scope':'serial-root'},
       'pool':pool,'admissions':{'h0':offer},'offered':['h0'],'grant':{'W':w,'C':c},
       'declarations':choice,'program':{'entry':'d0','definitions':defs},
       'selection':select}
    if rule:d['rule_mode']='guard-free-first-match'
    return d

def b8(id,defs,pool,offer,w,c,select,phase=None):
    d=b4(id,defs,[],pool,offer,w,c,select)
    d['batch']='B8'
    d['context']['descriptors']['profile']='b8-pair'
    d['builtin_pool']=['u0','u1']
    d['pool']={**d['pool'],'u0':['tuple',[]],'u1':['case','option',2,0,'u0']}
    if phase:
        d['context']['schedule']={'selection':select,'after':phase,'cause':'fixture-host-stop'}
    material=json.dumps(d,sort_keys=True,separators=(',',':')).encode('utf-8')
    d['fixture_key']='B8/'+id+'@'+sha256(material).hexdigest()[:12]
    return d

def aq():
    a=[]
    def p(id, nodes,pool,offer,w,c,select,description,decls=(('q',2),),root='r'):
        a.append((b4(id,{'d0':fn('p',root,nodes)},list(decls),pool,offer,w,c,select),description))
    p('AQ01-joint-refusal',
      {'r':['case','q',0,'x'],'x':['local','d0.p']},{'v0':0},'v0',4,1,['d0','r',1],
      'Both deficits at case quote: entry/read pay (2,0); exact case demand (3,2) at (2,1).')
    p('AQ02-case-hit',
      {'r':['case','q',0,'x'],'x':['literal','v0']},
      {'v0':0,'tag':['case','q',2,0,'v0']},'tag',5,2,['d0','r',1],
      'Result already held as admitted root: form still pays (3,2), returns the admitted case.')
    p('AQ03-nonempty-tuple-payload',
      {'r':['case_of','x','q',[[0,'a']],None],'x':['local','d0.p'],'a':['local','d0.r.b0']},
      {'v0':0,'t':['tuple',['v0']],'tag':['case','q',1,0,'t']},'tag',3,0,['d0','a',1],
      'Return the whole nonempty tuple ⟨0⟩, not its only field.',decls=(('q',1),))
    p('AQ04-constructor-range',
      {'r':['case','q',1,'x'],'x':['local','d0.p']},{'v0':0},'v0',0,0,['d0','r',1],
      'Pre-entry written constructor range; no execution despite zero grant.',decls=(('q',1),))
    p('AQ05-constructor-unresolved',
      {'r':['case','unknown',0,'x'],'x':['local','d0.p']},{'v0':0},'v0',0,0,['d0','r',1],
      'Pre-entry unresolved written constructor, not an unresolved analysis.')
    scope={'r':['case_of','x','q',[[0,'a']],None],'x':['local','d0.p'],'a':['local','d0.r.b0']}
    inp={'v0':0,'tag':['case','q',1,0,'v0']}
    p('AQ06-structural-purchase',scope,inp,'tag',3,0,['d0','r',1],
      'Ordinary returns 0; linked-exact selecting structural r is refused before entry.',decls=(('q',1),))
    p('AQ07-visit-zero',scope,inp,'tag',3,0,['d0','a',0],
      'Ordinary returns 0; linked-exact visit 0 is a configuration refusal.',decls=(('q',1),))
    p('AQ08-unknown-purchase',scope,inp,'tag',3,0,['d0','absent',1],
      'Ordinary returns 0; linked-exact selecting absent site is a configuration refusal.',decls=(('q',1),))
    d0=fn('p','r',{'r':['case_of','x','q',[[1,'c'],[0,'b']],None],
                    'x':['local','d0.p'],'c':['call','d0',['a']],
                    'a':['local','d0.r.b0'],'b':['local','d0.r.b1']})
    d=b4('AQ09-self-tail-join',{'d0':d0},[['q',2]],
         {'v0':0,'stop':['case','q',2,0,'v0'],'go':['case','q',2,1,'stop']},'go',6,0,['d0','x',2],rule=True)
    a.append((d,'One direct self-tail arm then distinct return arm; selected subject visit 2. No written formation, one held payload read per reached branch.'))
    defs={'d0':fn('p','r',{'r':['call','id',['a']], 'a':['case_of','x','q',[[0,'b']],None],
                           'x':['local','d0.p'],'b':['local','d0.a.b0']}),
          'id':fn('x','r',{'r':['local','id.x']})}
    d=b4('AQ10-direct-argument-screen',defs,[['q',1]],inp,'tag',7,0,['d0','r',1])
    a.append((d,'Direct analysis in call argument: intentionally refused by structural-operand screen; no bought projection.'))
    defs={'d0':fn('p','r',{'r':['call','id',['l']],'l':['let','a','u'],'u':['local','d0.l'],
                            'a':['case_of','x','q',[[0,'b'],[1,'c']],None],
                            'x':['local','d0.p'],'b':['local','d0.a.b0'],'c':['local','d0.a.b1']}),
          'id':fn('x','r',{'r':['local','id.x']})}
    for j in (0,1):
        inp={'v0':0,'v1':1,'tag':['case','q',2,j,f'v{j}']}
        d=b4(f'AQ{11+j:02}-forwarded-argument-{j}',defs,[['q',2]],inp,'tag',6,0,['d0','r',1])
        a.append((d,f'Authorized local witness after branch join into common call; branch {j} gets payload {j}.'))
    # Explicit two-level forbidden forwarding, not merely the direct screen.
    d=deepcopy(a[9][0]); d['start']='AQ13-trailing-let-screen'; d['context']['program']=d['start']
    d0=d['program']['definitions']['d0']
    d0['sites']['r']=['call','id',['l']];d0['sites']['l']=['let','z','a'];d0['sites']['z']=['local','d0.p']
    a.append((d,'Call argument trailing through let body to direct analysis also screens; no paid forwarding witness.'))
    none=deepcopy(a[10][0]);none['start']='AQ14-paid-none-bridge';none['context']['program']=none['start']
    none['admissions']['h0']='v0';none['grant']['W']=5
    a.append((none,'Outside case gives bare none; separately paid local supplies the call witness.'))
    base=deepcopy(a[8][0]);base['start']='AQ15-tail-base-short';base['context']['program']=base['start']
    base['grant']['W']=5;base['selection']=['d0','b',1]
    a.append((base,'The self-tail call commits and advances; base arm alone refuses work.'))
    return a

def cmp_doc(id,x,y,w,c,phase=None,analysis=False):
    pool={'n0':0,'z':['case','truth',2,0,'u0']}
    def ref(q):
        if q=='tuple':return 'u0'
        if q=='case':return 'z'
        pool[f'n{q}']=q
        return f'n{q}'
    xname=ref(x);yname=ref(y)
    root='a' if analysis else 'r'
    nodes={'r':['prim','compare',['left','right']], 'left':['local','d0.p'],
           'right':['literal',yname]}
    if analysis:
        nodes|={'a':['case_of','r','order',[[0,'low'],[1,'same'],[2,'high']],None],
                'low':['local','d0.a.b0'],'same':['literal','n0'],'high':['literal','n0']}
    return b8(id,{'d0':fn('p',root,nodes)},pool,xname,w,c,['d0','r',1],phase)

def comparisons():
    a=[]
    for x,y,axis in [(0,1,'exact'),(0,2,'hold'),(0,2,'commit'),(0,2,'branch-later-stop'),
                      (0,'tuple','wrong-right-tuple'),(0,'case','wrong-right-case'),
                      ('tuple','tuple','wrong-both-tuple'),('case','case','wrong-both-case')]:
        id=f'CQ{1+len(a):02}-{axis}'
        if isinstance(x,int) and isinstance(y,int):
            a0=max(1,x.bit_length()); b0=max(1,y.bit_length()); p=(2*(a0+b0+2)).bit_length()
            w=a0+b0+4+4*p+(2*a0 if a0==b0 else 0)+3
            c=2
        else:
            w=6; c=0
        doc=cmp_doc(id,x,y,w,c,axis if axis in ('hold','commit') else None,axis=='branch-later-stop')
        a.append((doc,f'Minimum explicit comparison shape for {axis}: operands {x!r}, {y!r}, grant ({w},{c}).'))
    # Warm compare: existing result held by root, then actual Compare commits with fixed C.
    d=cmp_doc('CQ09-existing-order',0,0,27,2)
    d['pool']['so']=['case','order',3,1,'u0'];d['builtin_pool'].append('so')
    a.append((d,'Seed interned order.1(⟨⟩), then compare 0 and 0; full construction 2 still due.'))
    d=cmp_doc('CQ10-crossed-digits',5,6,39,2)
    a.append((d,'101 versus 110: high first gives less at bit 1, low first wrongly gives greater; least crossing pair below 8.'))
    d=cmp_doc('CQ11-shared-child-twice',0,0,27,2)
    nodes=d['program']['definitions']['d0']['sites']
    nodes['r']=['prim','compare',['left','left']];del nodes['right']
    d['selection']=['d0','left',2]
    a.append((d,'Same written local occurs in both compare operands; two dynamic commits, sample local visit 2.'))
    for j in (0,1):
        nodes={'r':['let','a','tup'],'a':['case_of','x','option',[[0,'a0'],[1,'a1']],None],
               'x':['local','d0.p'],'a0':['literal','zero'],'a1':['literal','one'],
               'tup':['tuple',['joined','constant']],'joined':['local','d0.r'],'constant':['literal','one']}
        d=b8(f'CQ{12+j:02}-joined-tuple-{j}',{'d0':fn('p','r',nodes)},
             {'zero':0,'one':1,'tag1':['case','option',2,1,'zero']},'u1' if j==0 else 'tag1',
             10,3,['d0','tup',1])
        a.append((d,f'Post-join tuple uses selected result, then a constant one; expected ordered slots {j},1. Neither arm needs its binder.'))
    for j,off in [(0,0),(1,'tuple')]:
        id=f'CQ{14+j:02}-a3a-wrong-kind'
        d=cmp_doc(id,off,'tuple',6,0)
        d['batch']='P181';d['context']['descriptors']['profile']='a3a-pair'
        d.pop('fixture_key');d.pop('admission_mode')
        # Opaque desk binding labels and a rooted empty tuple via literal (also explicitly reserved).
        d['builtin_pool']=['u0'];d['pool'].pop('u1')
        a.append((d,'A3a source-confirmed mixed or both wrong kind (PROGRAM-INPUT 109–125); stands separately from B8 conditional result.'))
    return a

def ordered_grid():
    for x in range(8):
        for y in range(8):
            a=max(1,x.bit_length());b=max(1,y.bit_length())
            w=pays=3+a+b+4+4*(2*(a+b+2)).bit_length()+(2*a if a==b else 0)
            for gw in sorted({0,1,2,3,w-1,w,w+1}):
                for gc in range(4):
                    tag=f'CG-{x}-{y}-{gw}-{gc}'
                    yield cmp_doc(tag,x,y,gw,gc)

def main():
    dest=Path('proposed'); dest.mkdir(exist_ok=True)
    rows=[]
    for d,note in aq()+comparisons():
        if 'fixture_key' in d:
            del d['fixture_key']
            u=json.dumps(d,sort_keys=True,separators=(',',':')).encode('utf-8')
            d['fixture_key']='B8/'+d['start']+'@'+sha256(u).hexdigest()[:12]
        name=d['start']+'.json'
        (dest/name).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        rows.append({'id':d['start'],'path':'proposed/'+name,'description':note,
                     'sites':sum(len(f['sites']) for f in d['program']['definitions'].values()),
                     'grant':d['grant']})
    Path('PROPOSED-INDEX.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'{len(rows)} proposed documents; {sum(1 for _ in ordered_grid())} comparison-grid starts')
if __name__=='__main__':main()
