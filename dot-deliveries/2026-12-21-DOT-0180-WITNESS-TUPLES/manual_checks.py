"""Small arithmetic independently checked against bound public stream bytes.

This checker does not import the desk evaluator, mutant runner, or normalizer.
It directly uses each written test's width/arity and the recorded site fields.
"""
from pathlib import Path
import json,sys

root=Path(sys.argv[1])/'compiler/m2/frozen/A1/addenda'

def lines(s,f,o):
    return [json.loads(l) for l in (root/s/'streams'/(f+'-'+o+'.jsonl')).read_bytes().splitlines()]

def last_event(xs):
    return next(v for v in reversed(xs) if v.get('kind')=='private-event')

# Width 2 of 2 and width 3 of 5, two written slots, one tuple header.
a=lines('E2-A2A','B4-G11','linked-exact')
t=last_event(a)
expected=[2+3+2+1,2+1]
assert expected==[8,3]
assert t['requested']==expected and t['committed_prefix_after']==4
assert t['settled']==[11-3-expected[0],3-expected[1]]
assert a[-1]['projection']['result']=='⟨2,5⟩'
assert a[-1]['projection']['selected_debit']==expected
assert t['fragments'][-2]['slots']==['v0','v1']

# A genuine work-affordable construction cut; tuple quote fixed from headers.
a=lines('E2-A2A','B4-G02','ordinary')
t=last_event(a); q=[2+2+2+1,3]
assert t['requested']==q and t['balances_before']==[10-3,2]
assert t['deficits']==[0,q[1]-2] and t['holds_reached']==[]
assert t['settled']==[7,2] and a[-1]['projection']['stop']=={'axis':'construction'}

# A2B's direct second-slot counterexample, separate from the first detector.
a=lines('E2-A2B','TI04','linked-exact');t=last_event(a)
assert t['requested']==[1+1+1,0] and t['committed_prefix_after']==4
assert [(f.get('route'),f.get('reference')) for f in t['fragments'] if f['phase']=='Stage']==[('in-range','v')]
assert a[-1]['projection']['result']==5
assert a[-1]['projection']['selected_debit']==[3,0]

# B11 G01/G02 distinguish paths even though ordinary content is none.
p=[lines('E2-A2B',f'B11-G0{i}','ordinary') for i in (1,2)]
assert p[0][-1]['projection']==p[1][-1]['projection']
routes=[next(f['route'] for f in last_event(a)['fragments'] if f['phase']=='Stage') for a in p]
assert routes==['in-range','out-of-range']

# Legal selected entry purchase versus another definition's structural entry.
a=lines('E2-A2B','ZEntry','linked-exact'); b=lines('E2-A2B','ZOtherEntry','linked-exact')
assert a[-1]['projection']['selected_debit']==[1,0] and a[-1]['projection']['available']==[1,0]
assert len(b)==1 and b[0]['report']['detail']=='structural-selection'
print(json.dumps({'independent_arithmetic_checks':6,
                  'names':['B4-G11','B4-G02','TI04','B11-G01/G02','ZEntry','ZOtherEntry'],
                  'result':'pass'},sort_keys=True))
