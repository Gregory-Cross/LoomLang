"""Healthy source-level exact cost model. No installed evaluator execution."""
import csv,hashlib,json,math,random,sys
from pathlib import Path
from collections import Counter
from program import D,Pool,save_programs
P=Path(__file__).resolve().parent
CAP=15_000_000
total=0
def beta(x): assert type(x)==int and x>=0;return max(1,x.bit_length())
def h(x):return beta(x) if type(x)==int else 1
class Model:
 def __init__(self,future=False):self.W=self.C=self.paid=self.let=self.analysis=0;self.rows=Counter();self.calls=Counter();self.future=future
 def pay(self,row,w,c):
  global total
  total+=1
  if total>CAP:raise RuntimeError('CAPPED')
  self.W+=w;self.C+=c;self.paid+=1;self.rows[row]+=1
 def enter(self,f,arg):
  self.pay('top.entry',1,0)
  return self.invoke(f,[arg])
 def invoke(self,f,values):
  self.calls[f]+=1
  names,body=D[f];assert len(names)==len(values)
  return self.eval(body,dict(zip(names,values)))
 def eval(self,e,env):
  t=e[0]
  if t=='local':self.pay('local.read',1,0);return env[e[1]]
  if t=='literal':self.pay('literal.read',1,0);return e[1]
  if t=='let':
   self.let+=1;v=self.eval(e[2],env);return self.eval(e[3],{**env,e[1]:v})
  if t=='call':
   a=[self.eval(x,env) for x in e[2]];self.pay('call.ordinary',1,0);return self.invoke(e[1],a)
  if t=='tuple':
   a=tuple(self.eval(x,env) for x in e[1]);n=len(a);self.pay('tuple.form',sum(map(h,a))+n+1,n+1);return a
  if t=='case':
   a=self.eval(e[3],env);self.pay('case.form',h(a)+2,2);return ('signed' if e[1]=='zsign' else e[1],e[2],a)
  if t=='case_of':
   a=self.eval(e[1],env);self.analysis+=1
   name='signed' if e[2]=='zsign' else e[2]
   if not isinstance(a,tuple) or len(a)!=3 or a[0]!=name:return ('none',)
   for j,n,b in e[3]:
    if j==a[1]:return self.eval(b,{**env,n:a[2]})
   raise AssertionError('coverage')
  if t=='get':
   a=self.eval(e[1],env);i=self.eval(e[2],env);assert isinstance(a,tuple) and 0<=i<len(a)
   self.pay('get.inside',2+beta(i),0);return a[i]
  if t=='prim':
   op=e[1];x=self.eval(e[2],env);y=self.eval(e[3],env)
   a,b=beta(x),beta(y);m=max(a,b);p=beta(2*(a+b+2))
   if op=='add':
    z=x+y;self.pay('add.natural',a+b+3*(m+1)+4*p,beta(z));return z
   if op=='sub':
    z=max(x-y,0);self.pay('sub.natural',a+b+a+4*p+2*(m+1),beta(z));return z
   if op=='compare':
    j=0 if x<y else 2 if x>y else 1
    self.pay('compare.same-width' if a==b else 'compare.different-width',a+b+4+4*p+(2*m if a==b else 0),2);return ('order',j,())
   assert self.future, op
   if op=='mul':
    z=x*y;self.pay('proposed.mul',a+b+(a+b)+8*p+2*(a*b+a+b),beta(z));return z
   if op=='divmod':
    assert y>0
    q,r=divmod(x,y);R=3+max(1,a-b+1)+min(a,b);T=8*p if a<b else b+1+8*p;g=2*R if a<b else 8*a*(b+1)+2*R
    self.pay('proposed.divmod',a+b+R+T+g,3+beta(q)+beta(r));return (q,r)
  raise AssertionError(e)
 def summary(self,loop):return [self.W,self.C,self.paid,self.calls[loop] if loop else 0]
def unpack(c):
 d,qa,qb,x,y=c
 def f(z):
  assert len(z)==3 and z[0]=='signed' and z[1] in (0,1) and type(z[2])==int and z[2]>=0
  assert z[1]==0 or z[2]>0
  return -z[2] if z[1] else z[2]
 return d,qa,qb,f(x),f(y)
def residual(a,b,c):
 d,qa,qb,x,y=unpack(c)
 return d==math.gcd(a,b) and d*qa==a and d*qb==b and x*a+y*b==d and (d>0 or (qa==qb==0 and a==b==0)) and (a==0 or b==0 or (abs(x)<=b//d and abs(y)<=a//d))
def compute(a,b,future):
 m=Model(future);f='produceFuture' if future else 'produce';c=m.enter(f,(a,b));assert residual(a,b,c),(a,b,c);return c,m
def verify(a,b,c,future):
 m=Model(future);result=m.enter('checkFuture' if future else 'check',(a,b,c));return result,m
def assert_eq(c,c2):assert c==c2
def doc(entry,arg,m,label):
 d=Pool().document(entry,arg,m.W,m.C,label)
 (P/(label+'.json')).write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
 return len(json.dumps(d).encode())
def row_small(a,b):
 c,s=compute(a,b,False);c2,f=compute(a,b,True)
 r,k=verify(a,b,c,False);assert r==1
 r2,k2=verify(a,b,c2,True);assert r2==1
 return [a,b,*unpack(c),*s.summary('subloop'),*k.summary(None),*f.summary('divisionloop'),*k2.summary(None),*unpack(c2)[3:]]
def main():
 global total
 save_programs()
 # Independent plain residuals and gcd oracle check every row.
 header=['a','b','d','qa','qb','x','y']+[p+'_'+s for p in ['sub','check','div','checkFuture'] for s in ['W','C','paid','loop_calls']]+['future_x','future_y']
 aggregates=Counter();rows=[]
 for a in range(61):
  for b in range(61):
   r=row_small(a,b);rows.append(r)
   aggregates['same_certificate' if r[5:7]==r[-2:] else 'different_certificate']+=1
   for p,i,j in [('e3',7,11),('future',15,19)]:
    w,c=r[i:i+2];ww,cc=r[j:j+2]
    aggregates[p+'_'+('cheaperW' if ww<w else 'equalW' if ww==w else 'dearerW')]+=1
    aggregates[p+'_'+('cheaperBoth' if ww<w and cc<c else 'fitsOneOrEqual')]+=1
    aggregates[p+'_producerW']+=w;aggregates[p+'_producerC']+=c
    aggregates[p+'_checkerW']+=ww;aggregates[p+'_checkerC']+=cc
 for i in range(0,len(rows),800):
  with (P/('SMALL-%02d.csv'%(i//800+1))).open('w',newline='') as o:
   wr=csv.writer(o);wr.writerow(header);wr.writerows(rows[i:i+800])
 rng=random.Random(2802026);big=[];ba=Counter()
 for i in range(50):
  x,y=rng.randint(1,200),rng.randint(1,200)
  a=(1<<(x-1))|rng.getrandbits(x-1);b=(1<<(y-1))|rng.getrandbits(y-1)
  cert,f=compute(a,b,True);r,k=verify(a,b,cert,True);assert r==1
  rr=dict(i=i,a=a,b=b,wa=beta(a),wb=beta(b),certificate=unpack(cert),producer=f.summary('divisionloop'),checker=k.summary(None))
  big.append(rr);ba['cheaperW' if k.W<f.W else 'equalW' if k.W==f.W else 'dearerW']+=1;ba['producerW']+=f.W;ba['checkerW']+=k.W;ba['producerC']+=f.C;ba['checkerC']+=k.C
 (P/'FUTURE.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in big))
 controls=[]
 # Changing sign on a nonzero term with nonzero original factor is a false witness.
 for j,(a,b) in enumerate((a,b) for a in range(2,8) for b in range(1,9)):
  c,_=compute(a,b,False);d,qa,qb,x,y=c
  # Pick a nonzero Bezout contribution to flip.
  if x[2]>0:
   xx=('signed',1-x[1],x[2]);cc=(d,qa,qb,xx,y)
  else:
   yy=('signed',1-y[1],y[2]);cc=(d,qa,qb,x,yy)
  for label,v in [('divisor',(d+1,qa,qb,x,y)),('factor',(d,qa+1,qb,x,y)),('sign',cc)]:
   r,m=verify(a,b,v,False);assert r==0,(label,a,b,v)
   controls.append(dict(a=a,b=b,kind=label,cert=v,answer=r,price=m.summary(None)))
 for a,b,c in [(0,0,(0,0,0,('signed',1,0),('signed',0,0))),(0,0,(1,0,0,('signed',0,0),('signed',0,0))),(0,1,(0,0,0,('signed',0,0),('signed',0,0))),(0,0,(0,1,0,('signed',0,0),('signed',0,0)))]:
  r,m=verify(a,b,c,False);assert r==0;controls.append(dict(a=a,b=b,kind='zero control',cert=c,answer=r,price=m.summary(None)))
 (P/'REFUSALS.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in controls))
 samples=[]
 for a,b in [(48,18),(13,8),(0,0),(0,12),(12,0),(1,1)]:
  c,s=compute(a,b,False);_,k=verify(a,b,c,False);c2,f=compute(a,b,True)
  _,k2=verify(a,b,c2,True)
  label=f'{a}-{b}'
  sizes={}
  sizes['produce']=doc('produce',(a,b),s,'START-SUB-'+label)
  sizes['check']=doc('check',(a,b,c),k,'START-CHECK-'+label)
  # Future start explicitly not E3: JSON is a proposed AST with the unbound
  # profile placeholder, never an actual E3 admission claim.
  if (a,b)==(48,18):
   dr=Pool().document('produceFuture',(a,b),f.W,f.C,'FUTURE-'+label);dr['context']['descriptors']['profile']='proposed-divmod-mul-extension'
   (P/'START-PROPOSED-FUTURE.json').write_text(json.dumps(dr,indent=2)+'\n')
  samples.append(dict(a=a,b=b,cert=unpack(c),sub=s.summary('subloop'),check=k.summary(None),future=f.summary('divisionloop'),checkFuture=k2.summary(None),sizes=sizes))
 (P/'SAMPLES.json').write_text(json.dumps(samples,indent=2)+'\n')
 output=dict(small=len(rows),large=len(big),false_controls=len(controls),total_paid=total,cap=CAP,small_aggregate=aggregates,big_aggregate=ba)
 (P/'RESULTS.json').write_text(json.dumps(output,indent=2)+'\n')
 print(json.dumps(output,indent=2))
if __name__=='__main__':main()
