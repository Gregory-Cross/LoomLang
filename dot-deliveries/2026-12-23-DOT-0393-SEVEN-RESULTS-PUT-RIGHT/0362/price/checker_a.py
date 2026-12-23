"""Canonical original rule replay: independent of search, shares A transfer rules with A proposer.
No PASS without explicit admission condition. No import of proposer or kernel B.
"""
from guard_io import *
import kernel_a as K
def verify(raw,certificate):
 try:
  doc,root,T,claim=unpack(raw,certificate);K.reset()
  if root!=(doc["program"]["entry"],K.start_args(doc)):raise Refused("actual start argument")
  E=K.Engine(doc);checked={};deps={}
  for key,(r,s) in sorted(T.items(),key=lambda kv:kv[1][0]):
   use=set()
   def look(f,a):
    K.charge_shape(a)
    k=(f,a)
    if k not in checked or T[k][0]>=r:raise Refused("missing/nondecreasing child")
    use.add(k);return checked[k]
   z=E.definition(*key,look)
   if z!=s:raise Refused("not canonical A row")
   checked[key]=z;deps[key]=use
  if root not in checked:raise Refused("root not present")
  seen=set();todo=[root]
  while todo:
   k=todo.pop()
   if k in seen:continue
   seen.add(k);todo.extend(deps[k])
  if seen!=set(checked):raise Refused("unreachable row")
  z=K.overall(doc,checked[root])
  if claim!={"prefix":z["prefix"],"result_width":z["result_width"]}:raise Refused("A top equation")
  return "CONDITIONAL",CONDITION
 except (K.Unknown,Cap,MemoryError,RecursionError) as e:return "UNKNOWN",str(e) or type(e).__name__
 except (Refused,KeyError,ValueError,TypeError,IndexError,AttributeError) as e:return "REFUSED",str(e)
