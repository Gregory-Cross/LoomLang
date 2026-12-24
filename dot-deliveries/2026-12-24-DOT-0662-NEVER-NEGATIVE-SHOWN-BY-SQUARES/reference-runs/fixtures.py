"""Construct mathematical examples; no evaluator outcomes used."""
from pathlib import Path
from collections import defaultdict
import json,hashlib,copy
from itertools import combinations
HERE=Path(__file__).parent
def raw(x):return json.dumps(x,separators=(',',':')).encode()
def term(e,c):return [list(e),[max(c,0),max(-c,0)]]
def poly(d):return [term(e,c) for e,c in sorted(d.items()) if c]
def ex(n,*vars):
 e=[0]*n
 for i in vars:e[i]+=1
 return tuple(e)
def identity(n,D,squares):
 out=defaultdict(int);keys=set()
 for w,q in squares:
  for x,c in q.items():
   for y,d in q.items():
    k=tuple(a+b for a,b in zip(x,y));keys.add(k);out[k]+=w*c*d
 return [n,D,poly(out),[[w,poly(q)] for w,q in squares],[list(k) for k in sorted(keys)]]
def variance(n,D):
 return identity(n,D,[(1,{ex(n,i):1,ex(n,j):-1}) for i,j in combinations(range(n),2)])
def cauchy(n):
 return identity(2*n,1,[(1,{ex(2*n,i,n+j):1,ex(2*n,j,n+i):-1}) for i,j in combinations(range(n),2)])
def make_start(t,data,name):
 pool=copy.deepcopy(t['pool']);by={}
 def decode(k):
  z=pool[k]
  if isinstance(z,int):return z
  if z[0]=='tuple':return tuple(decode(a) for a in z[1])
  return ('case',z[1],z[3],decode(z[4]))
 by={decode(k):k for k in pool}
 def nest(v):return tuple(map(nest,v)) if isinstance(v,list) else v
 def install(v):
  if v in by:return by[v]
  if isinstance(v,int):assert v>=0;node=v
  else:node=['tuple',[install(a) for a in v]]
  k='input'+str(len(pool));pool[k]=node;by[v]=k;return k
 root=install(nest(data)); h=hashlib.sha256(raw([t,data])).hexdigest()
 return {'batch':'sos662','start':name,'context':{'admission':'sos','admission_map':'sos-map','build':'E4-reference','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':h,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':10000000,'C':10000000},'declarations':t['declarations'],'program':t['program'],'selection':['main','entry',1],'builtin_pool':[]}
cases=[]
def record(name,x,y):cases.append({'name':name,'data':x,'expect':y})
m=variance(3,9);record('mean-three',m,True)
record('cauchy-three-pairs',cauchy(3),True)
record('five-var-variance',variance(5,25),True)
record('single-square',identity(1,1,[(1,{(1,):1,(0,):-1})]),True)
record('empty-zero',[2,1,[],[],[]],True)
for name,fn in [
 ('off-one',lambda x:x[2][0][1].__setitem__(0,x[2][0][1][0]+1)),
 ('missing-square',lambda x:x[3].pop()),
 ('row-disorder',lambda x:x[2].reverse()),
 ('zero-weight',lambda x:x[3][0].__setitem__(0,0)),
 ('key-missing',lambda x:x[4].pop()),
 ('key-disorder',lambda x:x[4].reverse()),
 ('weight-other',lambda x:x[3][0].__setitem__(0,2)),
 ('zero-denom',lambda x:x.__setitem__(1,0)),
 ('duplicate-key',lambda x:x[4].insert(0,x[4][0])),
 ('exp-arity',lambda x:x[2][0][0].pop())]:
 x=copy.deepcopy(m);fn(x);record(name,x,False)
if __name__=='__main__':
 t=json.loads((HERE/'program.json').read_text())
 (HERE/'FORECAST.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
 d=Path((HERE/'workpath').read_text().strip())/'starts';d.mkdir(exist_ok=True)
 for r in cases:(d/(r['name']+'.json')).write_bytes(raw(make_start(t,r['data'],r['name'])))
