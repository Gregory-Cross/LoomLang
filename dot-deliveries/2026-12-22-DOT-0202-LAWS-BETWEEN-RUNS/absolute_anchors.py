"""Post-main paper controls for four uncovered mutations. Not part of frozen main ranking."""
from pairs import mk,e
from evaluator import run
import json
def doc(x,sites,extra=None):
    d=mk(0,0,common=True);d['pool']={'x':x,'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
    if extra:d['pool'].update(extra)
    d['admissions']={'h0':'x'};e(d)['sites']=sites;e(d)['root']='n0';d['selection']=['d','entry',1]
    return d
controls=[
(6,doc(2,{'n0':['tuple',['c']],'c':['case','a',0,'x'],'x':['local','d.p']}),{'paid':[9,4],'value':['tuple',['case','a',0,2]]}),
(7,doc(1,{'n0':['prim','add',['x','z']],'x':['local','d.p'],'z':['literal','z']},{'z':0}),{'paid':[27,1],'value':1}),
(8,doc(1,{'n0':['prim','sub',['x','z']],'x':['local','d.p'],'z':['literal','z']},{'z':0}),{'paid':[26,1],'value':1}),
(16,doc(1,{'n0':['tuple',['t','u']],'t':['tuple',['x']],'u':['tuple',['y']],'x':['local','d.p'],'y':['local','d.p']}),{'paid':[14,7],'value':['tuple',['tuple',1],['tuple',1]],'name':['formed',2]})
]
def observed(o,keys):
    v={'paid':o['paid'],'value':o['terminal'].get('value'),'name':o['terminal'].get('name')}
    return {k:v[k] for k in keys}
for mutation,d,expected in controls:
    good=observed(run(d),expected);bad=observed(run(d,mut=mutation),expected)
    assert good==expected and bad!=expected
    print(json.dumps({'mutation':mutation,'start':d,'expected':expected,'good':good,'mutated':bad},separators=(',',':')))
print('4/4 paper anchors separate four designated main-surviving model variants; 8 model runs')
