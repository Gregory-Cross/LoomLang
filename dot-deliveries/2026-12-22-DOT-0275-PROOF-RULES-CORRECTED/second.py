"""Independent ledger inspection; do not import the producing model."""
from pathlib import Path
from fractions import Fraction
import json
p=Path(__file__).resolve().parent
R=json.loads((p/'CONTROLS.json').read_text())
# Independently hand-derive small exact selected invoice and result for each row.
# p=bits(2*(a+b+2)): a=b=1 ->4, (1,2)->4, (2,2)->4.
# Add 1+1 width2 W=1+1+6+16=24; Sub 2-3 a=b=2 W=2+2+2+16+6=28.
# Compare unequal 0,2 -> 1+2+4+16=23; equal widths 2,3 -> 2+2+4+16+4=28.
expected={
'top.entry':(1,0),'literal.read':(1,0),'local.read':(1,0),'call.ordinary':(1,0),
'tuple.form':(1,1),'case.form':(4,2),'add.natural':(24,2),'add.wrong-kind':(3,0),
'sub.natural':(28,1),'sub.wrong-kind':(3,0),
'compare.different-width':(23,2),'compare.same-width':(28,2),'compare.wrong-kind':(3,0),
'get.inside':(3,0),'get.outside':(3,0),'get.wrong-kind':(3,0),
'length.tuple':(2,1),'length.wrong-kind':(2,0)}
assert len(R)==len(expected)
for r in R:
    w,c=expected.pop(r['row'])
    assert r['price']==[w,c]
    for tag,e in r['cases'].items():
        if 'grant' not in e:
            assert tag=='C' and c==0
            continue
        g=e['grant'];paid=e['event_debit'];rem=e['remaining'];phase=e['phases']
        assert all(x>=0 for x in g+paid+rem)
        assert all(g[i]==paid[i]+rem[i] for i in (0,1))
        if tag in ('F','scheduled-commit'):
            assert paid==[w,c]
            assert phase.index('FullHold')<phase.index('Stage')<phase.index('Commit')
        else: assert paid==[0,0] and 'Commit' not in phase
        if tag=='F':assert e['ordinary_result']==r['selected_value']
        elif tag.startswith('scheduled'):assert e['ordinary_result'] is None
    total=r['full_run']['F']['grant']
    assert total[0]==w+r['prefix_work']+(1 if r['row'] in ('top.entry','call.ordinary') else 0) and total[1]==c
    assert r['full_run']['W']['grant']==[total[0]-1,c]
    if c: assert r['full_run']['C']['grant']==[total[0],c-1]
assert not expected
print('Independent 18 hand invoice rows, all balances, full-run grants and phase settlement: PASS')
# Two small program cost separator calculations without importing model.
S=json.loads((p/'PROGRAM-SAMPLES.json').read_text())
assert all(r['max_price']==[3,0] and r['reverse_price']==[6,0] for r in S if not r['xs'])
assert all(r['max_price']==[18,2] and r['reverse_price']==[29,5] for r in S if r['xs']==[0])
print('Independent empty/singleton price checks: PASS')
# Source quote anchors: exact substrings of the bound lines.
b=p.parent/'inputs'; e=b/'docs/spec/evaluator'
quotes=[
('ADD',11,'reserve the full pair and stage privately'),
('SUB',26,'stage the natural privately, and atomically commit'),
('COMPARE',23,'obtain the order witness under it, stage the case and Commit.'),
('TUPLE',45,'stage header and slots in position order → Commit'),
('CASE',47,'stage case header and payload slot → Commit'),
('GET',104,'position check → stage the admitted none → Commit'),
('GET',105,"position check → stage the field slot's reference → Commit"),
('LENGTH',85,'stage the natural → Commit'),
('CALL',11,'stage the ordered vector of bindings and atomically commit'),
('CALL',43,'stage entry binding → Commit'),
('CALL',44,'stage pooled reference → Commit'),
('CALL',45,'stage resolved binding’s reference → Commit'),
('LET',3,'evaluates the initializer, binds its value, and evaluates the body from the remaining balance'),
('ANALYSIS',15,'Neither a branch nor the else runs.'),
('MATCH',3,'least written rule index whose whole head matches'),
('UNMATCHED',5,'an affordable ready unmatched call pays its one ordinary work unit before rules are tried.'),
('UNMATCHED',11,'Propagate the failure without changing the failing definition, payload or held values.'),
('CALL',13,'Equal argument values or repeated target definitions supply no permission to skip a pending call.'),
('RESULT',5,'For an ordinary evaluator helper without a map the result check is outside this trial.')]
for file,line,s in quotes:
    assert s in (e/(file+'.md')).read_text().splitlines()[line-1],(file,line,s)
print(len(quotes),'decisive exact source anchors independently verified')
