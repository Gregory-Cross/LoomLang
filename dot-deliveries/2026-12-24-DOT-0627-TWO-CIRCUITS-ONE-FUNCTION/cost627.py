"""Exact mathematical quote sum for the frozen one-shelf 18 graph. No native records."""
from pathlib import Path
from collections import Counter
import json,sys
P=Path(sys.argv[1]);d=json.loads(P.read_bytes());p=d['program'];defs=p['definitions']
b=lambda n:max(1,n.bit_length())
def h(v):return b(v) if type(v)==int else 1
def t(v):return type(v)==tuple and (not v or v[0]!='case')
def case(c,j,v=()):return ('case',c,j,v)
NONE=case('option',0)
def plus(a,z):return a[0]+z[0],a[1]+z[1]
def prim(op,x,y):
 if type(x)!=int or type(y)!=int:return NONE,(h(x)+h(y)+1,0)
 a,c=b(x),b(y);m=max(a,c);pw=b(2*(a+c+2))
 if op=='compare':return case('order',0 if x<y else 1 if x==y else 2),(a+c+4+4*pw+(2*m if a==c else 0),2)
 if op=='add':z=x+y;return z,(a+c+3*(m+1)+4*pw,b(z))
 if op=='sub':z=max(0,x-y);return z,(a+c+a+4*pw+2*(m+1),b(z))
 if op in ('and','or','xor'):
  z={'and':lambda:x&y,'or':lambda:x|y,'xor':lambda:x^y}[op]();R=min(a,c) if op=='and' else m
  return z,(a+c+2*R+4*pw+1,b(z))
 if op=='shl':
  if x==0:return 0,(c+15,1)
  R=a+(1<<c)-1;z=x<<y
  return z,(a+2*c+2*R+4*b(2*(R+2)),a+y)
 if op=='shr':
  L=0 if c==1 else 1<<(c-1);R=max(1,a-L) if c<=b(a) else 1
  return x>>y,(a+c+R+4*b(2*(a+2))+(c+R if c<=b(a) else 1),max(1,a-y))
 raise ValueError(op)
def header_val(v):
 if type(v)==int:return v
 if v[0]=='tuple':return tuple(header_val(d['pool'][r]) for r in v[1])
 if v[0]=='case':return case(v[1],v[3],header_val(d['pool'][v[4]]))
 raise ValueError(v)
class Eval:
 def __init__(self):self.sum=Counter();self.count=Counter();self.visits=Counter();self.rounds=Counter()
 def pay(self,n,p):self.sum[n,'W']+=p[0];self.sum[n,'C']+=p[1];self.count[n]+=1
 def call(self,n,args):
  self.rounds[n]+=1;df=defs[n]
  if 'rules'in df:
   for k,r in enumerate(df['rules']):
    pat=r['patterns'][0]
    if pat[0]=='var':env={n+f'.r{k}.'+pat[1]:args[0]}
    elif type(args[0])==tuple and len(args[0])==4 and args[0][:3]==('case',pat[1],pat[2]) and args[0][3]==():env={}
    else:continue
    return self.ev(n,r['body'],env)
   raise ValueError('no rule')
  return self.ev(n,df['root'],dict(zip((n+'.'+v for v in df['parameters']),args)))
 def ev(self,n,s,env):
  a=defs[n]['sites'][s];k=a[0];f=lambda z:self.ev(n,z,env)
  if k=='local':self.pay(n,(1,0));return env[a[1]]
  if k=='literal':self.pay(n,(1,0));return header_val(d['pool'][a[1]])
  if k=='let':v=f(a[1]);return self.ev(n,a[2],{**env,n+'.'+s:v})
  if k=='prim':v,p=prim(a[1],f(a[2][0]),f(a[2][1]));self.pay(n,p);return v
  if k=='call':xs=[f(v) for v in a[2]];self.pay(n,(1,0));return self.call(a[1],xs)
  if k=='tuple':xs=tuple(f(v) for v in a[1]);self.pay(n,(sum(map(h,xs))+len(xs)+1,len(xs)+1));return xs
  if k=='case':v=f(a[3]);self.pay(n,(h(v)+2,2));return case(a[1],a[2],v)
  if k=='get':
   x,y=f(a[1]),f(a[2])
   if t(x) and type(y)==int and y<len(x):self.pay(n,(2+b(y),0));return x[y]
   self.pay(n,(h(x)+h(y)+1,0));return NONE
  if k=='length':
   x=f(a[1])
   if t(x):self.pay(n,(1+b(len(x)),b(len(x))));return len(x)
   self.pay(n,(h(x)+1,0));return NONE
  if k=='case_of':
   x=f(a[1])
   if type(x)!=tuple or len(x)!=4 or x[0]!='case' or x[1]!=a[2]:return NONE
   for j,(idx,arm) in enumerate(a[3]):
    if idx==x[2]:return self.ev(n,arm,{**env,n+'.'+s+f'.b{j}':x[3]})
   return f(a[4]) if a[4] is not None else NONE
  raise ValueError(a)
 def run(self,data):
  self.pay('entry',(1,0))
  def canon(x):return tuple(map(canon,x)) if type(x)==list else x
  v=self.call(p['entry'],[canon(data)])
  return {'data':data,'answer':v,'W':sum(self.sum[x,'W'] for x in self.count),'C':sum(self.sum[x,'C'] for x in self.count),'events':sum(self.count.values()),'rounds':dict(self.rounds)}
def cases():
 # 3-input full adder carry, two expressions for majority.
 carryA=[[0,0,1],[2,0,1],[0,2,4],[1,3,5]]
 carryB=[[0,0,1],[0,0,2],[0,1,2],[1,3,4],[1,6,5]]
 # 2:1 mux with select bit0
 muxA=[[3,0,0],[0,3,1],[0,0,2],[1,4,5]]
 muxB=[[2,1,2],[0,0,3],[2,1,4]]
 # all 16 inputs (chain) vs zero; unique mismatch all ones
 chain=lambda n:[[0,0,1]]+[[0,n+k-1,k+1] for k in range(1,n-1)]
 return [('carry',[3,carryA,carryB]),('mux',[3,muxA,muxB]),('one-of-65536',[16,chain(16),[[2,0,0]]]),('unique-n8',[8,chain(8),[[2,0,0]]]),('equal-n8',[8,chain(8),chain(8)]),('bad-forward',[2,[[0,0,2]],[]]),('bad-not',[2,[[3,0,1]],[]]),('bad-op',[2,[[4,0,0]],[]]),('bad-zero',[0,[],[]])]
if __name__=='__main__':
 sys.setrecursionlimit(10000)
 print(json.dumps([{'name':name,**Eval().run(data)} for name,data in cases()],indent=2))
