"""Independent small tariff interpreter for the six forms used by the ordinary quadratic program."""
from pathlib import Path
import sys,json
W=Path(sys.argv[1]);p=json.loads((W/'program.json').read_text())
def bits(n):return max(1,n.bit_length())
def invoice(plan):
 total=[1,0] # top entry
 counts={}
 def pay(kind,w,c):
  total[0]+=w;total[1]+=c;counts[kind]=counts.get(kind,0)+1
 def call(name,args):
  d=p['program']['definitions'][name];return ev(d,d['root'],{name+'.'+x:y for x,y in zip(d['parameters'],args)},name)
 def ev(d,s,env,f):
  op,*z=d['sites'][s]
  def go(x):return ev(d,x,env,f)
  if op=='local':pay('local',1,0);return env[z[0]]
  if op=='literal':pay('literal',1,0);return p['pool'][z[0]]
  if op=='let':
   a=go(z[0]);return ev(d,z[1],{**env,f+'.'+s:a},f)
  if op=='length':
   x=go(z[0]);assert isinstance(x,list); n=len(x);pay('length',1+bits(n),bits(n));return n
  if op=='get':
   a,b=map(go,z);assert isinstance(a,list) and 0<=b<len(a);pay('get',2+bits(b),0);return a[b]
  if op=='call':
   xs=list(map(go,z[1]));pay('call',1,0);return call(z[0],xs)
  if op=='case_of':
   j=go(z[0]); assert isinstance(j,tuple) and j[0]=='order'; body=dict(z[2]).get(j[1],z[3]);return go(body)
  if op=='prim':
   x,y=map(go,z[1]);assert type(x)==type(y)==int
   a,b=bits(x),bits(y);m=max(a,b);pw=bits(2*(a+b+2))
   if z[0]=='add':q=x+y;pay('add',a+b+3*(m+1)+4*pw,bits(q));return q
   if z[0]=='mul':q=x*y;R=a+b;pay('mul',a+b+4*R+8*pw+a*b,bits(q));return q
   if z[0]=='compare':pay('compare',a+b+4+4*pw+(2*m if a==b else 0),2);return ('order',int(x==y)+2*int(x>y))
  raise ValueError(op)
 b,c=plan['b'],plan['c'];r=plan['r'];y=call('main',[[max(b,0),max(-b,0),max(c,0),max(-c,0),r]])
 assert str(y)==plan['expected'],(plan,y)
 return dict(name=plan['name'],result=y,W=total[0],C=total[1],paid_expression_counts=counts,evidence_digits=plan['evidence_digits'],standing='source-tariff model, not native capture')
for x in json.loads((W/'PLAN.json').read_text()):print(json.dumps(invoice(x)))
