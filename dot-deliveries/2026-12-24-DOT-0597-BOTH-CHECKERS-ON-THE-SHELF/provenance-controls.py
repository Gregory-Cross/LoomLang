import json,copy
from source_plan import build
from provenance import verify
from plan_walk import certify

def mk(variant):
 base={'batch':'plan','start':variant,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'one':1,'two':2},'admissions':{'h':'one'},'offered':['h'],'grant':{'W':1000,'C':100},'declarations':[],'selection':['d','entry',1],'builtin_pool':[]}
 def fn(p,r,s):return dict(parameters=p,root=r,sites=s)
 if variant=='ordered':
  defs={'d':fn(['p'],'r',{'r':['tuple',['a','b']],'a':['literal','one'],'b':['literal','two']})}
 elif variant=='binder':
  defs={'d':fn(['p'],'r',{'r':['call','f',['a','b']],'a':['local','d.p'],'b':['local','d.p']}),'f':fn(['a','b'],'r',{'r':['tuple',['a','b']],'a':['local','f.a'],'b':['local','f.b']})}
 else:
  defs={'d':fn(['p'],'r',{'r':['tuple',['a','b']],'a':['prim','add',['a1','a2']],'b':['prim','add',['b1','b2']],'a1':['literal','one'],'a2':['literal','one'],'b1':['literal','one'],'b2':['literal','one']})}
 base['program']={'entry':'d','definitions':defs};return base
for v in ('ordered','binder','equal-origin'):
 doc=mk(v);p=build(doc);verify(doc,p);mut=copy.deepcopy(p);rows=mut['rows']
 if v=='binder':
  x=next(r for r in rows if r['op']=='LOCAL' and r['definition']=='f' and r['occ']=='a');x['binding']=1
 else:
  root=mut['roots']['d'];a,b=rows[root]['children'];rows[root]['children']=[b,a];rows[a]['position']=2;rows[b]['position']=1
 try:verify(doc,mut);ok=False
 except Exception:ok=True
 try:certify(mut);old=True
 except Exception:old=False
 print(json.dumps(dict(case=v,healthy=True,refused=ok,standalone_walk_accepted=old)))
