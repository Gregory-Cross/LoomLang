"""Source-first B8 ledger challenges; never imports an older or revised evaluator."""
import csv
import itertools
import json
import re
import sys
from pathlib import Path

INPUT = Path(sys.argv[1]) if len(sys.argv) == 2 else Path('q0182/inputs')
DOCS = INPUT / 'docs/spec/evaluator'
OLD = INPUT / 'dot-deliveries/2026-12-21-DOT-0177-B8-SEPARATORS-R1/evidence'

def cells(line):
    return [x.strip().strip('"`') for x in line.strip().strip('|').split('|')]

def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))

def deficits(ask, left):
    return tuple(max(0,x) for x in sub(ask,left))

def check(ask,left,order=(0,1)):
    measure = tuple((i,max(0,ask[i]-left[i])) for i in order)
    summary = tuple(dict(measure)[i] for i in (0,1))
    return ('work' if summary[0] else 'construction' if summary[1] else None,
            summary, measure)

def bw(n):
    return max(1,n.bit_length())

def price(x,y):
    a,b=bw(x),bw(y)
    if y==0:
        return 'zero',(a+b+4,3),(0,x),(a+b,3,0,1)
    q,r=divmod(x,y)
    K=max(1,a-b+1); L=min(a,b); p=bw(2*(a+b+2))
    R=3+K+L
    T=8*p if a<b else b+1+8*p
    gamma=2*R if a<b else 8*a*(b+1)+2*R
    return ('short' if a<b else 'funded'),(a+b+R+T+gamma,3+bw(q)+bw(r)),(q,r),(a+b,R,T,gamma)

def compare(x,y):
    a,b=bw(x),bw(y)
    p=bw(2*(a+b+2))
    return a+b+3+4*p+(1 if a!=b else 1+2*max(a,b)),2

def attr(case,site):
    hits=[a for a in case['attempts'] if a['site']==site]
    assert len(hits)==1, (site,len(hits))
    return hits[0]

def exact(case,d,a,point,ordinal=None):
    assert case['projection']['purchased']=={'debit':list(d),'available':list(a)}
    s=case['selection']['sample_at']
    assert (s['site'],s['visit'],s['when'])==('n0',1,point)
    if ordinal is not None:assert s['ordinal']==ordinal

src=(DOCS/'CASES-DIVMOD-COMPARE.md').read_text()
g={}; p={}; vals={}
for line in src.splitlines():
    c=cells(line)
    if re.fullmatch(r'G\d\d',c[0]):
        g[c[0]]=(c[1],c[3],json.loads(c[4]),None if c[5]=='—' else json.loads(c[5]))
    if re.fullmatch(r'P\d\d',c[0]):
        p[c[0]]=json.loads(c[6])
    if re.fullmatch(r'v\d',c[0]):
        vals[c[0]]=int(c[2])
assert len(g)==51 and len(p)==13 and len(vals)==9
def grant(ident):
    a=g[ident][2]
    return a['W'],a['C']
def operand(ident):
    program,m,_,_=g[ident]
    assert m in {'A01','A04'}
    left=vals['v3' if m=='A01' else 'v4']
    child=p[program][p[program]['n0'][2][1]]
    assert child[0]=='literal'
    return left,vals[child[1]]

archive=json.loads((OLD/'FIXED.json').read_text())['cases']
linked={g:xs[1] for g,xs in archive.items()}
assert set(linked)==set(g)
result={}
zero_doc=(DOCS/'DIVMOD-ZERO.md').read_text()
assert 'permits no extra debit for the selected children' in zero_doc
assert 'No scheduled size pass' in zero_doc
for key in ('G01','G11'):
    q=grant(key); x,y=operand(key)
    arm,bill,value,components=price(x,y)
    b=sub(q,(3,0)); remaining=sub(b,bill)
    assert (arm,bill,value,components)==('zero',(8,3),(0,7),(4,3,0,1))
    a=attr(linked[key],'n0')
    assert tuple(a['before'])==b and tuple(a['debit'])==bill
    assert a['site']=='n0' and a['visit']==1
    assert [int(i['value']) for i in linked[key]['projection']['return']['fields']]==list(value)
    exact(linked[key],bill,remaining,'commit',4)
    alt=(bill[0],bill[1]+1)
    assert check(alt,b)[:2]==('construction',(0,1))
    next_after=(1,0)
    dup=check(next_after,remaining)[0]
    result[key]={'before':b,'standard':{'debit':bill,'after':remaining,'return':value},
                 'extra_child':{'quote':alt,'first_stop':'construction','n0_commit':False,
                                'debit':(0,0),'after':b,'deficits':(0,1)},
                 'extra_request':{'after_original_commit':True,'next_quote':next_after,
                     'terminal':dup or 'return','bought_debit':bill,'bought_pair':remaining,
                     'final':remaining if dup else sub(remaining,next_after)}}
q=(11,4); b=sub(q,(3,0))
assert check((8,4),b)[0] is None and check((1,0),sub(b,(8,3)))[0]=='work'
result['Z02-funded-threshold']={'P':'P01','G-family':'G01/G11','grant':q,
  'baseline_debit':(8,3),'mutated_child_debit':(8,4),
  'baseline_after':sub(b,(8,3)),'mutated_child_after':sub(b,(8,4)),
  'alternate_post_commit_request':'work stop'}
result['L02-debit-only']={'G':'G11','anchor':('d0','n0',1,4,'commit'),
  'available_unchanged':(0,0),'debit':(8,3),'altered_debit':(0,0), 'channel':'X'}

q=grant('G06'); prefix=[('[entry]',(1,0)),('n1',(1,0))]
b=sub(sub(q,prefix[0][1]),prefix[1][1])
c=linked['G06']; a=attr(c,'n2')
assert q==(2,3) and b==(0,3)
assert [(x['site'],tuple(x['debit'])) for x in c['commits']]==prefix
assert a['before']==list(b) and a['phases']==['Quote','WorkCheck']
assert a['deficits']=={'W':1,'C':0} and a['site']=='n2' and a['visit']==1
assert c['selection']['syntax_reached'] and not c['selection']['attempted']
exact(c,(0,0),b,'admitted_end')
result['G06-record-only']={'commits':prefix,'altered_list':prefix[:1],'actual_paid_unchanged':(2,0),
 'first_stop':['d0','n2',1,'work'],'n0_attempted':False,'selected_debit':(0,0),'available':b,'channel':'P'}

q=(3,1); pr=((1,0),(1,1),(1,0)); b=q
assert p['P06']['n1']==['tuple',[]] and p['P06']['n2']==['literal','v0']
for d in pr:b=sub(b,d)
wk=(1+bw(vals['v0'])+1,0)
assert b==(0,0) and check(wk,b)[:2]==('work',(3,0))
assert grant('G15')==(4096,1)
a=attr(linked['G15'],'n0'); bgood=tuple(ag-x for ag,x in zip(grant('G15'),(3,1)))
assert a['row']=='wrong' and tuple(a['before'])==bgood and tuple(a['debit'])==wk
assert check((3,1),bgood)[:2]==('construction',(0,1))
exact(linked['G15'],wk,sub(bgood,wk),'commit',4)
wk_control=linked['G47']; assert attr(wk_control,'n0')['row']=='wrong'
result['G15-derived']={'root_grant':q,'operands_debit':pr,'before':b,'quote':wk,
 'deficits':(3,0),'refuses_at':'WorkCheck','reserves':False,'stages':False,'fatal_axis':'work',
 'hold_only':'extra private reservation record, no Stage','stage_only':'extra private Stage, no reservation',
 'scope':'Derived grant, not original published G15'}
result['K03-C-only']={'G':'G15','before':bgood,'quote':wk,'altered_quote':(wk[0],1),
 'correct_after':sub(bgood,wk),'altered_final':bgood,'altered_deficits':(0,1),'channel':'O'}
result['K03-contributions']={'original_family':'P06/P10','available_non_natural_forms':['empty tuple'],
 'widths':[1,1],'omitting_left_right_or_unit_is_same_price_in_family':True,
 'scope':'insufficient width diversity, not global equivalence'}

q=grant('G07'); b=sub(q,(3,0)); a=attr(linked['G07'],'n0')
assert check((8,3),b)[:2]==('work',(8,1)) and a['deficits']=={'W':8,'C':1}
assert a['phases']==['Quote','PairCheck'] and 'ordered_tests' not in a
test=0
for w,c,W,C in itertools.product(range(5),repeat=4):
    lhs=check((w,c),(W,C)); rhs=check((w,c),(W,C),(1,0))
    assert lhs[:2]==rhs[:2] and lhs[2]!=rhs[2]
    test+=1
result['G07-order-only']={'old_fragments':['Quote','PairCheck'],'before':b,'quote':(8,3),
   'normal_ordered_tests':check((8,3),b)[2],'reversed_ordered_tests':check((8,3),b,(1,0))[2],
   'same_terminal_projections_and_aggregate_trace':True,
   'algebra_control_points':test,'if_record_adds_ordered_tests':'private only'}

q=grant('G50')
assert p['P12']['n4']==['case','order',1,'n5']
assert p['P12']['n1']==p['P12']['n2']==['local','d0.p0']
b=sub(q,(2,1)); assert b==(4094,4)
c=linked['G50']; a=attr(c,'n4')
assert tuple(a['before'])==b and tuple(a['debit'])==(3,2)
assert a['staged']['content']['ordinal']==1 and a['staged']['content']['choice']=='order'
assert tuple(a['after'])==sub(b,(3,2))==(4091,2)
cmp=compare(8,8); assert cmp==(40,2)
n0_b=sub(a['after'],(2,0))
assert tuple(attr(c,'n0')['before'])==n0_b==(4089,2)
exact(c,cmp,sub(n0_b,cmp),'commit',6)
assert c['projection']['return']['ordinal']==1
result['G50-n4-stage-ordinal']={'site':'n4@1','ordinal':1,'altered_ordinal':0,'charge':(3,2),
  'before':b,'after':tuple(a['after']),'main_result':'order.1 over admitted u0',
  'selected_main_debit':cmp,'selected_main_available':sub(n0_b,cmp),'channel':'P'}

for key in ('G32','G33'):
    q=grant(key); x,y=operand(key)
    _,_,_,sched=g[key]; assert sched['site']=='n0' and sched['visit']==1
    arm,bill,val,_=price(x,y)
    assert arm=='short' and (bill,val)==((68,7),(0,7))
    b=sub(q,(3,0)); r=sub(b,bill); a=attr(linked[key],'n0')
    assert a['before']==list(b) and a['terminal']['cause']=='memory guard'
    if sched['stage']=='after_commit':
        assert key=='G33' and a['phases'][-2:]==['Commit','HostStop']
        exact(linked[key],bill,r,'commit',4)
        assert a['staged']['content']['kind']=='tuple'
        result['G33-after-commit']={'stop':('physical','memory guard','after_commit'),
           'site':'n0@1','settled_debit':bill,'available':r,'hold_after_cleanup':(0,0),
           'drop_paid_record_only_keeps_sample':'P','drop_bought_debit_only_keeps_time':'X'}
    else:
        assert key=='G32' and a['phases'][-2:]==['HostStop','Release']
        assert 'Stage' not in a['phases'] and 'Commit' not in a['phases']
        exact(linked[key],(0,0),b,'admitted_end')
        result['G32-neighbor']={'site':'n0@1','before':b,'during_hold':r,
           'paid_debit':(0,0),'final_available':b,'is_eligible_for_after_commit_controls':False}

for key in ('G23','G24'):
    a=attr(linked[key],'n0'); x,y=operand(key)
    arm,bill,_,components=price(x,y)
    assert arm=='funded' and a['price_components']==list(components)
    assert tuple(a['measured_widths'])==tuple(map(bw,divmod(x,y)))
    assert (a['work'],a['measured_construction'])==bill
    q=(3,0) if key=='G23' else (3,5)
    b=sub(q,(3,0))
    lo,hi=(bill[1],bill[1]) if y==1 else (5,components[1])
    result[f'{key}-derived-work-refusal']={'root_grant':q,'before':b,'funded_work':bill[0],
       'cheap_demand':(lo,hi),'clipped_C':(max(0,lo-b[1]),max(0,hi-b[1])),
       'primary':'work','work_deficit':bill[0],'allowed_phases':['Quote','WorkCheck'],
       'only_hold_vs_only_size':['WorkHold without SizePass','SizePass without WorkHold'],
       'standalone_stage_forbidden':True}
assert result['G23-derived-work-refusal']['cheap_demand']==(7,7)
assert result['G24-derived-work-refusal']['clipped_C']==(0,2)

matrix=json.loads((OLD/'MATRIX.json').read_text())
minima=json.loads((OLD/'MINIMAL.json').read_text())
pairs=[k for k,v in minima['focal_certificates'].items() if v['result']=='separator']
def public_grade(x):
    return x in ('O','X')
def row_has_fixed_public(k):
    return any(public_grade(x) for row in matrix['clauses'][k]['codes'] for x in row)
set_rows={k.split('/')[0] for k in pairs}
assert len(pairs)==len(set_rows)==7
assert sorted(x for x in set_rows if row_has_fixed_public(x))==['R45.a']
idx=matrix['row_order'].index('G04')
row=matrix['clauses']['R45.a']; col=row['alternatives'].index('OMIT_UNCOMMITTED_SAMPLE')
assert row['codes'][idx][col]=='X'
assert minima['focal_certificates']['R45.a/PRIOR_DEBIT_FOR_UNCOMMITTED']['candidate_rank']==729
alt=list(csv.DictReader((OLD/'ALTERNATIVES.tsv').open(),delimiter='\t'))
assert len(alt)==len({x['id'] for x in alt})==118
result['counting']={'prior_unique_alternatives':118,'prior_threshold_causal_public_pairs':len(pairs),
  'prior_rows_newly_public':len(set_rows)-sum(row_has_fixed_public(x) for x in set_rows),
  'prior_row_already_public':'R45.a via OMIT_UNCOMMITTED_SAMPLE at G04 linked-exact',
  'separately_installable_headroom':128-len(alt),'pairs':sorted(pairs)}

print(json.dumps(result,sort_keys=True,indent=2))
