"""After source recheck: normalized desk refusal fields, independently fixed expectations."""
import json
from evaluator import run
from pairs import mk,e
def doc(x,y,op,W,C):
    d=mk(0,0,common=True)
    d['pool']={'x':x,'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
    lab='x' if x==y else 'y'
    if lab=='y':d['pool'][lab]=y
    d['admissions']={'h0':'x'};d['selection']=['d','entry',1]
    e(d)['sites']={'n0':['prim',op,['l','r']],'l':['local','d.p'],'r':['literal',lab]}
    d['grant']={'W':W,'C':C}
    return d
# All W-short grants leave exactly one work unit short after entry/read/read.
# E3 53 / ADD9 / SUB24,37 predicted values manually derived from fixed widths;
# no observed model result determines these expectations.
# (x,y,op,w,C,S,D,status,c-known,deficit-known)
controls=[
 (0,1,'add',24,0,[1,2],[1,2],'short',None,None),
 (1,1,'add',24,1,[1,2],[0,1],'undetermined',None,None),
 (1,1,'add',24,2,[1,2],[0],'sufficient',None,0),
 (2,3,'add',29,2,[3],[1],'short',3,1),
 (2,4,'sub',31,0,[1],[1],'short',1,1),
 (2,3,'sub',28,0,[1],[1],'short',1,1),
 (4,7,'sub',33,1,[1,2],[0,1],'undetermined',None,None),
 (7,3,'sub',32,1,[1,2,3],[0,1,2],'undetermined',None,None),
 (8,3,'sub',40,2,[3,4],[1,2],'short',None,None),
 (8,3,'sub',40,4,[3,4],[0],'sufficient',None,0),
]
def emit(name,d,wanted):
    r=run(d);t=r['terminal']
    checked={k:t[k] for k in wanted}
    assert checked==wanted,(name,checked,wanted)
    assert t['event_debit']==[0,0] and t['site']==['d','n0',1]
    print(json.dumps({'case':name,'start':d,'expected':wanted,'observed':checked},separators=(',',':')))
    return t
for i,(x,y,op,w,c,S,D,status,known,deficit) in enumerate(controls,1):
    d=doc(x,y,op,w+2,c)
    expected={'kind':'cut','axis':'W','pre_attempt':[w-1,c],'requested_work':w,'work_deficit':1,'requested_construction':known,'possible_C_widths':S,'possible_C_deficits':D,'construction_deficit':deficit,'construction_status':status,'construction_lower_deficit':D[0]}
    t=emit('A'+str(i).zfill(2),d,expected)
    b=t['symbolic_deficit'];assert b['operation']==op and b['site']==['d','n0',1] and b['effective_C']==c and b['row']==op+'.natural' and len(b['arguments'])==2
    # 0 has canonical logical name, repeats share the same model name twice.
    wanted_ref=lambda v,k:['canonical','natural-zero'] if v==0 else ['pool',k]
    assert b['arguments']==[wanted_ref(x,'x'),wanted_ref(y,'x' if x==y else 'y')]
# E3 53 construction shortage with work funded retains measured c.
d=doc(1,1,'add',27,1)
emit('A11',d,{'kind':'cut','axis':'C','phase':'sized','pre_attempt':[24,1],'requested_work':24,'work_deficit':0,'requested_construction':2,'construction_deficit':1})
# E3 47,51 and TUPLE 11 paired known checks, both deficits.
d=doc(1,1,'add',7,1);e(d)['sites']={'n0':['tuple',['l','r']],'l':['local','d.p'],'r':['local','d.p']}
emit('A12',d,{'kind':'cut','axis':'W','pre_attempt':[4,1],'requested_work':5,'work_deficit':1,'requested_construction':3,'construction_deficit':2})
# Get natural/natural wrong kind: contribution 1+2+1; zero construction; no numeric result/physical-read claim.
d=doc(1,2,'add',6,0);e(d)['sites']['n0']=['get','l','r']
emit('A13',d,{'kind':'cut','axis':'W','pre_attempt':[3,0],'requested_work':4,'work_deficit':1,'requested_construction':0,'construction_deficit':0})
print('13/13 normalized refusal evidence paper predictions matched; no physical reads or native capture')
