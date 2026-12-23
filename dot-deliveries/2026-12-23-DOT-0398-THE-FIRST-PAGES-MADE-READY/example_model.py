"""Independent bounded value/price model on supplied example graphs. Not current native reference/canonical traces."""
from dataclasses import dataclass
from pathlib import Path
import json,copy,sys
sys.setrecursionlimit(10000)
P=Path(__file__).parent
@dataclass(frozen=True)
class Case:
 ch:str
 j:int
 p:object
NONE=Case('option',0,())
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x)==int else 1
def show(x):
 if type(x)==int:return x
 def s(v):
  if type(v)==int:return str(v)
  if isinstance(v,Case):return f'{v.ch}.{v.j}({s(v.p)})'
  return '⟨'+','.join(map(s,v))+'⟩'
 return s(x)
class Cut(Exception):pass
class Fail(Exception):pass
class Cap(Exception):pass
class M:
 def __init__(self,d):
  self.d=d;self.defs=d['program']['definitions'];self.pool={};self.w=self.c=self.e=0;self.form=0;self.last=None;self.formed=[];self.grant=[d['grant']['W'],d['grant']['C']];self.vis={};self.schedule=d['context']['schedule']
 def val(self,k):
  if k in self.pool:return self.pool[k]
  x=self.d['pool'][k]
  if type(x)!=int:
   if x[0]=='tuple':x=tuple(self.val(t) for t in x[1])
   else:x=Case(x[1],x[3],self.val(x[4]))
  self.pool[k]=x;return x
 def pay(self,n,s,k,w,c,formed=False,poss=None):
  site=n+'.'+s;v=self.vis.get(site,0)+1;self.vis[site]=v;self.last={'site':site,'visit':v,'event':k,'requested':[w,c]}
  schedule=self.schedule;match=type(schedule)==dict and schedule['selection']==[n,s,v]
  if match and schedule['after']=='before-quote':self.last.update(requested=None,host=schedule['cause']);raise Cut()
  if self.e>=100000:raise Cap()
  a,b=self.grant[0]-self.w,self.grant[1]-self.c
  if a<w:
   q=[w,c];df=[w-a,max(0,c-b) if c is not None else None]
   if poss is not None:
    lo,hi=min(poss),max(poss);q[1]=lo if lo==hi else None;d1,d2=max(0,lo-b),max(0,hi-b);df[1]=d1 if d1==d2 else None
   self.last.update(requested=q,deficits=df,axis='work');raise Cut()
  if b<c:self.last.update(deficits=[0,c-b],axis='construction');raise Cut()
  if match and schedule['after']=='hold':self.last.update(host=schedule['cause']);raise Cut()
  self.w+=w;self.c+=c;self.e+=1
  if formed:
   self.form+=1;self.last['ref']=['formed',self.form];self.formed.append((site,v,self.form))
  if match and schedule['after']=='commit':self.last.update(host=schedule['cause']);raise Cut()
 def call(self,n,args):
  d=self.defs[n]
  if 'root'in d:return self.ev(n,d,d['root'],dict(zip((n+'.'+p for p in d['parameters']),args,strict=True)))
  def mat(p,x,b,i):
   if p[0]=='var':b[n+'.r'+str(i)+'.'+p[1]]=x;return True
   return isinstance(x,Case) and x.ch==p[1] and x.j==p[2] and (mat(p[3][0],x.p,b,i) if p[3] else x.p==())
  for i,r in enumerate(d['rules']):
   b={}
   if all(mat(p,x,b,i) for p,x in zip(r['patterns'],args,strict=True)):return self.ev(n,d,r['body'],b)
  raise Fail(n,args)
 def ev(self,n,d,s,b):
  v=d['sites'][s];k=v[0];get=lambda t:self.ev(n,d,t,b);pay=lambda w,c,form=False,poss=None:self.pay(n,s,k,w,c,form,poss)
  if k=='local':pay(1,0);return b[v[1]]
  if k=='literal':pay(1,0);return self.val(v[1])
  if k=='let':x=get(v[1]);return self.ev(n,d,v[2],dict(b,**{n+'.'+s:x}))
  if k=='call':
   args=[get(t) for t in v[2]];pay(1,0);return self.call(v[1],args)
  if k=='case_of':
   x=get(v[1])
   if not isinstance(x,Case) or x.ch!=v[2]:return NONE
   for i,(j,t) in enumerate(v[3]):
    if x.j==j:return self.ev(n,d,t,dict(b,**{n+'.'+s+'.b'+str(i):x.p}))
   return get(v[4]) if v[4] is not None else NONE
  if k=='tuple':
   x=tuple(map(get,v[1]));pay(sum(map(h,x))+len(x)+1,len(x)+1,True);return x
  if k=='case':
   x=get(v[3]);pay(h(x)+2,2,True);return Case(v[1],v[2],x)
  if k=='length':
   x=get(v[1])
   if type(x)==tuple:pay(1+bits(len(x)),bits(len(x)),True);return len(x)
   pay(h(x)+1,0);return NONE
  if k=='get':
   x,i=map(get,v[1:])
   if type(x)==tuple and type(i)==int and i<len(x):pay(2+bits(i),0);return x[i]
   pay(h(x)+h(i)+1,0);return NONE
  if k=='prim':
   a,z=map(get,v[2]);op=v[1]
   if type(a)!=int or type(z)!=int:pay(h(a)+h(z)+1,0);return NONE
   A,B=bits(a),bits(z);m=max(A,B);p=bits(2*(A+B+2))
   if op=='compare':pay(A+B+4+4*p+(2*m if A==B else 0),2,True);return Case('order',0 if a<z else 1 if a==z else 2,())
   if op=='add':w=A+B+3*(m+1)+4*p;poss={A+1} if A==B and A>=2 else {m,m+1}
   elif op=='sub':w=2*A+B+2*(m+1)+4*p;poss={1} if A<B else range(1,max(1,A-1)+1) if A==B else range(1,A+1) if A==B+1 else {A-1,A}
   else:raise ValueError(v)
   if self.grant[0]-self.w<w:pay(w,None,False,poss)
   x=a+z if op=='add' else max(0,a-z);pay(w,bits(x),True);return x
  raise ValueError(v)
 def run(self):
  e=self.d['program']['entry']
  try:
   self.pay(e,'entry','entry',1,0);x=self.call(e,[self.val(self.d['admissions'][self.d['offered'][0]])]);return {'result':show(x)}
  except Cut:return {'stop':{k:self.last[k] for k in ('axis','host') if k in self.last}}
  except Fail as f:return {'failure':{'definition':f.args[0],'args':[show(x) for x in f.args[1]]}}
  except (Cap,RecursionError):return {'incomplete':True}
def load(k):return json.loads((P/'pages/docs/start'/k).read_bytes())
def cases():
 for k,v,p in [('first.json',{'result':7},[36,3]),('times.json',{'result':42},[639,55]),('no-solution.json',{'result':'contradiction.0(⟨⟩)'},[6682,455]),('unmatched.json',{'failure':{'definition':'f','args':[5]}},[3,0]),('interrupted.json',{'stop':{'host':'test-cut'}},[36,3])]:
  d=load(k);yield k,d,v,p
 for key,W,C0,x,v,p in [('first-exact',36,3,5,{'result':7},[36,3]),('first-short',35,3,5,{'stop':{'axis':'work'}},[3,0]),('first-short-C5',35,5,5,{'stop':{'axis':'work'}},[3,0]),('twelve-short',40,5,12,{'stop':{'axis':'work'}},[3,0]),('twelve-fit',44,5,12,{'result':14},[44,4])]:
  d=load('first.json');d['grant']={'W':W,'C':C0}
  if x==12:d['pool']['twelve']=12;d['admissions']['input']='twelve'
  yield key,d,v,p
 d=load('no-solution.json');d['pool']['multipliers'][1][-1]='+2';yield 'bad-multipliers',d,{'result':'truth.0(⟨⟩)'},[3406,227]
if __name__=='__main__':
 with open(P/'MODEL-EXAMPLES.jsonl','w') as f:
  for k,d,v,p in cases():
   m=M(d);r=m.run();ok=r==v and [m.w,m.c]==p
   print(json.dumps({'key':k,'result':r,'paid':[m.w,m.c],'events':m.e,'formations':m.form,'expected':v,'expected_paid':p,'exact':ok,'last':m.last},ensure_ascii=False),file=f)
   print(k,r,[m.w,m.c],ok)
