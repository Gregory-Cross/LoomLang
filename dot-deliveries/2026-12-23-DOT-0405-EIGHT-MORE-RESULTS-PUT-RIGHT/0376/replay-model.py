"""Author replay of resolved graph with exact old paper-meter code extracted from bound 0376/checker.py.
No admission checker, reference evaluator, byte-record or compiler. Not independent review."""
from pathlib import Path
from dataclasses import dataclass
import json,sys
@dataclass(frozen=True)
class Case:
 ch:str;j:int;p:object
NONE=Case('option',0,())
def bits(x):return max(1,x.bit_length())
def hval(x):return bits(x) if type(x)==int else 1
def show(x):return x if type(x)==int else '⟨'+','.join(str(show(a)) for a in x)+'⟩' if type(x)==tuple else f'{x.ch}.{x.j}({show(x.p)})'
class WorkCap(Exception):pass
@dataclass(frozen=True)
class Tail:
 d:str;a:tuple
class Meter:
 """Full-funded exact E3 site meter; tail calls trampoline, ruled heads structural."""
 def __init__(self,doc,cap=10**7):self.doc=doc;self.W=self.C=self.E=0;self.cap=cap;self.rows={};self.cache={}
 def pay(self,row,w,c):
  if self.W+w>self.cap:raise WorkCap((self.W,self.C,self.E,row,w,c))
  self.W+=w;self.C+=c;self.E+=1;self.rows[row]=self.rows.get(row,0)+1
 def pool(self,k):
  if k not in self.cache:
   x=self.doc['pool'][k];self.cache[k]=x if type(x)==int else tuple(self.pool(a) for a in x[1]) if x[0]=='tuple' else Case(x[1],x[3],self.pool(x[4]))
  return self.cache[k]
 def run(self):self.pay('top.entry',1,0);return self.call(self.doc['program']['entry'],(self.pool(self.doc['admissions'][self.doc['offered'][0]]),))
 def call(self,n,args):
  while True:
   d=self.doc['program']['definitions'][n]
   if 'rules' not in d:env={n+'.'+p:a for p,a in zip(d['parameters'],args,strict=True)};root=d['root']
   else:
    def match(p,x,b):
     if p[0]=='var':b[p[1]]=x;return True
     if not isinstance(x,Case) or (x.ch,x.j)!=(p[1],p[2]):return False
     if not p[3]:return x.p==()
     return len(p[3])==1 and match(p[3][0],x.p,b)
    for j,r in enumerate(d['rules']):
     b={}
     if all(match(p,x,b) for p,x in zip(r['patterns'],args,strict=True)):env={n+'.r'+str(j)+'.'+k:a for k,a in b.items()};root=r['body'];break
    else:raise RuntimeError('unmatched rule')
   out=self.eval(n,d,root,env,True)
   if not isinstance(out,Tail):return out
   n,args=out.d,out.a
 def eval(self,n,d,s,env,tail=False):
  a=d['sites'][s];op=a[0]
  def ev(k):return self.eval(n,d,k,env)
  if op=='literal':self.pay('literal.read',1,0);return self.pool(a[1])
  if op=='local':self.pay('local.read',1,0);return env[a[1]]
  if op=='call':xs=tuple(ev(k) for k in a[2]);self.pay('call.ordinary',1,0);return Tail(a[1],xs) if tail else self.call(a[1],xs)
  if op=='let':x=ev(a[1]);return self.eval(n,d,a[2],dict(env,**{n+'.'+s:x}),tail)
  if op=='case_of':
   x=ev(a[1]);
   if isinstance(x,Case) and x.ch==a[2]:
    for j,(k,b) in enumerate(a[3]):
     if k==x.j:return self.eval(n,d,b,dict(env,**{n+'.'+s+'.b'+str(j):x.p}),tail)
   return NONE if a[4] is None else self.eval(n,d,a[4],env,tail)
  if op=='tuple':xs=tuple(ev(k) for k in a[1]);j=len(xs);self.pay('tuple.form',sum(map(hval,xs))+j+1,j+1);return xs
  if op=='case':x=ev(a[3]);self.pay('case.form',hval(x)+2,2);return Case(a[1],a[2],x)
  if op=='length':
   x=ev(a[1]);
   if type(x)!=tuple:self.pay('length.wrong-kind',hval(x)+1,0);return NONE
   j=len(x);self.pay('length.tuple',1+bits(j),bits(j));return j
  if op=='get':
   x,y=ev(a[1]),ev(a[2]);
   if type(x)!=tuple or type(y)!=int:self.pay('get.wrong-kind',hval(x)+hval(y)+1,0);return NONE
   if y>=len(x):self.pay('get.outside',hval(x)+hval(y)+1,0);return NONE
   self.pay('get.inside',2+bits(y),0);return x[y]
  if op=='prim':
   kind=a[1];x,y=(ev(k) for k in a[2]);
   if type(x)!=int or type(y)!=int:self.pay(kind+'.wrong-kind',hval(x)+hval(y)+1,0);return NONE
   u,v=bits(x),bits(y);m=max(u,v);p=bits(2*(u+v+2))
   if kind=='compare':self.pay('compare.same-width' if u==v else 'compare.different-width',u+v+4+4*p+(2*m if u==v else 0),2);return Case('order',0 if x<y else 1 if x==y else 2,())
   q=x+y if kind=='add' else max(0,x-y);self.pay(kind+'.natural',u+v+(m+1 if kind=='add' else u)+4*p+2*(m+1),bits(q));return q
  raise ValueError((n,s,a))

def unpack(x):
 if type(x)==int:return x
 if type(x)==dict:return Case(x['case'][0],x['case'][1],unpack(x['case'][2]))
 if type(x)==list and len(x)==3 and type(x[0])==str:return Case(x[0],x[1],unpack(x[2]))
 if type(x)==list:return tuple(map(unpack,x))
 raise TypeError(x)
def doc(program,poolroot,x):
 pool=dict(poolroot); count=0
 def make(x):
  nonlocal count
  k='new'+str(count);count+=1
  if type(x)==int:out=x
  elif type(x)==tuple:out=['tuple',[make(y) for y in x]]
  else:out=['case',x.ch,3 if x.ch in ('form','game','order') else 2,x.j,make(x.p)]
  pool[k]=out;return k
 return dict(program=program,pool=pool,offered=['input'],admissions={'input':make(unpack(x))})
def one(r,program,pool):
 m=Meter(doc(program,pool,r['input']))
 try:
  a=m.run();claim=(a.j+(1 if a.ch=='game' else 0)) if isinstance(a,Case) and a.ch in ('game','form') and a.p==() else None
  return dict(key=r['key'],claim=claim,result=show(a),W=m.W,C=m.C,E=m.E,status='MODEL_RETURN')
 except WorkCap as e:
  W,C,E,row,w,c=e.args[0]
  return dict(key=r['key'],status='MODEL_WORK_CAP',paid_prefix_W=W,paid_prefix_C=C,E=E,next_quote=[w,c],next_row=row)
def main():
 p=Path(__file__).resolve().parent
 program=json.loads((p/'PROGRAM.json').read_text())
 pool=json.loads((p/'LITERAL-POOL.json').read_text())
 rows=[json.loads(l) for l in Path(sys.argv[1]).read_text().splitlines()]
 for r in rows:
  q=one(r,program,pool)
  expected=r.get('expected')
  q['matched']=q.get('claim')==expected if q['status']=='MODEL_RETURN' else r.get('status')==q['status']
  if 'W' in r:q['matched'] &= all(r.get(k)==q.get(k) for k in ('W','C','E'))
  print(json.dumps(q,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
