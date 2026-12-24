import json,copy,pathlib,sys
from reader_cases_stub import base
def raw(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def depth(b):
 q=False;d=m=0
 for c in b:
  if c==34:q=not q
  elif not q and c in (91,123):d+=1;m=max(d,m)
  elif not q and c in (93,125):d-=1
 return m
def make():
 for n in (7999999,8000000,8000001):
  d=base();d['start']='text-'+str(n);b=raw(d);yield d['start'],b+b' '*(n-len(b))
 patterns={}
 for k in range(16,36):
  for leaf in (['var','x'],['con','option',1,[]]):
   d=base();p=copy.deepcopy(leaf)
   for _ in range(k):p=['con','option',1,[p]]
   d['program']['definitions']['f']={'parameters':['p'],'sites':{'a':['literal','x'],'b':['literal','z']},'rules':[{'patterns':[p],'body':'a'},{'patterns':[['var','y']],'body':'b'}]}
   n=depth(raw(d))
   if n in (63,64,65):patterns.setdefault(n,d)
 for n in (63,64,65):
  d=patterns[n];d['start']='depth-'+str(n);b=raw(d);assert depth(b)==n;yield d['start'],b
 for n in (99999,100000,100001):
  d=base();d['start']='offered-walk-'+str(n);d['pool']['tuple']=['tuple',['x']*(n-1)];d['admissions']['h']='tuple';yield d['start'],raw(d)
 for n in (99999,100000,100001):
  d=base();d['start']='reserved-labels-'+str(n)
  # Exactly n distinct catalogue naturals including existing x,z.
  for i in range(2,n):d['pool']['v'+str(i)]=i
  d['builtin_pool']=list(d['pool']);yield d['start'],raw(d)
 for n in (99999,100000,100001):
  d=base();d['start']='reserved-grounds-'+str(n);d['pool']['bad']=['case','unlisted',1,0,'x'];d['pool']['tuple']=['tuple',['bad']*n];d['builtin_pool']=['tuple'];yield d['start'],raw(d)
  if n==100000:d['start']='reserved-plus-grant';d['grant']={};yield d['start'],raw(d)
 for k in ('declared','reference'):
  d=base();d['start']='dot-choice-'+k
  if k=='declared':d['declarations']=[['.',1]]
  else:d['program']['definitions']['d']['sites']={'r':['case','.',0,'a'],'a':['literal','x']}
  yield d['start'],raw(d)
if __name__=='__main__':
 p=pathlib.Path(sys.argv[1]);p.mkdir(exist_ok=True)
 for k,b in make():(p/(k+'.json')).write_bytes(b)
