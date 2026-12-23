"""Both finite table searches. Not imported by either checker."""
from guard_io import *
import kernel_a as A
import kernel_b as B
def as_tuple(D):
 def shape(s):
  if s[0]=="n":return tuple(s)
  if s[0]=="t":return ("t",tuple(as_tuple(x) for x in s[1]))
  return ("c",s[1],s[2],as_tuple(s[3]))
 tree(D,LIMIT_VALUE)
 return tuple(sorted(map(shape,D),key=repr))
def build_a(raw):
 doc=loads(raw);premise(doc);A.reset();args=A.start_args(doc);d=doc["program"]["entry"]
 E=A.Engine(doc);T={};active=set()
 def rec(f,a):
  A.charge_shape(a)
  key=(f,a)
  if key in active:raise A.Unknown("no decreasing finite rank")
  if key in T:return T[key]
  if len(T)+len(active)>=LIMIT_STATES or len(active)>64:raise A.Unknown("table/depth cap")
  active.add(key);ranks=[]
  def look(g,b):
   r,s=rec(g,b);ranks.append(r);return s
  s=E.definition(f,a,look);r=max(ranks,default=-1)+1
  active.remove(key);T[key]=(r,s);return r,s
 root=rec(d,args)[1];z=A.overall(doc,root)
 table=[dict(definition=f,args=a,rank=r,summary=s) for (f,a),(r,s) in T.items()]
 c=pack(raw,d,args,table,dict(prefix=z["prefix"],result_width=z["result_width"]))
 tree(c);return c
def build_b(raw):
 doc=loads(raw);premise(doc);B.reset();args=B.start_domain(doc);d=doc["program"]["entry"]
 T,root=B.make(doc,d,args);pref,w=B.bound(doc,root)
 table=[dict(definition=f,args=tuple(as_tuple(v) for v in a),rank=r,summary=(as_tuple(s[0]),s[1],s[2])) for (f,a),(r,s) in T.items()]
 c=pack(raw,d,tuple(as_tuple(v) for v in args),table,dict(prefix=pref,result_width=w))
 tree(c);return c
