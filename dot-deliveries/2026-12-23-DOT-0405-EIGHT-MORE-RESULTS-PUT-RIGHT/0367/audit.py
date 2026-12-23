"""Recheck exact embedded source equivalence and all complete panel price ceilings."""
from checker import *
import math
O=OLD['program']['definitions'];D=PROGRAM['definitions'];expected=copy.deepcopy(O['main'])
for r in expected['sites'].values():
 if r[0]=='local':r[1]='snfcheck.'+r[1][5:]
assert D['snfcheck']==expected
assert all(D[k]==v for k,v in O.items() if k!='main')
S=sum(len(d['sites']) for d in D.values());F=len(D)
print('exact original definitions',len(O)-1,'plus renamed main',len(O), 'new definitions',F-len(O),'S',S,'F',F)
def digits(x):
 if type(x)==int:return bits(x)
 if type(x)==tuple:return max([1]+[digits(y) for y in x])
 if isinstance(x,Case):return digits(x.p)+1 # absolute signed magnitude may be payload+1
 raise TypeError(x)
rows=[]
for r in map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines()):
 if r['cohort']!='shape' or r['status']!='MODEL_RETURN':continue
 x=unpack(r['input']);N=max(1,x[0],len(x[1]),len(x[2]));b=digits(x);assert b<=2**N+bits(N+2)+2
 H=2*b+bits(N)+12;Ebound=500*(N+1)**3*(H+3)*(S+1)**(F+2);Wbound=30*(H+2)*Ebound;Cbound=(H+2)*Ebound
 assert r['W']<=Wbound and r['C']<=Cbound and r['E']<=Ebound
 rows.append(dict(key=r['key'],N=N,b=b,H=H,W=r['W'],C=r['C'],E=r['E'],Wbound=Wbound,Cbound=Cbound,Ebound=Ebound))
(P/'PRICE-CHECK.json').write_bytes(encode(rows));print('price bounds',len(rows))
