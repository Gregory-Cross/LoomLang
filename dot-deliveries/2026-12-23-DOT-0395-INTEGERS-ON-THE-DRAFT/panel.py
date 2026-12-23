import json,pathlib,hashlib,base64,lzma,itertools,collections,sys
from fractions import Fraction
from math import gcd
from model import *
from build_library import folder
P=pathlib.Path('.')
def load(p):return json.loads((P/p).read_text())
old,new=load('OLD-LIBRARY.json'),load('LIBRARY.json')
NONE=Case('option',0,())
def toz(a):return z(a)
def fromz(a):return a.v if a.j==0 else -a.v-1
def frac(x):x=Fraction(x);return z(x.numerator),x.denominator
def unfrac(x):return Fraction(fromz(x[0]),x[1])
def cmp(a,b):return Case('order',0 if a<b else 1 if a==b else 2,())
def euclid(a,b):
 if not b:return 0,a
 # independent host arithmetic: quotient/remainder with positive modulus, flip quotient
 q,r=divmod(a,abs(b));return (q if b>0 else -q),r
def oracle(op,x):
 if op=='fromnat':return z(x[0])
 if op=='neg':return z(-fromz(x[0]))
 if op=='size':return abs(fromz(x[0]))
 if op=='power':return z(fromz(x[0])**x[1])
 if op=='frac_read':
  a,b=x[0];return Case('qout',0,frac(Fraction(fromz(a),b))) if b else Case('qout',1,())
 if op.startswith('frac_'):
  a,b=map(unfrac,x)
  if op=='frac_cmp':return Case('qout',0,cmp(a,b)) # verify against prior source
  if op=='frac_div' and not b:return Case('qout',1,())
  f={'frac_add':lambda:a+b,'frac_sub':lambda:a-b,'frac_mul':lambda:a*b,'frac_div':lambda:a/b}[op]
  return Case('qout',0,frac(f()))
 a,b,*rest=map(fromz,x)
 if op=='add':return z(a+b)
 if op=='sub':return z(a-b)
 if op=='mul':return z(a*b)
 if op=='cmp':return cmp(a,b)
 if op=='div':return tuple(map(z,euclid(a,b)))
 if op=='gcd':return z(gcd(a,b))
 if op=='check':return int(tuple(rest)==euclid(a,b))
 raise ValueError(op)
def cases():
 for op in ('add','sub','mul','cmp','div','gcd'):
  for a,b in itertools.product(range(-14,15),repeat=2):yield op,(z(a),z(b)),None,'small'
 for a in range(-50,51):
  for op in ('neg','size'):yield op,(z(a),),None,'small'
 for a in range(0,101):yield 'fromnat',(a,),None,'small'
 for a,n in itertools.product(range(-8,9),range(9)):yield 'power',(z(a),n),None,'small'
 for a,b in itertools.product(range(-8,9),repeat=2):
  q,r=euclid(a,b)
  for rr in (r,r+1):yield 'check',tuple(map(z,(a,b,q,rr))),None,'check'
 for a,b in itertools.product(range(-10,11),range(0,8)):yield 'frac_read',((z(a),b),),None,'fraction'
 for op in ('frac_add','frac_sub','frac_mul','frac_div'):
  for a,b in itertools.product(range(-5,6),repeat=2):yield op,(frac(Fraction(a,3)),frac(Fraction(b,5))),None,'fraction'
 for w in (1,2,4,8,16,32,64,128):
  a=(1<<w)-1;b=max(1,(1<<(w-1))+1)
  for sa,sb in itertools.product((-1,1),repeat=2):
   for op in ('add','sub','mul','cmp','div','gcd'):yield op,(z(sa*a),z(sb*b)),None,'w'+str(w)
 for op in ('add','sub','mul','cmp','div','gcd','neg','size','power'):
  ar=len(new['program']['definitions'][op]['parameters'])
  for bad in ((),Case('zrow',0,()),Case('zrow',1,())):
   yield op,tuple([bad]+[z(1) if op!='power' else 2]*(ar-1)),NONE,'bad'
 for bad in ((),Case('zrow',0,()),z(2)):yield 'power',(z(2),bad),NONE,'bad'
def result(d,v):
 m=Model(d,10_000_000)
 try:
  a=m.run(v);return {'status':'return','answer':show(a),'W':m.W,'C':m.C,'E':m.E,'rows':dict(m.rows),'work_by_row':dict(m.costs)}
 except (Cut,ValueError,RecursionError,TypeError,KeyError,AssertionError) as e:
  return {'status':'cut' if isinstance(e,Cut)else type(e).__name__,'reason':str(e)[:100],'W':m.W,'C':m.C,'E':m.E}
def serialize(v):
 if type(v)==int:return v
 if isinstance(v,Case):return ['c',v.ch,v.j,serialize(v.v)]
 return ['t',*[serialize(a) for a in v]]
def deserialize(v):
 if type(v)==int:return v
 if v[0]=='c':return Case(v[1],v[2],deserialize(v[3]))
 return tuple(map(deserialize,v[1:]))
def main():
 cache={};seen=set();native=[];stats=collections.Counter()
 with open('../model.jsonl','w')as out:
  for op,v,forced,group in cases():
   key=(op,v)
   if key in seen:continue
   seen.add(key)
   if op not in cache:cache[op]=wrap(old,op),wrap(new,op)
   expect=show(oracle(op,v) if forced is None else forced)
   a,b=[result(d,v)for d in cache[op]]
   i=len(seen)
   row=dict(id=i,op=op,args=serialize(v),expected=expect,old=a,new=b,group=group,match=b.get('answer')==expect)
   print(json.dumps(row,ensure_ascii=False),file=out,flush=True);stats[op]+=1
  print(len(seen),stats)
if __name__=='__main__':main()
