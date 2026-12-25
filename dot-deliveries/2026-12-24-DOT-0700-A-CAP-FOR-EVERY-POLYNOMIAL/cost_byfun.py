"""Independent exact ordinary source-tariff interpreter for mathematical verifier's generated forms."""
import sys,json,collections
from pathlib import Path
W=Path(sys.argv[1]);pg=json.loads((W/'program.json').read_text())
def bits(n):return max(1,n.bit_length())
def h(v):return bits(v)if type(v)==int else 1
def invoice(plan):
 total=[1,0];height=[0,0];counts=collections.Counter({'entry':1}); active=[]; byfun=collections.defaultdict(lambda:[0,0]);byfun['entry']=[1,0]
 def pay(kind,a,b):
  total[0]+=a;total[1]+=b;counts[kind]+=1
  byfun[active[-1]][0]+=a;byfun[active[-1]][1]+=b
 def call(name,args):
  active.append(name)
  try:
   d=pg['program']['definitions'][name];return ev(d,d['root'],{name+'.'+x:y for x,y in zip(d['parameters'],args)},name)
  finally:active.pop()
 def ev(d,s,env,f):
  op,*z=d['sites'][s]
  def go(x):return ev(d,x,env,f)
  if op=='local':pay(op,1,0);return env[z[0]]
  if op=='literal':pay(op,1,0);return pg['pool'][z[0]]
  if op=='let':
   before=tuple(total)
   value=go(z[0])
   if f=='main' and s=='s115':
    assert z[0]=='s116' and d['sites'][z[0]][1] in ('power','heightNat')
    height[:]=[total[i]-before[i] for i in range(2)]
   return ev(d,z[1],{**env,f+'.'+s:value},f)
  if op=='length':
   x=go(z[0]);assert isinstance(x,(tuple,list));n=len(x);pay(op,1+bits(n),bits(n));return n
  if op=='get':
   a,b=map(go,z);assert isinstance(a,(tuple,list))and 0<=b<len(a);pay(op,2+bits(b),0);return a[b]
  if op=='tuple':
   xs=list(map(go,z[0]));pay(op,1+len(xs)+sum(map(h,xs)),1+len(xs));return xs
  if op=='call':
   xs=list(map(go,z[1]));pay(op,1,0);return call(z[0],xs)
  if op=='case_of':
   j=go(z[0]);assert isinstance(j,tuple)and j[0]=='order';return go(dict(z[2]).get(j[1],z[3]))
  if op=='prim':
   x,y=map(go,z[1]);assert type(x)==type(y)==int and min(x,y)>=0
   a,b=bits(x),bits(y);m=max(a,b);pw=bits(2*(a+b+2));k=z[0]
   if k=='add':z0=x+y;pay(k,a+b+3*(m+1)+4*pw,bits(z0));return z0
   if k=='sub':z0=max(0,x-y);pay(k,a+b+a+4*pw+2*(m+1),bits(z0));return z0
   if k=='mul':z0=x*y;R=a+b;pay(k,a+b+4*R+8*pw+a*b,bits(z0));return z0
   if k=='compare':pay(k,a+b+4+4*pw+(2*m if a==b else 0),2);return ('order',int(x==y)+2*int(x>y))
   if k=='divmod':
    assert y>0
    Q,R0=divmod(x,y)
    if a<b:pay(k,a+b+2*(a+4)+8*pw,a+4)
    else:
     B=b+1;K=a-b+1;pay(k,a+b+2*(a+4)+B+K+8*pw+B+K*(B+1)+b,3+bits(Q)+bits(R0))
    return [Q,R0]
  raise ValueError(op)
 value=call('main',[plan['packed_arguments']]);assert str(value)==plan['expected'],plan
 return dict(name=plan['name'],result=value,work=total[0],construction=total[1],events=sum(counts.values()),height_work=height[0],height_construction=height[1],counts=dict(counts),byfun=dict(byfun),standing='source tariff model only')
for x in json.loads((W/'PLAN.json').read_text()):print(json.dumps(invoice(x)),flush=True)
