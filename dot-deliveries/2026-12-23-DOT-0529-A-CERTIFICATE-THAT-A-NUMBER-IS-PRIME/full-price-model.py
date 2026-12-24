"""Independent author calculation of conditional full debit from AST and E3/E4 rows.
No evaluator, formed names, records, HostStop or grant enforcement modeled."""
import collections,json,sys
from pathlib import Path
base=Path(__file__).parent;sys.path.insert(0,str(base/'examples/11-prime-certificate'))
from make_program import build
from panel import mutants
sys.setrecursionlimit(50000)
class Tag(tuple):
 def __new__(cls,name,alt):return tuple.__new__(cls,(name,alt))
NONE=Tag('option',0);TRUE=Tag('truth',1);FALSE=Tag('truth',0)
constants={**{str(i):i for i in range(4)},'empty':(),'none':NONE,'true':TRUE,'false':FALSE,'yes':Tag('prime',0),'no':Tag('not-shown',0)}
def nat(v):return type(v) is int and v>=0
def tup(v):return type(v) is tuple
def bits(n):return max(1,n.bit_length())
def h(v):return bits(v) if nat(v) else 1
def tupleize(v):return tuple(map(tupleize,v)) if type(v) is list else v
class Meter:
 def __init__(self,P):
  self.defs=P['program']['definitions'];self.total=[0,0];self.division=[0,0];self.ndiv=0;self.count=0
 def pay(self,w,c,op=None):
  self.total[0]+=w;self.total[1]+=c;self.count+=1
  if op=='divmod':
   self.ndiv+=1; self.division[0]+=w;self.division[1]+=c
 def prim(self,op,x,y):
  if not(nat(x) and nat(y)):
   self.pay(h(x)+h(y)+1,0,op);return NONE
  a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2))
  if op=='compare':R=3;T=4*p;g=1+(2*m if a==b else 0);c=2;v=Tag('order',(x>y)-(x<y)+1)
  elif op=='add':R=m+1;T=4*p;g=2*(m+1);v=x+y;c=bits(v)
  elif op=='sub':R=a;T=4*p;g=2*(m+1);v=max(x-y,0);c=bits(v)
  elif op=='mul':R=a+b;T=8*p;g=2*(a*b+R);v=x*y;c=bits(v)
  elif op=='divmod':
   if y==0:R=3;T=0;g=1;c=3;v=(0,x)
   elif a<b:R=a+4;T=8*p;g=R;c=R;v=divmod(x,y)
   else:
    B=b+1;K=a-b+1;R=a+4;T=B+8*p;g=2*B+2*K*(3*B+1)+2*b+3;v=divmod(x,y);c=3+bits(v[0])+bits(v[1])
  elif op=='shr':
   far=b>bits(a);lo=0 if b==1 else 1<<(b-1)
   R=1 if far else max(1,a-lo);T=4*bits(2*(a+2));g=1 if far else b+R;v=x>>y;c=bits(v)
  elif op=='and':R=min(a,b);T=4*p;g=R+1;v=x&y;c=bits(v)
  else:raise ValueError(op)
  self.pay(a+b+R+T+g,c,op);return v
 def call(self,d,args):
  de=self.defs[d];env={d+'.'+p:a for p,a in zip(de['parameters'],args)}
  if 'rules'in de:
   for row in de['rules']:
    pat=row['patterns'][0]
    if pat[0]=='var' or isinstance(args[0],Tag) and args[0]==Tag(pat[1],pat[2]):return self.site(d,row['body'],{})
   raise ValueError('unmatched')
  return self.site(d,de['root'],env)
 def site(self,d,s,env):
  z=self.defs[d]['sites'][s];op=z[0]
  def ev(k):return self.site(d,k,env)
  if op=='literal':self.pay(1,0);return constants[z[1]]
  if op=='local':self.pay(1,0);return env[z[1]]
  if op=='let':v=ev(z[1]);return self.site(d,z[2],env|{d+'.'+s:v})
  if op=='prim':return self.prim(z[1],*(ev(k) for k in z[2]))
  if op=='get':
   v,i=ev(z[1]),ev(z[2]);self.pay(h(v)+h(i)+1,0)
   return v[i] if tup(v) and nat(i) and i<len(v) else NONE
  if op=='length':
   v=ev(z[1]);self.pay(1+bits(len(v)),bits(len(v))) if tup(v) else self.pay(h(v)+1,0)
   return len(v) if tup(v) else NONE
  if op=='case_of':
   v=ev(z[1])
   if isinstance(v,Tag) and v[0]==z[2]:
    for alt,k in z[3]:
     if alt==v[1]:return ev(k)
   return NONE if z[4] is None else ev(z[4])
  if op=='call':
   args=[ev(k) for k in z[2]];self.pay(1,0);return self.call(z[1],args)
  raise ValueError(op)
 def run(self,x):
  self.pay(1,0);return self.call('check',[tupleize(x)])
p=build();mu={k:z for k,_,_,_,z in mutants()};pred={}
for l in (base/'CORPUS.jsonl').open():
 x=json.loads(l)
 if x['data'] is None:continue
 meter=Meter(mu.get(x['key'],p));v=meter.run(x['data'])
 result='prime' if v==Tag('prime',0) else 'not-shown' if v==Tag('not-shown',0) else 'other'
 assert x['expected']==result,(x['key'],result)
 pred[x['key']]=[result,*meter.total,meter.ndiv,*meter.division,meter.count]
with (base/'FULL-PRICE-PREDICTED.tsv').open('w') as f:
 print('key\tresult\twork\tconstruction\tdivision_count\tdivision_work\tdivision_construction\tcommits',file=f)
 for k,z in pred.items():print(k,*z,sep='\t',file=f)
match=0;diff=[]
for l in (base/'RUNS.jsonl').open():
 r=json.loads(l)
 if r['reference_status'] not in ('prime','not-shown'):continue
 a=[r['reference_status'],*r['reference']['paid'],r['reference']['ndiv'],*r['reference']['div']]
 b=pred[r['key']][:-1]
 if a==b:match+=1
 else:diff.append((r['key'],a,b))
print('conditional predictions',len(pred),'actual exact component match',match,'differences',diff)
