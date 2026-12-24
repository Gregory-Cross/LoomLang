"""Pure finite expression cost recurrence for well-formed benign ordinary E3/E4 starts."""
from dataclasses import dataclass
import json,sys,pathlib,hashlib,time
sys.set_int_max_str_digits(0);sys.setrecursionlimit(20000)
@dataclass(frozen=True)
class Case:
 c:str
 j:int
 v:object=()
class Limit(Exception):pass
class Failure(Exception):pass
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x) if type(x) is int else 1
def disp(x):
 if type(x)is int:return str(x)
 if x is None:return 'option.0(⟨⟩)'
 if isinstance(x,Case):return f'{x.c}.{x.j}({disp(x.v)})'
 return '⟨'+','.join(map(disp,x))+'⟩'
def model(d,limit=1000000):
 pool=d['pool'];defs=d['program']['definitions'];memo={};paid=[0,0];events=0
 def pay(w,c=0):
  nonlocal events
  events+=1
  if events>limit:raise Limit('event limit')
  paid[0]+=w;paid[1]+=c
 def decode(k):
  if k in memo:return memo[k]
  x=pool[k]
  if type(x)is int:v=x
  elif x[0]=='natural':v=int(x[2][::-1],2)
  elif x[0]=='tuple':v=tuple(decode(z)for z in x[1])
  elif x[0]=='case':v=Case(x[1],x[3],decode(x[4]))
  else:raise ValueError(x[0])
  memo[k]=v;return v
 def prim(op,x,y):
  a,b=h(x),h(y);m=max(a,b);p=bits(2*(a+b+2))
  if type(x)is not int or type(y)is not int:pay(a+b+1);return Case("option",0)
  if op=='add':v=x+y;pay(a+b+3*(m+1)+4*p,bits(v));return v
  if op=='sub':v=max(x-y,0);pay(2*a+b+2*(m+1)+4*p,bits(v));return v
  if op=='compare':pay(a+b+4+4*p+(2*m if a==b else 0),2);return Case('order',0 if x<y else 1 if x==y else 2)
  if op=='mul':v=x*y;R=a+b;pay(a+b+R+(R+8*p)+(a*b+2*R),bits(v));return v
  if op=='divmod':
   if y==0:pay(a+b+4,3);return (0,x)
   q,r=divmod(x,y);R=a+4;K=max(1,a-b+1);B=b+1
   if a<b:pay(a+b+R+8*p+R,R)
   else:pay(a+b+R+B+K+8*p+B+K*(B+1)+b+R,3+bits(q)+bits(r))
   return q,r
  if op=='shl':
   if x==0:pay(a+b+1+4*bits(6)+1,1);return 0
   if b>20 or y>1000000:raise Limit('shift size')
   R=a+(1<<b)-1;v=x<<y;pay(a+b+R+4*bits(2*(R+2))+b+R,a+y);return v
  if op=='shr':
   near=b<=bits(a);l=0 if b==1 else 1<<(b-1) if near else 0
   R=max(1,a-l)if near else 1;v=x>>y if y<=a else 0
   pay(a+b+R+4*bits(2*(a+2))+(b+R if near else 1),max(1,a-y));return v
  if op in ('and','or','xor'):
   v=x&y if op=='and' else x|y if op=='or' else x^y
   R=min(a,b)if op=='and'else m;pay(a+b+R+4*p+R+1,bits(v));return v
  raise ValueError('op '+op)
 def pat(p,v,bind,pre):
  if p[0]=='var':bind[pre+p[1]]=v;return True
  if not isinstance(v,Case)or(v.c,v.j)!=(p[1],p[2]):return False
  if len(p[3])==0:return v.v==()
  return pat(p[3][0],v.v,bind,pre)
 def fn(f,args):
  d=defs[f]
  if 'rules' in d:
   for i,r in enumerate(d['rules']):
    bind={}
    if all(pat(p,v,bind,f+'.r'+str(i)+'.')for p,v in zip(r['patterns'],args)):
     return ev(f,r['body'],bind)
   raise Failure()
  return ev(f,d['root'],dict(zip((f+'.'+p for p in d['parameters']),args)))
 def ev(f,s,env):
  x=defs[f]['sites'][s];op=x[0];r=lambda c:ev(f,c,env)
  if op=='local':pay(1);return env[x[1]]
  if op=='literal':pay(1);return decode(x[1])
  if op=='prim':return prim(x[1],*(r(t)for t in x[2]))
  if op=='call':
   vs=[r(t)for t in x[2]];pay(1);return fn(x[1],vs)
  if op=='let':v=r(x[1]);return ev(f,x[2],{**env,f+'.'+s:v})
  if op=='tuple':
   v=tuple(r(t)for t in x[1]);pay(sum(h(t)for t in v)+len(v)+1,len(v)+1);return v
  if op=='case':
   v=r(x[3]);pay(h(v)+2,2);return Case(x[1],x[2],v)
  if op=='case_of':
   v=r(x[1])
   if not isinstance(v,Case)or v.c!=x[2]:return None
   for i,(tag,c)in enumerate(x[3]):
    if v.j==tag:return ev(f,c,{**env,f+'.'+s+'.b'+str(i):v.v})
   return r(x[4]) if x[4]is not None else None
  if op=='get':
   v,i=r(x[1]),r(x[2])
   if type(v)is tuple and type(i)is int and i<len(v):pay(2+bits(i));return v[i]
   pay(h(v)+h(i)+1);return Case("option",0)
  if op=='length':
   v=r(x[1])
   if type(v)is tuple:pay(1+bits(len(v)),bits(len(v)));return len(v)
   pay(h(v)+1);return Case("option",0)
  raise ValueError('form '+op)
 try:
  pay(1);v=fn(d['program']['entry'],[decode(d['admissions'][k]) for k in d['offered']])
  return dict(kind='result',result=disp(v),paid=paid,events=events)
 except Failure:return dict(kind='failure',paid=paid,events=events)
 except (Limit,RecursionError)as e:return dict(kind='incomplete',reason=type(e).__name__,paid=paid,events=events)
def match(r,e):
 if r['kind']!='result':return False
 v=r['result'];return (v=='sorting.0(⟨⟩)'if e=='sorting-yes' else v.startswith('sorting.1(')if e=='sorting-no'else str(v)==str(e))
if __name__=='__main__':
 w=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);lo=int(sys.argv[3]);hi=int(sys.argv[4]);rows=json.loads((w/'PLAN.json').read_text())
 with out.open('w') as f:
  for row in rows[lo:hi]:
   b=(w/'starts'/(row['name']+'.json')).read_bytes();assert hashlib.sha256(b).hexdigest()==row['start_sha'];t=time.monotonic()
   try:r=model(json.loads(b))
   except (ValueError,KeyError,IndexError,OverflowError)as e:r=dict(kind='unsupported',reason=type(e).__name__+': '+str(e)[:100])
   r['match']=match(r,row['expected']);r.update({k:row[k]for k in ('name','group','pair','arm','size','expected','start_sha','drawn')},seconds=round(time.monotonic()-t,6))
   f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n');f.flush()
