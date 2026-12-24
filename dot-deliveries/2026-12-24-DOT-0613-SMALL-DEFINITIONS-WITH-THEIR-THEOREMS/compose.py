"""Two new caller programs, with a name collision and simple chained option use."""
import json,sys
from drawer import install,intern
from native import empty,start,run
def composed(which):
 d=empty()
 # Existing name collision: a constant unrelated definition must not be overwritten.
 d['program']['definitions']['bit']={'parameters':['z'],'root':'s0','sites':{'s0':['literal',intern(d['pool'],99)]}}
 choices=('bit','mask','mul') if which==1 else ('eq','quotient','remainder')
 names=[]
 for k in choices:d,n=install(d,k);names.append(n)
 assert d['program']['definitions']['bit']['sites']['s0'][1] in d['pool']
 s={'s0':['tuple',[]]}
 for k,n in zip(choices,names):
  i=len(s);r='s'+str(i);args=[]
  s[r]=['call',n,args];s['s0'][1].append(r)
  # Use same two tuple fields in each binary call; unary mask reads second.
  for j in ([1] if k=='mask' else [0,1]):
   q='s'+str(len(s));a='s'+str(len(s)+1);b='s'+str(len(s)+2)
   s[q]=['get',a,b];s[a]=['local','main.x'];s[b]=['literal',intern(d['pool'],j)];args.append(q)
 d['program']['definitions']['main']={'parameters':['x'],'root':'s0','sites':s}
 return d,names
if __name__=='__main__':
 for i in (1,2):
  p,n=composed(i);assert n[0]=='bit_1' if i==1 else n[0]=='eq'
  d=start(p,[13,3]);r=run(d,*sys.argv[1:]);print(json.dumps(dict(program=i,names=n,**r)),flush=True)
