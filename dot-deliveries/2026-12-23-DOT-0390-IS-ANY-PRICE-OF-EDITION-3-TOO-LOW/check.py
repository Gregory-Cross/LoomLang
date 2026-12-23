import json,resource,itertools,collections,hashlib
from fractions import Fraction
from model import *
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
stats={};counter=collections.Counter();widths=collections.defaultdict(set);ratios=collections.defaultdict(dict);phase=collections.Counter()
def see(q,args):
 k=q['row'];counter[k]+=1
 assert q['actions']<=q['W'] and q['reserve']<=q['W'],(q,args)
 for key in ('actions','reserve'):
  r=Fraction(q['W'],q[key]);z=stats.setdefault(k,{})
  if key not in z or r>z[key][0]:z[key]=(r,args,q['W'],q[key])
  if r>2:ratios[k][key]=ratios[k].get(key,0)+1
def check_phase(q,x,y):
 w,c=q['W'],q['C'];a,b=bits(x),bits(y)
 for W in [w-1,w]:
  for C in [c-1,c]:
   if W<w:
    S=widthset(q['row'].split('.')[0],a,b);assert c in S;D={max(0,s-C) for s in S};assert max(0,c-C) in D
    phase['work_refusal']+=1
   elif C<c:
    assert q['size_actions']>0;phase['construction_refusal']+=1
   else:phase['commit']+=1
for x in range(256):
 for y in range(256):
  for op in ('add','sub'):
   q=arithmetic(op,x,y);see(q,[x,y]);widths[op,bits(x),bits(y)].add(q['C']);check_phase(q,x,y)
  see(compare(x,y),[x,y])
for (op,a,b),obs in widths.items():assert obs==widthset(op,a,b),(op,a,b,obs,widthset(op,a,b))
for j in range(256):
 see(length(j),[j])
 for i in range(256):see(get(j,i),[j,i])
for k in range(5):
 for hs in itertools.product(range(1,9),repeat=k):see(tuple_row(hs),list(hs))
for j in [8,16,64]:
 for h in range(1,9):see(tuple_row([h]*j),[j,h])
for h in range(1,9):
 see(case_row(h),[h]);see(wrong('length',h),[h])
 for k in range(1,9):
  # one argument compound h=1, union both orders; duplicates at 1 intentional as two kind patterns
  for op in ('add','sub','compare','get'):
   if h==1 or k==1:see(wrong(op,h,k),[h,k])
for k in ('top.entry','literal.read','local.read'):see(unit(k),[])
for arity in range(1,65):see(unit('call.ordinary'),[arity])
print(json.dumps({'counts':counter,'total':sum(counter.values()),'widthset_cells':len(widths),'arithmetic_phase_counts':phase,'max_ratios':{k:{m:{'ratio':str(v[0]),'witness':v[1],'W':v[2],'denominator':v[3]} for m,v in z.items()} for k,z in stats.items()},'strict_over_two':ratios},indent=2))
