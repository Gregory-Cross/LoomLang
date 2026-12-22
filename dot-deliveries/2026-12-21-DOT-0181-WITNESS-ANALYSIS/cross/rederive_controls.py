"""Proposed source-only starts; the expected answers below are derivations, not runs."""
from copy import deepcopy
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json

D=Path(__file__).parent
O=D/'PROPOSED-STARTS'
O.mkdir(exist_ok=True)

def bare(x):
    return json.dumps(x,ensure_ascii=True,separators=(',',':'))+'\n'

def definition(sites,root='n0',p='p0'):
    return {'parameters':[p],'root':root,'sites':sites}

def new(label,profile,defs,pool,offered,W,C,sel,*,rule=False,program=None,mode='no-external-interruption'):
    doc={'batch': 'PAPER-B8-0181' if profile=='b8-pair' else
                  ('PAPER-A3A-0181' if profile=='a3a-pair' else 'PAPER-B4-0181'),
         'start':label,
         'context':{'admission':'paper-choice-domain','admission_map':label,
                    'build':'source-only-not-installed',
                    'descriptors':{'canonical':'paper-fixture','hash':'not-an-installed-binding','profile':profile},
                    'export':'b','program':program or label,'schedule':mode,'scope':'serial-root'},
         'pool':pool,'admissions':{'h0':offered},'offered':['h0'],'grant':{'W':W,'C':C},
         'declarations':{},
         'program':{'entry':'d0','definitions':defs},
         'selection':sel}
    if profile!='a3a-pair':
        doc['admission_mode']='program-choice-roots'
    if profile=='b8-pair':
        doc['builtin_pool']=['u0','u1']
        # Candidate key derived from this proposed start; no qualification or registration claim.
        doc['fixture_key']=doc['batch']+'/'+label+'@'+sha256(bare(doc).encode()).hexdigest()[:12]
    if profile=='a3a-pair':
        doc['builtin_pool']=[]
    if rule:
        doc['rule_mode']='guard-free-first-match'
    return doc

def store(doc, ordinary, *, selected=None, available=None, paid=None, events=(), note=None):
    fn=doc['start']
    data=bare(doc).encode()
    (O/(fn+'.json')).write_bytes(data)
    pred.append({'start':fn,'sha256':sha256(data).hexdigest(),
                 'profile':doc['context']['descriptors']['profile'],
                 'grant':doc['grant'],'ordinary':ordinary,
                 'selected_debit':selected, 'available_at_sample':available,
                 'paid_steps':paid, 'event_order_with_debits':list(events),'note':note})

def bits(n):
    return max(1,n.bit_length())

def cmp_quote(a,b):
    aw,bw=bits(a),bits(b)
    return aw+bw+4+4*bits(2*(aw+bw+2))+(2*aw if aw==bw else 0),2

def litnat(n):
    return ["natural",bits(n),bin(n)[2:][::-1]]

def paid(*site):
    return [[s,[1,0]] for s in site]

def ret(value):
    return {'return':value}

def stop(kind,site):
    return {'stop':kind,'first_unpaid_or_bound_site_private':site}

pred=[]
basepool={'zero':0,'base':['case','option',2,0,'zero'],'more':['case','option',2,1,'base']}
tailsites={'d0':definition({
    'n0':['case_of','n1','option',[[0,'n2'],[1,'n3']],None],
    'n1':['local','d0.p0'],'n2':['local','d0.n0.b0'],
    'n3':['call','d0',['n4']],'n4':['local','d0.n0.b1']})}
tail_prefix=('entry','d0.n1@1','d0.n4@1','d0.n3@1','d0.n1@2')
store(new('T01-TAIL-VISIT','b4-pair',tailsites,basepool,'more',6,0,['d0','n1',2],
          rule=True,program='tail-one'),ret(0),selected=[1,0],available=[1,0],paid=6,
      events=paid(*tail_prefix,'d0.n2@1'),
      note='Direct self-tail branch commits call with n4@1 witness; second activation n1@2 is distinct. No physical reuse claim.')
store(new('T02-TAIL-BASE-SHORT','b4-pair',tailsites,basepool,'more',5,0,['d0','n2',1],
          rule=True,program='tail-one'),stop('work','d0.n2@1'),selected=[0,0],available=[0,0],paid=5,
      events=paid(*tail_prefix))
store(new('T03-TAIL-OTHER-ARM','b4-pair',tailsites,basepool,'base',3,0,['d0','n3',1],
          rule=True,program='tail-one'),ret(0),selected=[0,0],available=[0,0],paid=3,
      events=paid('entry','d0.n1@1','d0.n2@1'),note='The selected call did not reach a quote.')

bridge_pool={'zero':0,'one':1,'tag':['case','option',2,1,'one']}
bridge={'d0':definition({
    'n0':['call','d1',['n1']], 'n1':['let','n2','n5'],
    'n2':['case_of','n3','option',[[1,'n4']],'n6'],
    'n3':['local','d0.p0'],'n4':['local','d0.n2.b0'],
    'n5':['local','d0.n1'],'n6':['literal','zero']}),
    'd1':definition({'n0':['local','d1.p0']})}
for label,offered,W,answer,events in [
 ('A01-ARG-BRIDGE-HIT','tag',6,1,paid('entry','d0.n3@1','d0.n4@1','d0.n5@1','d0.n0@1','d1.n0@1')),
 ('A02-ARG-BRIDGE-NONE','zero',5,['case','option',2,0,['tuple',[]]],
  paid('entry','d0.n3@1','d0.n5@1','d0.n0@1','d1.n0@1'))]:
    store(new(label,'b4-pair',bridge,bridge_pool,offered,W,0,['d0','n0',1],
              program='paid-bridge'),ret(answer),selected=[1,0],available=[1,0],paid=W,
          events=events,note='CALL at n0 uses d0.n5@1, not forwarded initializer origin.')
direct=deepcopy(bridge)
direct['d0']['sites']['n0']=['call','d1',['n2']]
del direct['d0']['sites']['n1']
del direct['d0']['sites']['n5']
store(new('A03-DIRECT-ARG-SCREEN','b4-pair',direct,bridge_pool,'tag',6,0,['d0','n0',1]),
      {'tool_error_before_entry':'case analysis as live call argument'},paid=0,
      note='PROGRAM-INPUT 67–70 screen; arm would pay, but no selected call, quote, or public event projection.')
construct={'d0':definition({'n0':['call','d1',['n1']], 'n1':['case','option',1,'n2'],
                            'n2':['local','d0.p0']}),
           'd1':definition({'n0':['local','d1.p0']})}
store(new('A04-CONSTRUCTOR-AS-ARG','b4-pair',construct,{'zero':0},'zero',7,2,['d0','n0',1]),
      ret(['case','option',2,1,0]),selected=[1,0],available=[1,0],paid=5,
      events=[*paid('entry','d0.n2@1'),['d0.n1@1',[3,2]],*paid('d0.n0@1','d1.n0@1')],
      note='Constructor is not an analysis. Its payload natural width one is covered and P-Call charges no argument contribution.')

b8pool={'z':litnat(0),'one':litnat(1),'u0':['tuple',[]],
        'u1':['case','option',2,0,'u0'],'usome':['case','option',2,1,'z']}
join={'d0':definition({
    'n0':['let','n1','n5'],
    'n1':['case_of','n2','option',[[0,'n3'],[1,'n4']],None],
    'n2':['local','d0.p0'],'n3':['literal','z'],'n4':['literal','one'],
    'n5':['tuple',['n6','n7']],'n6':['local','d0.n0'],'n7':['literal','one']})}
for bit,off,bod in [(0,'u1','n3'),(1,'usome','n4')]:
    store(new(f'J0{bit+1}-BRANCH-TO-TUPLE','b8-pair',join,b8pool,off,10,3,['d0','n5',1],
              program='join-slots'),ret(['tuple',[bit,1]]),selected=[5,3],available=[0,0],paid=6,
          events=[*paid('entry','d0.n2@1','d0.'+bod+'@1','d0.n6@1','d0.n7@1'),['d0.n5@1',[5,3]]],
          note='Both arm binders unused; slot-0 distinguishes the predecessor; [0,1] is the staged-slot reversal control.')
nested={'d0':definition({
 'n0':['case_of','n1','option',[[1,'n2']],'n3'],'n1':['local','d0.p0'],
 'n2':['case_of','n4','option',[[1,'n5']],'n6'],'n3':['literal','zero'],
 'n4':['local','d0.n0.b0'],'n5':['local','d0.n2.b0'],'n6':['local','d0.n0.b0']})}
store(new('N01-NESTED-ELSE-OUTER-BINDER','b4-pair',nested,basepool,'more',4,0,['d0','n6',1]),
      ret(['case','option',2,0,0]),selected=[1,0],available=[0,0],paid=4,
      events=paid('entry','d0.n1@1','d0.n4@1','d0.n6@1'),
      note='Inner same-choice absent ordinal takes else; it must preserve the outer branch binder.')

crossing=[(a,b) for a,b in combinations(range(8),2) if bits(a)==bits(b) and
          litnat(a)[2]>litnat(b)[2]]
assert crossing==[(5,6)]
cmp_sites={'d0':definition({'n0':['prim','compare',['n1','n2']],
                             'n1':['local','d0.p0'],'n2':['literal','six']})}
cmp_pool={**b8pool,'five':litnat(5),'six':litnat(6)}
cmp_pay=cmp_quote(5,6); assert cmp_pay==(36,2)
store(new('C01-CMP-HIGH-BITS','b8-pair',cmp_sites,cmp_pool,'five',39,2,['d0','n0',1]),
      ret(['case','order',3,0,['tuple',[]]]),selected=[36,2],available=[0,0],paid=4,
      events=[*paid('entry','d0.n1@1','d0.n2@1'),['d0.n0@1',[36,2]]],
      note='5=101, 6=110; first differing position from high is bit 1, while bit 0 gives the opposite order.')
alias={'d0':definition({'n0':['prim','compare',['n1','n1']],'n1':['local','d0.p0']})}
eq_pay=cmp_quote(0,0); assert eq_pay==(24,2)
store(new('C02-CMP-SAME-SITE-TWICE','b8-pair',alias,b8pool,'z',27,2,['d0','n1',2]),
      ret(['case','order',3,1,['tuple',[]]]),selected=[1,0],available=[24,2],paid=4,
      events=[*paid('entry','d0.n1@1','d0.n1@2'),['d0.n0@1',[24,2]]],
      note='Same written local site and same returned reference, but both dynamic positions pay. The selected local commits before Compare.')
for k in ('hold','commit'):
    end=(k=='commit')
    store(new('C03-CMP-HOLD-STOP' if not end else 'C04-CMP-COMMIT-STOP','b8-pair',alias,
              b8pool,'z',27,2,['d0','n0',1],mode={'selection':['d0','n0',1],'after':k,'cause':'paper stop'}),
          stop('controlled host (paper stop)','d0.n0@1'),
          selected=[24,2] if end else [0,0],available=[0,0] if end else [24,2],paid=4 if end else 3,
          events=[*paid('entry','d0.n1@1','d0.n1@2'),*([['d0.n0@1',[24,2]]] if end else [])],
          note='Hold stop releases without Commit; Commit-edge stop leaves selected debit. No Add-specific supplements imported.')
cmp_arm={'d0':definition({
    'n0':['case_of','n1','order',[[0,'n4'],[1,'n5'],[2,'n6']],None],
    'n1':['prim','compare',['n2','n3']],'n2':['local','d0.p0'],'n3':['literal','eight'],
    'n4':['local','d0.n0.b0'],'n5':['literal','z'],'n6':['literal','one']})}
short_pay=cmp_quote(1,8); assert short_pay==(25,2)
for grant in (28,29):
    store(new(f'C{5+grant-28:02d}-COMPARE-THEN-BRANCH','b8-pair',cmp_arm,{**b8pool,'eight':litnat(8)},
              'one',grant,2,['d0','n1',1],program='compare-branch'),
          stop('work','d0.n4@1') if grant==28 else ret(['tuple',[]]),
          selected=[25,2],available=[grant-28,0],paid=4+int(grant==29),
          events=[*paid('entry','d0.n2@1','d0.n3@1'),['d0.n1@1',[25,2]],
                  *(paid('d0.n4@1') if grant==29 else [])],
          note='At W28 compare commits but arm local refuses; at W29 the Commit sample has 1 W although final W=0.')

for name,left,right in [
    ('K01-A3A-MIXED-KINDS','natural','tuple'),
    ('K02-A3A-EQUAL-WRONG-KIND','tuple','tuple')]:
    l=['local','d0.p0'] if left=='natural' else ['literal','u0']
    r=['literal','u0']
    sites={'d0':definition({'n0':['prim','compare',['n1','n2']],'n1':l,'n2':r})}
    store(new(name,'a3a-pair',sites,{'z':0,'u0':['tuple',[]]},'z',6,0,['d0','n0',1]),
          ret(['case','option',2,0,['tuple',[]]]),selected=[3,0],available=[0,0],paid=4,
          events=[*paid('entry','d0.n1@1','d0.n2@1'),['d0.n0@1',[3,0]]],
          note='PROGRAM-INPUT 123 explicitly binds A3a wrong-kind quote 1+1+1/0 and the admitted none returned by a paid event.')

for row in pred:
    if row['selected_debit'] is None:
        assert row['paid_steps']==0
        continue
    assert row['paid_steps']==len(row['event_order_with_debits'])
    # No control overdraws either ledger axis.
    sums=[sum(e[1][i] for e in row['event_order_with_debits']) for i in (0,1)]
    assert sums[0]<=row['grant']['W'] and sums[1]<=row['grant']['C']
(O/'PREDICTIONS.json').write_text(json.dumps(pred,indent=2)+'\n',encoding='utf-8')
print(len(pred),'proposed forms with budget arithmetic checks; no evaluator execution')
