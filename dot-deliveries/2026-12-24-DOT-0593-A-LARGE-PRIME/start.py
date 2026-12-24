"""Encode exact shelf 08 E4 finite content, grant from proved structural bound."""
from pathlib import Path
import copy,json,sys
import old_bound as B
HERE=Path(__file__).resolve().parent
P=json.loads((HERE/'program.json').read_text())
def value(n,c):
 def tree(p):
  if p=={'leaf':True}:return ('case','pcert',2,0,())
  return ('case','pcert',2,1,(p['g'],tuple((r['q'],r['k'],r['t'],tree(r['proof'])) for r in p['factors'])))
 return (n,('case','claim',3,0,tree(c)))
def pooler(p):
 def read(k):
  v=p[k]
  if type(v)==int:return v
  if v[0]=='tuple':return tuple(read(x) for x in v[1])
  return ('case',v[1],v[2],v[3],read(v[4]))
 idx={read(k):k for k in p}
 def add(v):
  if v in idx:return idx[v]
  if type(v)==int:node=v
  elif v and v[0]=='case':node=['case',*v[1:4],add(v[4])]
  else:node=['tuple',[add(x) for x in v]]
  k='b'+str(len(p));assert k not in p;p[k]=node;idx[v]=k;return k
 return add
def make_start(v,i):
 t=copy.deepcopy(P);root=pooler(t['pool'])(v);grant=B.bound(v)
 return {'batch':'prime','start':i,'context':{'admission':'shelf','admission_map':'shelf-map','build':'shelf-build','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'prime-panel','schedule':'no-external-interruption','scope':'serial-root'},'pool':t['pool'],'admissions':{'input':root},'offered':['input'],'grant':dict(zip(('W','C'),grant)),'declarations':t['declarations'],'program':t['program'],'selection':[t['program']['entry'],'entry',1],'builtin_pool':t['builtin_pool']}
def raw(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
if __name__=='__main__':
 row=json.loads(Path(sys.argv[1]).read_text());sys.stdout.buffer.write(raw(make_start(value(row['n'],row['proof']),sys.argv[2] if len(sys.argv)>2 else 'own')))
