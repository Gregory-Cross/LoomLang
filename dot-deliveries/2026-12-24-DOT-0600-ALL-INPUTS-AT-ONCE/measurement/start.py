"""E4 packed sorting start, independent recursive content installation."""
import json,copy
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'program.json').read_text())
def raw(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()
def make_start(v,i,grant,program=None):
 t=copy.deepcopy(P if program is None else program);pool=t['pool']
 def add(x):
  if type(x) is list:x=['tuple',[add(a) for a in x]]
  for name,v in pool.items():
   if type(v)==type(x) and v==x:return name
  name='in'+str(len(pool));pool[name]=x;return name
 root=add(v)
 return {'batch':'sorting','start':i,'context':{'admission':'shelf','admission_map':'shelf-map','build':'shelf-build','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'sorting','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':dict(zip(('W','C'),grant)),'declarations':t['declarations'],'program':t['program'],'selection':['check','entry',1],'builtin_pool':t['builtin_pool']}
