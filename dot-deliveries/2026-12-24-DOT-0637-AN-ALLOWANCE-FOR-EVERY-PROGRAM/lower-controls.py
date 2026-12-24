import json,pathlib
from formulas import *
D=pathlib.Path(__file__).parent
def M(x):
 if type(x)is int:return abs(x)
 if isinstance(x,list):return max(map(M,x),default=0)
 if isinstance(x,dict):return max(map(M,x.values()),default=0)
 return 0
out=[]
panel=json.loads((D/'PANEL.json').read_text());obs=json.loads((D/'MODEL.json').read_text())
for num in ('09','11'):
 x=next(r['data']for r in reversed(panel)if r['number']==num);q,e=x['question'],x['evidence'];n=q['n'];m=len(q['edges']);true=next(r['paid']for r in reversed(obs)if r['number']==num)
 if num=='09':
  p=len(e['path']);D0=bits(max(6,n+1,m+1,p+1,(p+3)*max(1,M(x))));rows=NINE['finite'];S=[1,n,m,p]
 else:
  h=len(e['faces']);R=sum(map(len,e['rotations']));F=sum(map(len,e['faces']));z=sum(i==r[0]for i,r in enumerate(e['forest']));D0=bits(8*max(5,n,m,h,R,F,M(x))+8);rows=ELEVEN;S=[1,n,m,h,R,F,z,z*n,z*m,z*h]
 for kind,b in [('constant count',bill(rows,[1]+[0]*(len(rows)-1),D0)),('one-bit width',bill(rows,S,1))]:
  out.append(dict(program=num,size=n,control=kind,amount=b,exact_paid=true,insufficient=any(a<b for a,b in zip(b,true))))
def colour_mod(n,k,mode):
 A=n*(n-1)//2;B=k*(k-1)//2;r=max(1,n);l=bits(max(n,5))
 if mode=='omit pairs':A=B=0
 if mode=='one-bit width':r=l=1
 p=bits(4*l+4);q=bits(4*r+4)
 counts=(115+105*n+42*k+66*A+33*B,5+5*n+k+5*A+3*B,4,31+21*n+9*k+9*A+5*B,n,4*n+2*k+2*A+B,2*n+3*A+B,n+3*A+B)
 tariffs=((1,0),(2+l,0),(1+l,l),(4*l+4+4*p,2),(4*r+4+4*q,2),(5*l+4*p+2,l),(3*r+2*l+4*bits(2*(r+2)),r),(r+4+4*bits(2*(r+3)),1))
 return [sum(n*q[i]for n,q in zip(counts,tariffs))for i in (0,1)]
for kind in ('omit pairs','one-bit width'):
 true=[52605,3898];b=colour_mod(12,3,kind)
 out.append(dict(program='20',size=12,control=kind,amount=b,exact_paid=true,insufficient=any(a<b for a,b in zip(b,true))))
print(json.dumps(out,indent=2))
