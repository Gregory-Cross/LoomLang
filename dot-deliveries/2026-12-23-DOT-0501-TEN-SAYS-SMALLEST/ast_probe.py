"""Value-only structured interpreter on sealed shelf. Not a metered E3 implementation."""
import json,sys,math
from pathlib import Path
doc=json.loads(Path(sys.argv[1]).read_text());defs=doc['program']['definitions'];pool=doc['pool']
count=0
def case(c,n,v=()):return ('case',c,n,v)
def nat(v):return type(v)==int and v>=0
def call(name,args):
 global count
 count+=1
 d=defs[name]
 if 'root' in d:return expr(name,d['root'],{name+'.'+k:v for k,v in zip(d['parameters'],args,strict=True)})
 for i,r in enumerate(d['rules']):
  env={};good=True
  for p,a in zip(r['patterns'],args,strict=True):
   if p[0]=='var':env[f'{name}.r{i}.{p[1]}']=a
   elif p[0]=='con' and a==case(p[1],p[2]) and not p[3]:pass
   else:good=False;break
  if good:return expr(name,r['body'],env)
 raise ValueError('unmatched')
def expr(name,k,env):
 n,*a=defs[name]['sites'][k]
 f=lambda s:expr(name,s,env)
 if n=='local':return env[a[0]]
 if n=='literal':
  p=pool[a[0]]
  return p if type(p)==int else ()
 if n=='let':return expr(name,a[1],{**env,name+'.'+k:f(a[0])})
 if n=='call':return call(a[0],list(map(f,a[1])))
 if n=='tuple':return tuple(map(f,a[0]))
 if n=='case':return case(a[0],a[1],f(a[2]))
 if n=='case_of':
  v=f(a[0])
  if isinstance(v,tuple) and len(v)==4 and v[:2]==('case',a[1]):
   for i,(tag,b) in enumerate(a[2]):
    if tag==v[2]:return expr(name,b,{**env,f'{name}.{k}.b{i}':v[3]})
  if a[3] is not None:return f(a[3])
  raise ValueError('nonexhaustive')
 if n=='prim':
  x,y=map(f,a[1])
  if a[0]=='compare':return case('order',0 if x<y else 1 if x==y else 2) if nat(x) and nat(y) else case('option',0)
  if nat(x) and nat(y):
   return x+y if a[0]=='add' else max(x-y,0)
  return case('option',0)
 if n=='length':
  v=f(a[0]);return len(v) if isinstance(v,tuple) and (not v or v[0]!='case') else case('option',0)
 if n=='get':
  v,i=map(f,a)
  return v[i] if isinstance(v,tuple) and nat(i) and i<len(v) else case('option',0)
 raise ValueError(n)
def period(d):
 a0=math.isqrt(d);m,z,a=0,1,a0;p2,p1,q2,q1=0,1,1,0;rows=[]
 while True:
  p2,p1,q2,q1=p1,a*p1+p2,q1,a*q1+q2
  m=z*a-m;z=(d-m*m)//z;a=(a0+m)//z
  rows.append((m,z,a))
  if z==1:return a0,tuple(rows),(p1,q1) if len(rows)%2==0 else (2*p1*p1+1,2*p1*q1)
n=test=0
for d in range(2,81):
 if math.isqrt(d)**2==d:continue
 a0,rows,(x,y)=period(d);L=len(rows);n+=1
 assert x*x-d*y*y==1
 def check(xx,yy,mode,rr,yes=False):
  global test
  res=call('main',[(d,xx,yy,mode,a0,rr)])
  assert (res==case('pell',0))==yes,(d,xx,yy,mode,rr,res)
  test+=1
 check(x,y,0,rows,True)
 check(x+1,y,0,rows);check(x,y+1,0,rows)
 check(x,y,0,rows[:-1]);check(x,y,0,rows+rows[-1:]);check(x,y,0,rows+rows)
 check(x,y,1,rows);check(x,y,2,rows)
 for i,row in enumerate(rows):
  for k in range(3):
   r=list(row);r[k]+=1
   rr=rows[:i]+(tuple(r),)+rows[i+1:]
   check(x,y,0,rr)
print(f'{n} nonsquares; {test} AST value-only probes; {count} calls; no false pell.0')
