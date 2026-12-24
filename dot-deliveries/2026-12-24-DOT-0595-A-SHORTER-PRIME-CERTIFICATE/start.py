"""Exact E4 start for a Proth certificate [n,k,e,a]."""
import json,sys,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'program.json').read_text())
def raw(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def make_start(v,i,grant,program=None):
 t=copy.deepcopy(P if program is None else program);pool=t['pool']
 def add(x):
  for name,v in pool.items():
   if type(v)==type(x) and v==x:return name
  name='in'+str(len(pool));pool[name]=x;return name
 refs=[add(x) for x in v];root=add(['tuple',refs])
 return {'batch':'proth','start':i,'context':{'admission':'shelf','admission_map':'shelf-map','build':'shelf-build','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'proth','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':dict(zip(('W','C'),grant)),'declarations':t['declarations'],'program':t['program'],'selection':['check','entry',1],'builtin_pool':t['builtin_pool']}
if __name__=='__main__':
 x=json.loads(Path(sys.argv[1]).read_text());v=[x[k] for k in ('n','k','e','a')]
 sys.stdout.buffer.write(raw(make_start(v,'own',(10**12,10**10))))
