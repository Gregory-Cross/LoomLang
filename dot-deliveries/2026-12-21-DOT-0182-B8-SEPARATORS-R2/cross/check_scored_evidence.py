"""Audit frozen 0182 artifacts against independently derived event and source anchors."""
import csv
import hashlib
import json
import sys
from pathlib import Path

if len(sys.argv)!=3: raise SystemExit("usage: check_scored_evidence.py inputs delivery")
I,D=map(Path,sys.argv[1:])
E=D/'evidence'
old=I/'dot-deliveries/2026-12-21-DOT-0177-B8-SEPARATORS-R1/evidence'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def readtsv(p): 
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def get(o,k):return o[k] if k in o else None

f=load(D/'FREEZE.json')
assert f['limits']==[51,16,16,128,64] and f['caps']['mutants']=='CAPPED'
assert len(f['files'])==14 and all(sha(D/k)==v for k,v in f['files'].items())
assert len(f['public_specs'])==7 and all(sha(I/r['path'])==r['sha256'] for r in f['public_specs'])
assert f['baseline']['r1_fixed_sha256']==sha(old/'FIXED.json')
assert f['baseline']['r1_matrix_sha256']==sha(old/'MATRIX.json')
assert f['baseline']['r1_minimal_sha256']==sha(old/'MINIMAL.json')
assert f['baseline']['r1_counts_sha256']==sha(old/'COUNTS.json')
assert (f['baseline']['threshold_clause_competitor_pairs'],f['baseline']['new_public_rows'],f['baseline']['already_public_rows'])==(7,6,['R45.a'])
prior,fresh=load(old/'THRESHOLDS.json'),load(E/'THRESHOLDS.json')
assert prior['rows']==fresh['rows']
assert (fresh['canonical_candidates'],fresh['raw_candidate_labels'])==(915,2126)
muts=readtsv(D/'R2-MUTANTS.tsv'); clauses=readtsv(D/'R2-CLAUSE-MAP.tsv'); deferred=readtsv(D/'CAPPED.tsv')
assert len(muts)==len({r['id'] for r in muts})==f['competitors']==128
assert len(clauses)==len({r['id'] for r in clauses})==f['rules']==230
assert all(r['alternatives']=='—' or set(r['alternatives'].split(','))<={z['id'] for z in muts} for r in clauses)
assert [int(r['priority']) for r in deferred]==list(range(1,len(deferred)+1)) and any(r['qualification'].startswith('CAPPED') for r in deferred)

r=load(E/'REPAIR-CONTROLS.json')
z=r['Z02_b_Z09_b']
for g,b,normal_rem,sec_final,stop in [('G01',[4093,3],[4085,0],[4084,0],None),('G11',[8,3],[0,0],[0,0],'work')]:
    w=z[g]
    assert w['correct_single']['before']==b and w['correct_sample']==w['duplicate_sample']=={'debit':[8,3],'available':normal_rem}
    a=w['duplicate_extra_attempt']
    assert a['work']==1 and a['quoted_construction']==0 and a['site'].startswith('[extra:')
    assert a['before']==normal_rem and a['after']==sec_final
    assert get(a.get('terminal',{}),'cause')==stop
    originals=[x for x in w.values() if isinstance(x,dict) and x.get('site')=='n0' and x.get('quoted_construction')==4]
    assert len(originals)==1
    alt=originals[0]
    assert alt['before']==alt['after']==b and alt['debit']==[0,0]
    assert alt['work']==8 and alt['phases']==['Quote','PairCheck'] and alt['holds']==[]
    assert alt['deficits']=={'W':0,'C':1} and alt['terminal']['cause']=='construction'
budget=z['G11_W11_C4']
assert budget['correct']=={'available':[0,1],'debit':[8,3]}
assert budget['extra_child']=={'available':[0,0],'debit':[8,4]}
assert budget['duplicate_continuation']['stop']=={'cause':'work','kind':'allowance'}

x=r['LINKED_EXACT_5']
assert x['focus']==['sample','n0',1] and x['actual_commit']['debit']==[8,3]
assert x['time_alone_fixed']=={'debit':[8,3],'available':[0,0]}
assert x['sample_only_changed']['available']==[0,0] and x['sample_only_changed']['debit']!=[8,3]
assert x['difference']['additional_exact']['field'].startswith('/purchased/debit/')
y=r['B8_RECORDS_11']
assert y['focus']==['event','n1',1] and y['original_child_cut']['site']=='n2'
assert y['earlier_commit']['debit']==[1,0] and y['earlier_commit']['after']==[0,3]
assert y['linked_after_record_loss']=={'available':[0,3],'debit':[0,0]}
assert y['linked_after_wrong_rollback']=={'available':[1,3],'debit':[0,0]}
assert [i['site'] for i in y['records_without_child']]==['[entry]']
assert set(y['record_only_difference'])=={'private'} and set(y['ledger_only_difference'])=={'additional_exact'}
k=r['WRONG_KIND_7']; b=k['G15_W3_C1_baseline']; h=k['hold_only']; s=k['stage_only']; z=k['G15_extra_C_only']
assert b['before']==[0,0] and b['deficits']=={'W':3,'C':0}
assert set(h['phases'])-set(b['phases'])=={'FullHold'} and h['holds']==[[3,0]]
assert set(s['phases'])-set(b['phases'])=={'Stage'} and s['holds']==[]
assert h['after']==s['after']==b['after']==[0,0] and h['debit']==s['debit']==b['debit']==[0,0]
assert h['terminal']==s['terminal']==b['terminal']
assert z['work']==3 and z['quoted_construction']==1 and z['deficits']=={'W':0,'C':1}
p=r['B8_RECORDS_25_order_only']
assert p['same_all_captured_fields'] and p['not_source_equivalence']
assert p['record']['deficits']=={'W':8,'C':1} and p['record']['terminal']['cause']=='work'
p=r['B8_RECORDS_13_ordinal']; o=p['correct_stage']; n=p['wrong_stage']
assert o['site']==n['site']=='n4' and o['before']==n['before']==[4094,4] and o['after']==n['after']==[4091,2]
assert o['debit']==n['debit']==[3,2] and o['phases']==n['phases']
assert o['staged']['content']['choice']==n['staged']['content']['choice']=='order'
assert o['staged']['content']['payload']==n['staged']['content']['payload']
assert o['staged']['content']['ordinal']==1 and n['staged']['content']['ordinal'] in (0,2)
assert p['same_sample']=={'available':[4049,0],'debit':[40,2]} and set(p['difference'])=={'private'}
p=r['B8_RECORDS_31_host_commit']
assert p['correct_commit']['debit']==[68,7] and p['correct_commit']['after']==[4025,0]
assert p['sample']=={'available':[4025,0],'debit':[68,7]}
assert p['stop']['stop']=={'cause':'memory guard','kind':'physical'} and p['G32_negative_scope']
assert all(set(p[k])=={'private'} for k in ('record_only','result_only','settlement_only'))
assert set(p['sample_only'])=={'additional_exact'}
p=r['DIVMOD_29_work_refusal_split']; b=p['baseline']; h=p['hold_only']; s=p['stage_only']; d=p['size_only']
assert b['before']==[0,0] and b['work']==107 and b['cheap_size_evidence']['demand']==[7,7]
assert b['deficits']['W']==107 and b['deficits']['C']==7
for k,a,phase in [('hold',h,'WorkHold'),('stage',s,'Stage'),('size',d,'SizePass')]:
    assert set(a['phases'])-set(b['phases'])=={phase},k
    assert a['deficits']==b['deficits'] and a['terminal']==b['terminal'] and a['debit']==[0,0]
    assert a['cheap_size_evidence']==b['cheap_size_evidence'] and a['symbolic_deficit']==b['symbolic_deficit']
assert h['holds']==[[107,0]] and s['holds']==d['holds']==[]

print('128 real alternatives, 230 real clauses, seven source seals, 14 executable/frozen seals checked.')
print('915 canonical starts / 2126 labels rechecked against prior frozen roster; new map at cap.')
print('All eight exported repair blocks satisfy independent event-scoped arithmetic/observations.')
if (E/'FIXED.json').is_file():
    assert sha(E/'FIXED.json')==sha(old/'FIXED.json')
    M=load(E/'FIXED.json')
    assert len(M['cases'])==51 and all(len(z)==2 for z in M['cases'].values())
    print('102 baseline traces and projections byte-identical to prior author evidence.')
if (E/'MINIMAL.json').is_file() and (E/'MATRIX.json').is_file():
    m=load(E/'MATRIX.json'); mi=load(E/'MINIMAL.json')
    assert set(m['alternative_flags'])=={r['id'] for r in muts}
    assert set(m['clauses'])=={r['id'] for r in clauses}
    assert len(m['row_order'])==51 and all(len(x['codes'])==51 for x in m['clauses'].values())
    assert set(mi['certificates'])==set(m['alternative_flags'])
    fixed_survivors={k for k,v in m['alternative_flags'].items() if not set(v)&{'O','X','OX'}}
    rank_rows=readtsv(E/'FIXED-PUBLIC-SURVIVORS.tsv')
    assert len(rank_rows)==len(fixed_survivors)==58 and {r['alternative'] for r in rank_rows}==fixed_survivors
    p=sorted(k for k,v in mi['focal_certificates'].items() if v['result']=='separator')
    new={k.split('/')[0] for k in p if not any(code in ('O','X','OX') for row in m['clauses'][k.split('/')[0]]['codes'] for code in row)}
    from collections import Counter
    prior_mi=load(old/'MINIMAL.json')
    assert p==sorted(k for k,v in prior_mi['focal_certificates'].items() if v['result']=='separator')
    assert len(new)==7 and set(k.split('/')[0] for k in p)==new
    for k in p:
        assert all(mi['focal_certificates'][k][fld]==prior_mi['focal_certificates'][k][fld]
                   for fld in ('candidate_rank','observer_index','start','focus'))
    first_prefix=(80,314,414,537)
    checks=('ROLL_BACK_PRIOR_OPERAND','ALTER_SELECTED_COMMIT_DEBIT','ZERO_SELECTED_CHILD_CELL','HOST_DROP_SELECTED_SAMPLE')
    assert tuple(mi['certificates'][k]['candidate_rank'] for k in checks)==first_prefix
    for k,n in (('D23/SIZE_ON_UNPAID',60),('D23.hold/HOLD_ON_REFUSAL',60),('D23.stage/REFUSE_STAGE',60),
                ('K04.hold/HOLD_ON_REFUSAL',12),('K04/REFUSE_STAGE',12),('R14.d/CASE_STAGE_ORDINAL_ONLY',32)):
        v=mi['focal_certificates'][k]
        assert v['result']=='finite exhaustion' and v['premise_start_count']==v['private_start_differences']==n
    o=mi['focal_certificates']['R23.c/REVERSE_PAIR_TESTS_ONLY']
    assert (o['result'],o['premise_start_count'],o['private_start_differences'])==('finite exhaustion',531,0)
    c=load(E/'COUNTS.json')
    ds=Counter('O' if set(v)&{'O','OX'} else 'X' if 'X' in v else 'survive' for v in m['alternative_flags'].values())
    assert dict(ds)==c['fixed_partition']=={'O':48,'X':22,'survive':58}
    assert c['global_search']==dict(Counter(x['result'] for x in mi['certificates'].values()))
    assert c['focal_search']==dict(Counter(x['result'] for x in mi['focal_certificates'].values()))
    assert (c['r1_threshold_clause_competitor_pairs'],c['r1_new_public_rows'],c['r2_threshold_clause_competitor_pairs'],c['r2_new_public_rows'])==(7,6,7,7)
    print('global minima/exhaustions:',dict(Counter(x['result'] for x in mi['certificates'].values())))
    print('focal minima/exhaustions:',dict(Counter(x['result'] for x in mi['focal_certificates'].values())))
    print('fixed global public survivors:',len(fixed_survivors))
    print('threshold focal separating pairs / rows getting first-ever public notice:',len(p),len(new))
    print('rows already fixed-public among threshold focal pair rows:',sorted(set(k.split('/')[0] for k in p)-new))
