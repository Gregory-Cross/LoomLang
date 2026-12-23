"""Independent tiny paper projection of specifically cited Run/Price rows, not Lean."""
import itertools,json
from dataclasses import dataclass
@dataclass(frozen=True)
class Outcome:
 end:tuple
 paid:tuple
 left:tuple
def run(program,k,σ='none',entry=1,flip=False):
 w,c=k;W,C=0,0
 def stop(kind,*a):return Outcome((kind,*a),(W,C),(w,c))
 def event(s,visit,price):
  nonlocal w,c,W,C
  a,b=price
  if s=='entry' and σ=='before':return stop('interrupt','before',(0,0))
  if w<a or c<b:
   axis='W' if w<a else 'C'
   if flip:axis='C' if axis=='W'else'W'
   return stop('cut',axis,s,visit,(w,c))
  if s=='entry' and σ=='hold':return stop('interrupt','hold',price)
  w-=a;c-=b;W+=a;C+=b
  if s=='entry' and σ=='commit':return stop('interrupt','commit',(0,0))
  return None
 o=event('entry',1,(entry,0))
 if o:return o
 if program=='invalid':return stop('malformed')
 if program=='failed':return stop('failed',0,(1,))
 if program=='loop':
  for v in itertools.count(1):
   o=event('r',v,(1,0))
   if o:return o
   o=event('call',v,(1,0))
   if o:return o
 if program=='extra':
  o=event('init',1,(1,0))
  if o:return o
 if program=='tuple':
  o=event('t',1,(1,1))
  return o or stop('returned',())
 o=event('r',1,(1,0))
 if o:return o
 return stop('returned',0 if program=='constant' else 1)
def holds(o,k,e,p,fault='none'):
 covers=all(x>=y for x,y in zip(k,p)) if fault!='or_cover'else any(x>=y for x,y in zip(k,p))
 if covers:
  return (fault=='omit_result' or o.end==e) and (fault=='omit_debit' or o.paid==p) and k==tuple(x+y for x,y in zip(p,o.left))
 return o.end[0]=='cut' and ((o.end[1]=='W'and k[0]<p[0]) or(o.end[1]=='C'and k[1]<p[1]))
K=list(itertools.product(range(9),range(4)))
E=('returned',1);P=(2,0)
def check(name,program,e,p,σ='none',fault='none',entry=1,flip=False):
 failures=[]
 for k in K:
  o=run(program,k,σ,entry,flip);assert k==tuple(a+b for a,b in zip(o.paid,o.left))
  if not holds(o,k,e,p,fault):failures.append((k,o.__dict__))
 print(json.dumps(dict(name=name,grants=len(K),failures=len(failures),first=failures[0]if failures else None)))
 return len(failures)
assert check('identity','identity',E,P)==0
assert check('wrong-constant','constant',E,P)>0
assert check('wrong-diverging','loop',E,P)>0
assert check('wrong-price-extra-read','extra',E,P)>0
assert check('extra-correct-price','extra',E,(3,0))==0
assert check('malformed-not-admitted','invalid',('malformed',),(1,0))==0
assert check('rule-failure','failed',('failed',0,(1,)),(1,0))==0
assert check('beforeQuote','identity',('interrupt','before',(0,0)),(0,0),'before')==0
assert check('commit','identity',('interrupt','commit',(0,0)),(1,0),'commit')==0
assert check('hold','identity',('interrupt','hold',(1,0)),(0,0),'hold')>0
assert check('tuple-cost','tuple',('returned',()),(2,1))==0
# Each candidate p has full grant k=(8,3); no hold Behaves witness in finite p grid.
possible=[]
for p in itertools.product(range(7),range(3)):
 o=run('identity',(8,3),'hold')
 if all(holds(run('identity',k,'hold'),k,o.end,p) for k in K):possible.append(p)
assert not possible
print(json.dumps(dict(name='hold-no-candidate',candidates=21,accepted=possible)))
# Five primary faults plus an equivalent redundant deletion.
assert check('F1 omit result accepts wrong', 'constant',E,P,fault='omit_result')==0
assert check('F2 OR covers', 'identity',E,P,fault='or_cover')>0
assert check('F3 wrong literal', 'constant',E,P)>0
assert check('F4 entry fee2', 'identity',E,P,entry=2)>0
assert check('F5 flip refusal axis', 'identity',E,P,flip=True)>0
assert check('F6 equivalent remove debit only', 'identity',E,P,fault='omit_debit')==0
assert check('F6 wrong price still refused', 'extra',E,P,fault='omit_debit')>0
