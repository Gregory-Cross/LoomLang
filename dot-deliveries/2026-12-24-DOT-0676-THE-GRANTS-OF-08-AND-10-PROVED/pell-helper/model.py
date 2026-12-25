"""Independent mathematical evaluation and exact arithmetic tariff forecast for fixed valid Pell witnesses.
The source is the exact bound E4 graph. It does not execute or alter an evaluator,
and does not implement grant refusal or failure experiments.
"""
import json,sys,hashlib,math,statistics
from pathlib import Path
P=Path(__file__).parent
B=Path(sys.argv[1]).read_bytes();assert hashlib.sha256(B).hexdigest()=='da406d607507a13d4b9e64f1aa8c6893639bc994e7dbc2513553a175229b6565'
src=json.loads(B)
def bits(x):return max(1,x.bit_length())
def h(v):return bits(v) if type(v)is int else 1
def tag(c,j,p=()):return ('case',c,j,p)
none=tag('option',0)
def iscase(v):return type(v)is tuple and len(v)==4 and v[0]=='case'
def is_tuple(v):return type(v)is tuple and not iscase(v)
class Model:
 def __init__(self):self.paid=[1,0];self.n=1;self.width=1;self.pool={}
 def tick(self,w,c,*vs):
  self.paid[0]+=w;self.paid[1]+=c;self.n+=1
  for v in vs:
   if type(v)is int:self.width=max(self.width,bits(v))
 def literal(self,k):
  if k in self.pool:return self.pool[k]
  x=src['pool'][k]
  if type(x)is int:v=x
  elif x[0]=='tuple':v=tuple(self.literal(z)for z in x[1])
  elif x[0]=='case':v=tag(x[1],x[3],self.literal(x[4]))
  else:raise ValueError('unsupported initial form')
  self.pool[k]=v;return v
 def op(self,op,x,y):
  if type(x)is not int or type(y)is not int:
   assert op=='compare' # normal entered typed validation of the supplied period tuple
   self.tick(h(x)+h(y)+1,0,x,y);return none
  a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
  if op=='add':r=x+y;w=a+b+3*(m+1)+4*p;c=bits(r)
  elif op=='sub':r=max(0,x-y);w=a+b+a+2*(m+1)+4*p;c=bits(r)
  elif op=='compare':r=tag('order',int(x>=y)+int(x>y));w=a+b+4+4*p+(2*m if a==b else 0);c=2
  elif op=='mul':r=x*y;w=a*b+5*(a+b)+8*p;c=bits(r)
  else:raise ValueError('unknown operation')
  self.tick(w,c,x,y,r);return r
 def fits(self,p,v,env):
  if p[0]=='var':env[p[1]]=v;return True
  if not iscase(v) or (v[1],v[2])!=(p[1],p[2]):return False
  return self.fits(p[3][0],v[3],env) if p[3] else v[3]==()
 def call(self,d,args):
  f=src['program']['definitions'][d]
  if 'root'in f:return self.eval(d,f['root'],{d+'.'+p:x for p,x in zip(f['parameters'],args)})
  for i,r in enumerate(f['rules']):
   env={}
   if all(self.fits(p,v,env) for p,v in zip(r['patterns'],args)):
    return self.eval(d,r['body'],{d+'.r'+str(i)+'.'+p:v for p,v in env.items()})
  raise ValueError('not a healthy selected rule')
 def eval(self,d,s,env):
  a=src['program']['definitions'][d]['sites'][s];op=a[0];E=lambda x:self.eval(d,x,env)
  if op=='local':r=env[a[1]];self.tick(1,0,r);return r
  if op=='literal':r=self.literal(a[1]);self.tick(1,0,r);return r
  if op=='let':r=E(a[1]);return self.eval(d,a[2],dict(env,**{d+'.'+s:r}))
  if op=='call':
   args=[E(x)for x in a[2]];self.tick(1,0,*args);return self.call(a[1],args)
  if op=='prim':return self.op(a[1],E(a[2][0]),E(a[2][1]))
  if op=='case_of':
   v=E(a[1])
   if not iscase(v) or v[1]!=a[2]:return none
   for i,(j,z)in enumerate(a[3]):
    if j==v[2]:return self.eval(d,z,dict(env,**{d+'.'+s+'.b'+str(i):v[3]}))
   return E(a[4]) if a[4]is not None else none
  if op=='case':
   v=E(a[3]);self.tick(h(v)+2,2,v);return tag(a[1],a[2],v)
  if op=='tuple':
   v=tuple(E(x)for x in a[1]);self.tick(sum(map(h,v))+len(v)+1,len(v)+1,*v);return v
  if op=='length':
   v=E(a[1]);assert is_tuple(v);r=len(v);self.tick(1+bits(r),bits(r),r);return r
  if op=='get':
   v=E(a[1]);i=E(a[2]);assert is_tuple(v) and 0<=i<len(v);r=v[i];self.tick(2+bits(i),0,i,r);return r
  raise ValueError(op)
def data(d):
 a0=math.isqrt(d);assert a0*a0!=d;m=0;z=1;a=a0;rows=[]
 while True:
  m=z*a-m;z=(d-m*m)//z;a=(a0+m)//z;rows.append((m,z,a))
  if (m,z,a)==(a0,1,2*a0):break
  assert len(rows)<10000
 p2,p1,q2,q1=0,1,1,0
 for a in [a0]+[r[2]for r in rows[:-1]]:
  p2,p1=p1,a*p1+p2;q2,q1=q1,a*q1+q2
 x,y=(p1,q1) if len(rows)%2==0 else (2*p1*p1+1,2*p1*q1)
 assert x*x-d*y*y==1
 return d,x,y,0,a0,tuple(rows)
main=(97,2,2,19,6,2,1);loop=(110,7,10,19,4,1,1);finish=(40,4,3,7,0,0,1)
def body_bill(H,count):
 p=bits(4*H+4);W=(1,H*H+10*H+8*p,5*H+4*p+3,4*H+4*p+4,H+2,H+1,H+2);C=(0,2*H,H+1,2,0,H,2)
 return [sum(x*y for x,y in zip(count,W)),sum(x*y for x,y in zip(count,C))]
def budget(H,L):
 return [int(i==0)+body_bill(H,main)[i]+L*body_bill(H,loop)[i]+body_bill(H,finish)[i] for i in (0,1)]
def local_budget(t,B0):
 d,x,y,mode,a0,rows=t; base=max([3,bits(d),bits(a0),bits(len(rows)),*[bits(v)for r in rows for v in r]])
 p2,p1,q2,q1=0,1,1,0;local=[]
 for a in [a0]+[r[2]for r in rows[:-1]]:
  p2,p1=p1,a*p1+p2;q2,q1=q1,a*q1+q2
  local.append(max(base,bits(p1),bits(q1))+2)
 return [int(i==0)+body_bill(B0+2,main)[i]+sum(body_bill(v,loop)[i]for v in local)+body_bill(B0+2,finish)[i]for i in (0,1)]
out=[]
for d in json.load(open(P/'PANEL-FREEZE.json'))['healthy_radicands']:
 t=data(d);L=len(t[5]);B0=max([3,bits(L),*[bits(x)for x in t[:5]],*[bits(x)for r in t[5]for x in r]])
 H=2*B0+4;m=Model();r=m.call(src['program']['entry'],[t]);assert r==tag('pell',0)
 if d==2:assert m.paid==[2355,140] # Bound Prices.lean gives this positive paper answer
 cap=budget(H,L);tight=local_budget(t,B0);assert all(x<=y for x,y in zip(m.paid,cap)) and all(x<=y for x,y in zip(m.paid,tight))
 out.append({'d':d,'input':t,'period_rows':L,'input_width_cap':B0,'proposed_operand_width_cap':H,'observed_model_max_width':m.width,'result':'pell.0(⟨⟩)','model_paid':m.paid,'conditional_budget':cap,'factor':[round(cap[i]/m.paid[i],3)for i in range(2)],'charged_event_count':m.n,'local_conditional_budget':tight,'local_factor':[round(tight[i]/m.paid[i],3)for i in range(2)]})
 print(out[-1])
(P/'MODEL-RESULTS.json').write_text(json.dumps(out,indent=2)+'\n')
