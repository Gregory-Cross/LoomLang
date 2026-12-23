import json,base64
M=object()
def dump(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
def diff(a,b,deep=True):
 if type(a)!=type(b):return ['v',b]
 if isinstance(b,dict):
  if list(k for k in a if k in b)+list(k for k in b if k not in a)!=list(b):return ['v',b]
  r=[k for k in a if k not in b];u=[]
  for k in b:
   p=diff(a.get(k,M),b[k],deep) if deep else (None if k in a and dump(a[k])==dump(b[k]) else ['v',b[k]])
   if p is not None:u.append([k,p])
  return ['o',r,u] if r or u else None
 if isinstance(b,list) and deep:
  n=min(len(a),len(b));u=[]
  for i in range(n):
   p=diff(a[i],b[i],deep)
   if p is not None:u.append([i,p])
  return ['a',len(b),u,b[n:]] if len(a)!=len(b) or u else None
 return None if a==b and type(a)==type(b) else ['v',b]
def apply(a,p):
 if p is None:
  if a is M:raise ValueError('missing old')
  return a
 if not isinstance(p,list):raise ValueError('patch')
 if p[0]=='v' and len(p)==2:return p[1]
 if p[0]=='o' and len(p)==3 and isinstance(a,dict):
  z=dict(a)
  for k in p[1]:del z[k]
  for k,v in p[2]:z[k]=apply(z.get(k,M),v)
  return z
 if p[0]=='a' and len(p)==4 and isinstance(a,list):
  n=p[1];z=a[:n]
  for i,v in p[2]:
   if type(i)!=int or not 0<=i<len(z):raise ValueError('position')
   z[i]=apply(z[i],v)
  z+=p[3]
  if type(n)!=int or n!=len(z):raise ValueError('length')
  return z
 raise ValueError('bad patch')
class Codec:
 def __init__(self,deep=True):self.old=M;self.i=0;self.deep=deep
 def line(self,b):
  x=json.loads(b);self.i+=1
  if dump(x)==b:p=diff(self.old,x,self.deep);self.old=x
  else:p=['raw',base64.b64encode(b).decode()];self.old=M
  return dump(['D1',self.i,self.i-1,p])
 def read(self,b):
  l=json.loads(b)
  if type(l)!=list or len(l)!=4 or l[:3]!=['D1',self.i+1,self.i]:raise ValueError('sequence')
  self.i+=1;p=l[3]
  if p and p[0]=='raw':
   self.old=M;return base64.b64decode(p[1],validate=True)
  self.old=apply(self.old,p);return dump(self.old)
def splice(a,b,i):
 # binary payload as base64: one contiguous changed span, preserve prefix/suffix
 k=0;m=min(len(a),len(b))
 # binary search longest common prefix then suffix, avoiding O(n) Python byte loop
 lo=0;hi=m+1
 while hi-lo>1:
  k=(lo+hi)//2
  if a[:k]==b[:k]:lo=k
  else:hi=k
 k=lo;lo=0;hi=m-k+1
 while hi-lo>1:
  s=(lo+hi)//2
  if a[-s:]==b[-s:]:lo=s
  else:hi=s
 s=lo
 return dump(['B1',i,k,s,base64.b64encode(b[k:len(b)-s]).decode()])
def unsplice(a,b,i):
 tag,j,k,s,data=json.loads(b)
 if tag!='B1' or j!=i or k<0 or s<0 or k+s>len(a):raise ValueError('splice')
 return a[:k]+base64.b64decode(data,validate=True)+(a[-s:] if s else b'')
