"""Separate compositional desk recurrence for value and price; no import of model evaluator."""
import json,pathlib
P=pathlib.Path(__file__).parent
def B(x):return max(1,x.bit_length())
def H(x):return B(x) if type(x)==int else 1
def go(defs,e,env):
 def a(x):return go(defs,x,env)
 def plus(v,parts,w=0,c=0,events=0):return v,(sum(p[1][0] for p in parts)+w,sum(p[1][1] for p in parts)+c,sum(p[1][2] for p in parts)+events)
 k=e[0]
 if k=='var':return env[e[1]],(1,0,1)
 if k=='lit':return tuple(e[1]) if type(e[1])==list else e[1],(1,0,1)
 if k=='let':
  x=a(e[2]);y=go(defs,e[3],dict(env,**{e[1]:x[0]}));return plus(y[0],[x,y])
 if k=='call':
  xs=[a(z) for z in e[2:]];d=defs[e[1]];y=go(defs,d['body'],dict(zip(d['params'],(z[0] for z in xs))));return plus(y[0],xs+[y],1,0,1)
 if k=='choose':
  x=a(e[1]);j=x[0][1];b=next((t for j0,t in e[3] if j==j0),e[4]);y=a(b);return plus(y[0],[x,y])
 if k=='tuple':
  xs=[a(z) for z in e[1:]];j=len(xs);return plus(tuple(z[0] for z in xs),xs,sum(H(z[0]) for z in xs)+j+1,j+1,1)
 if k=='length':
  x=a(e[1]);j=len(x[0]);return plus(j,[x],1+B(j),B(j),1)
 if k=='get':
  x,y=a(e[1]),a(e[2]);return plus(x[0][y[0]],[x,y],2+B(y[0]),0,1)
 if k in ('add','sub','compare'):
  x,y=a(e[1]),a(e[2]);u,v=x[0],y[0];aa,bb=B(u),B(v);m=max(aa,bb);p=B(2*(aa+bb+2))
  if k=='compare':return plus(('order',0 if u<v else 1 if u==v else 2),[x,y],aa+bb+4+4*p+(2*m if aa==bb else 0),2,1)
  z=u+v if k=='add' else max(0,u-v);w=aa+bb+(m+1 if k=='add' else aa)+4*p+2*(m+1);return plus(z,[x,y],w,B(z),1)
 if k=='unified':
  _,mode,sched,ne,seed,body=e;x=a(ne);n=x[0];parts=[x];v=None;row=[]
  if seed is not None:y=a(seed);parts.append(y);v=y[0]
  w=c=E=0
  if mode=='row':
   w,c,E=(1,1,1) if sched=='I' else (B(n)+n+2,n+1,2)
  for j in range(n):
   w+=1+B(j);c+=B(j);E+=1
   q=go(defs,body,dict(env,**{'i':j,**({'carry':v} if seed is not None else {})}));parts.append(q);v=q[0]
   if mode=='row':row.append(v);w+=H(v)+(sched=='I');c+=int(sched=='I');E+=1
  return plus(tuple(row) if mode=='row' else v,parts,w,c,E)
 raise ValueError(e)
def pack(x):return tuple(pack(a) for a in x) if type(x)==list else x
def unpack_chain(v):
 a=[]
 while v: a.append(v[0]);v=v[1]
 return tuple(a)
for p in sorted((P/'programs').glob('*.json')):
 d=json.loads(p.read_text());v,(w,c,e)=go(d['definitions'],d['definitions']['main']['body'],{'x':pack(d['input'])});t=d['task'];v=unpack_chain(v) if d['mode']=='E3' and t in ('squares','prefix','sieve','binomial') else v
 assert v==pack(d['expected']),(p,v,d['expected'])
 print(json.dumps(dict(task=t,mode=d['mode'],result=v,W=w+1,C=c,E=e+1)))
