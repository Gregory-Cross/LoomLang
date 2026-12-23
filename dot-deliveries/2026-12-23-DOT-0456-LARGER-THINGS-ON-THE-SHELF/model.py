"""Content-only model with exact E3 prices for successful typed shape. No admission or records."""
import sys
sys.setrecursionlimit(100000)
NONE=('case','option',0,())
class Cap(Exception):pass
class Model:
 def __init__(self,t,doc,cap=100000):
    self.t=t;self.p=t['program'];self.doc=doc;self.W=self.C=self.E=0;self.cap=cap;self.pool={}
    def decode(k):
      if k not in self.pool:
       v=doc['pool'][k]
       self.pool[k]=v if type(v)is int else tuple(decode(x)for x in v[1]) if v[0]=='tuple' else ('case',v[1],v[3],decode(v[4]))
      return self.pool[k]
    self.decode=decode
 def pay(self,w,c):
    self.W+=w;self.C+=c;self.E+=1
    if self.E>self.cap:raise Cap()
 def tag(self,x):return isinstance(x,tuple) and len(x)==4 and x[0]=='case'
 def tup(self,x):return type(x)is tuple and not self.tag(x)
 def width(self,x):return max(1,x.bit_length())
 def h(self,x):return self.width(x) if type(x)is int else 1
 def display(self,x):
    if type(x)is int:return str(x)
    if self.tag(x):return f'{x[1]}.{x[2]}({self.display(x[3])})'
    return '⟨'+','.join(map(self.display,x))+'⟩'
 def run(self):
    self.pay(1,0);entry=self.p['entry'];return self.display(self.call(entry,[self.decode(self.doc['admissions']['input'])]))
 def call(self,name,args):
    d=self.p['definitions'][name];env={name+'.'+p:v for p,v in zip(d['parameters'],args)}
    if 'root' in d:return self.ev(name,d,d['root'],env)
    def match(p,v,bind):
      if p[0]=='var':bind[p[1]]=v;return True
      if p[0]=='con':
       return self.tag(v) and v[1:3]==tuple(p[1:3]) and (v[3]==() if not p[3] else match(p[3][0],v[3],bind))
      raise ValueError(p)
    for j,r in enumerate(d['rules']):
      b={}
      if all(match(p,v,b)for p,v in zip(r['patterns'],args)):
       # inspect actual spelling and install every convention used by bound graph.
       for k,v in b.items():
        env[name+'.'+k]=v;env[name+'.r'+str(j)+'.'+k]=v;env[name+'.r'+str(j)+'_'+k]=v
       return self.ev(name,d,r['body'],env)
    raise ValueError('unmatched-head')
 def ev(self,name,d,k,env):
    v=d['sites'][k];typ=v[0]
    if typ=='local':
      self.pay(1,0);return env[v[1]]
    if typ=='literal':self.pay(1,0);return self.decode(v[1])
    if typ=='let':
      a=self.ev(name,d,v[1],env);b=env.copy();b[name+'.'+k]=a;return self.ev(name,d,v[2],b)
    if typ=='case_of':
      a=self.ev(name,d,v[1],env)
      if self.tag(a) and a[1]==v[2]:
       for j,b in v[3]:
        if j==a[2]:
         z=env.copy();z[name+'.'+k+'.b'+str(j)]=a[3];return self.ev(name,d,b,z)
       if v[4] is not None:return self.ev(name,d,v[4],env)
      return NONE
    children=v[2] if typ in ('prim','call') else v[1] if typ=='tuple' else v[1:] if typ in ('get','length') else [v[3]]
    xs=[self.ev(name,d,x,env)for x in children]
    if typ=='call':self.pay(1,0);return self.call(v[1],xs)
    if typ=='tuple':self.pay(sum(map(self.h,xs))+len(xs)+1,len(xs)+1);return tuple(xs)
    if typ=='case':self.pay(self.h(xs[0])+2,2);return ('case',v[1],v[2],xs[0])
    if typ=='length':
      a=xs[0]
      if self.tup(a):self.pay(1+self.width(len(a)),self.width(len(a)));return len(a)
      self.pay(self.h(a)+1,0);return NONE
    a,b=xs
    if typ=='get':
      self.pay(self.h(a)+self.h(b)+1,0);return a[b] if self.tup(a) and type(b)is int and b<len(a) else NONE
    if type(a)is not int or type(b)is not int:self.pay(self.h(a)+self.h(b)+1,0);return NONE
    A,B=map(self.width,(a,b));m=max(A,B);p=self.width(2*(A+B+2))
    if v[1]=='compare':self.pay(A+B+4+4*p+(2*m if A==B else 0),2);return ('case','order',0 if a<b else 1 if a==b else 2,())
    if v[1]=='add':n=a+b;self.pay(A+B+3*(m+1)+4*p,self.width(n));return n
    if v[1]=='sub':n=max(a-b,0);self.pay(A+B+A+4*p+2*(m+1),self.width(n));return n
    raise ValueError(v)
