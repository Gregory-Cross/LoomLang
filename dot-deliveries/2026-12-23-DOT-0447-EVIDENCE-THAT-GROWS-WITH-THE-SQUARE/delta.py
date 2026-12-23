"""D1: lossless canonical JSONL deltas. P1: persistent exact structural nodes."""
import json,sys
M=object()
def dump(x): return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def pairs(q):
 d={}
 for k,v in q:
  if k in d: raise ValueError('duplicate key')
  d[k]=v
 return d
def load(b):
 x=json.loads(b,object_pairs_hook=pairs,parse_constant=lambda s: (_ for _ in ()).throw(ValueError(s)))
 if dump(x)!=b: raise ValueError('not canonical')
 def check(a):
  if isinstance(a,list): 
   for v in a:check(v)
  elif isinstance(a,dict):
   for v in a.values():check(v)
  elif type(a) is int and a<0:raise ValueError('negative')
  elif type(a) not in (int,bool,str,type(None)):raise ValueError('scalar')
 check(x);return x
def diff(a,b):
 if type(a)!=type(b):return ['v',b]
 if isinstance(b,dict):
  r=sorted(a.keys()-b.keys());u=[]
  for k in sorted(b):
   p=diff(a.get(k,M),b[k])
   if p is not None:u.append([k,p])
  return ['o',r,u] if r or u else None
 if isinstance(b,list):
  n=min(len(a),len(b));u=[]
  for i in range(n):
   p=diff(a[i],b[i])
   if p is not None:u.append([i,p])
  return ['a',len(b),u,b[n:]] if len(a)!=len(b) or u else None
 return None if a==b else ['v',b]
def apply(a,p):
 if p is None:
  if a is M:raise ValueError('missing old')
  return a
 if p[0]=='v' and len(p)==2:return p[1]
 if p[0]=='o' and len(p)==3 and isinstance(a,dict):
  z=dict(a)
  for k in p[1]:del z[k]
  for k,v in p[2]:z[k]=apply(z.get(k,M),v)
  return z
 if p[0]=='a' and len(p)==4 and isinstance(a,list):
  n=p[1];z=a[:n]
  for i,v in p[2]:
   if type(i) is not int or not 0<=i<len(z):raise ValueError('position')
   z[i]=apply(z[i],v)
  z+=p[3]
  if type(n) is not int or n!=len(z):raise ValueError('length')
  return z
 raise ValueError('bad patch')
class D1:
 def __init__(self):self.previous=M;self.i=0
 def line(self,x):
  self.i+=1;p=diff(self.previous,x);self.previous=x
  return ['D1',self.i,self.i-1,p]
 def read(self,l):
  if not isinstance(l,list) or len(l)!=4 or l[:3]!=['D1',self.i+1,self.i]:raise ValueError('line sequence')
  x=apply(self.previous,l[3])
  if dump(self.line(x))!=dump(l):raise ValueError('noncanonical patch')
  return x
class P1:
 def __init__(self):
  self.i=0; self.nodes=[];self.ids={};self.new=[]
 def add(self,node):
  k=dump(node)
  if k not in self.ids:
   self.ids[k]=len(self.nodes)
   self.nodes.append(node);self.new.append(node)
  return self.ids[k]
 def node(self,x):
  if isinstance(x,dict):return self.add(['o',[[k,self.node(x[k])] for k in sorted(x)]])
  if isinstance(x,list):
   r=self.add(['e'])
   for y in x:r=self.add(['a',r,self.node(y)])
   return r
  return self.add(['v',x])
 def line(self,x):
  self.new=[];self.i+=1;r=self.node(x)
  return ['P1',self.i,self.i-1,self.new,r]
 def read(self,l):
  if not isinstance(l,list) or len(l)!=5 or l[:3]!=['P1',self.i+1,self.i]:raise ValueError('line sequence')
  ns=self.nodes+l[3]
  def expand(i, ceiling):
   if type(i) is not int or not 0<=i<ceiling:raise ValueError('reference')
   r=ns[i]
   if r[0]=='o':return {k:expand(v,i) for k,v in r[1]}
   if r[0]=='v':return r[1]
   if r[0]=='e':return []
   if r[0]=='a':
    a=[]
    while r[0]=='a':
     a.append(expand(r[2],i));p=r[1]
     if type(p) is not int or not 0<=p<i:raise ValueError('prefix')
     i=p;r=ns[i]
    if r!=['e']:raise ValueError('not array')
    return list(reversed(a))
   raise ValueError('tag')
  x=expand(l[4],len(ns))
  if dump(self.line(x))!=dump(l):raise ValueError('noncanonical nodes')
  return x
def convert(src,dst,mode,decode=False):
 codec={'D1':D1,'P1':P1}[mode]()
 for b in src:
  x=load(b)
  if decode:x=codec.read(x)
  else:
   if not isinstance(x,dict):raise ValueError('old root')
   x=codec.line(x)
  dst.write(dump(x))
if __name__=='__main__':
 mode,way=sys.argv[1:3];convert(sys.stdin.buffer,sys.stdout.buffer,mode,way=='decode')
