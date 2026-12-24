import json,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'program.json').read_text())
T=json.loads((HERE/'trial.json').read_text())
def raw(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def make_start(n,ident,grant,program=P):
 d=copy.deepcopy(program);pool=d['pool']
 def install(x):
  if type(x) is list:x=['tuple',[install(a) for a in x]]
  for k,v in pool.items():
   if type(x)==type(v) and x==v:return k
  k='in'+str(len(pool));pool[k]=x;return k
 root=install(n)
 return {'batch':'primes','start':ident,'context':{'admission':'shelf','admission_map':'shelf-map','build':'shelf-build','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'primes','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':dict(zip(('W','C'),grant)),'declarations':d['declarations'],'program':d['program'],'selection':['check','entry',1],'builtin_pool':d['builtin_pool']}
