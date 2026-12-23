"""Exact AST counter variants, synthetic seeded-boundary controls."""
from run import P,module,mutants,read_docs
import json,copy,hashlib
base=json.loads(next(b for g,n,b,_ in read_docs()if n=='hold-entry'))
base['context']['schedule']='no-external-interruption';base['grant']={'W':1000000,'C':1000000};base['selection']=['d','r',1]
def run(m,attr,bits):
 d=copy.deepcopy(base);f=d['program']['definitions']['d']
 if attr=='act':
  f['sites']={'a':['local','d.p'],'r':['call','f',['a']]};d['program']['definitions']['f']={'parameters':['p'],'root':'r','sites':{'r':['local','f.p']}}
 elif attr=='form':f['sites']={'r':['let','a','b'],'a':['tuple',[]],'b':['tuple',[]]}
 r=m.Run(d,'ordinary');setattr(r,attr,(1<<bits)-1)
 b={'binder':'d.p','bound_by_commit':1,'reference':r.input.r}
 r.eval('d','r',1,{'d.p':(r.input,b)})
 return r.lines,getattr(r,attr)
m=module(compile(mutants.SRC,'model-mutant','exec'))
for i,attr,bits in [('A048','act',8),('A049','act',16),('A052','form',8),('A053','form',16),('A303','n',8),('A304','n',16)]:
 a,n=run(m,attr,bits);z,k=run(module(mutants.mutation(int(i[1:]))),attr,bits)
 assert (a,n)!=(z,k)
 print(json.dumps(dict(id=i,field=attr,bits=bits,expected_counter=n,mutated_counter=k,record_difference=a!=z,synthetic=True,reference='NOT RUN')))
