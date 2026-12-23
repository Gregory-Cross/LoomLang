"""Second rule replay (peer independently authored transfer kernel).
Trusts only strict transport, B local rules and finite descending table; not A or proposer.
Allows larger sound price intervals, not smaller ones or invented result shapes.
"""
from guard_io import *
import kernel_b as K
def domain_b(D):
 def shape(s):
  if s[0]=="n":return tuple(s)
  if s[0]=="t":return ("t",tuple(domain_b(x) for x in s[1]))
  return ("c",s[1],s[2],domain_b(s[3]))
 tree(D,LIMIT_VALUE)
 return frozenset(map(shape,D))
def verify(raw,certificate):
 try:
  doc,root,T,claim=unpack(raw,certificate);K.reset()
  root=(root[0],tuple(domain_b(v) for v in root[1]))
  if root!=(doc["program"]["entry"],K.start_domain(doc)):raise Refused("actual start argument")
  table={(f,tuple(domain_b(v) for v in a)):(r,(domain_b(s[0]),s[1],s[2])) for (f,a),(r,s) in T.items()}
  if len(table)!=len(T):raise Refused("duplicate translated row")
  E=K.Kernel(doc);checked={};deps={}
  for key,(r,s) in sorted(table.items(),key=lambda kv:kv[1][0]):
   use=set()
   def look(f,a):
    K.cost(a)
    k=(f,a)
    if k not in checked or table[k][0]>=r:raise Refused("missing/nondecreasing child")
    use.add(k);return checked[k]
   z=E.body(*key,look)
   if not K.within(z,s):raise Refused("B row narrower than recomputation or wrong results")
   checked[key]=s;deps[key]=use
  if root not in checked:raise Refused("root not present")
  seen=set();todo=[root]
  while todo:
   k=todo.pop()
   if k in seen:continue
   seen.add(k);todo.extend(deps[k])
  if seen!=set(checked):raise Refused("unreachable row")
  p,w=K.bound(doc,checked[root]);q=claim["prefix"];t=claim["result_width"]
  if not all(a<=b for a,b in zip(q[0],p[0])) or not all(a>=b for a,b in zip(q[1],p[1])):raise Refused("B top interval too small")
  if w is None and t is not None or w is not None and (t is None or t[0]>w[0] or t[1]<w[1]):raise Refused("B top width")
  return "CONDITIONAL",CONDITION
 except (K.Unknown,Cap,MemoryError,RecursionError) as e:return "UNKNOWN",str(e) or type(e).__name__
 except (Refused,KeyError,ValueError,TypeError,IndexError,AttributeError) as e:return "REFUSED",str(e)
