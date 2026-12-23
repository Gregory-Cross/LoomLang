"""Strict JSON structural alpha comparison: transform baseline identity cells ONLY."""
import json,pathlib
from template import NEUTRAL
def paths(rows):
 out=set()
 def walk(x,p):
  if isinstance(x,dict):
   for k,v in x.items():
    if any(m==k for m in NEUTRAL.values()):out.add(('key','/'.join(p)))
    walk(v,p+[k])
  elif isinstance(x,list):
   for v in x:walk(v,p+['*'])
  elif isinstance(x,str) and any(m in x for m in NEUTRAL.values()):out.add(('value','/'.join(p)))
 for r in rows:walk(r,[])
 return sorted(out)
def expected(rows,role,name,allowed):
 marker=NEUTRAL[role];allowed={tuple(x)for x in allowed}
 def walk(x,p):
  if isinstance(x,dict):
   ans={}
   for k,v in x.items():
    if k==marker:
     if ('key','/'.join(p))not in allowed:raise ValueError('unapproved dynamic key path')
     nk=name
    else:nk=k
    if nk in ans:raise ValueError('renamed key collision')
    ans[nk]=walk(v,p+[k])
   return ans
  if isinstance(x,list):return [walk(v,p+['*'])for v in x]
  if isinstance(x,str) and marker in x:
   if ('value','/'.join(p))not in allowed:raise ValueError('unapproved name path '+str(p))
   if x==marker:return name
   if role=='choice' and (p==['projection','result'] or p==['projection','failure','payload','arguments','*']) and x.startswith(marker+'.'):
    # This template has exactly one rendered case over a natural payload.
    return name+x[len(marker):]
   # Only exact qualified name components; never globally replace arbitrary text.
   parts=x.split('.')
   if marker not in parts:raise ValueError('not an identity component '+x)
   return '.'.join(name if v==marker else v for v in parts)
  return x
 return [walk(r,[])for r in rows]
def diff(a,b,p=()):
 if type(a)!=type(b):return {'path':list(p),'expected':str(a)[:200],'actual':str(b)[:200]}
 if isinstance(a,dict):
  if set(a)!=set(b):return {'path':list(p),'keys_expected':sorted(a),'keys_actual':sorted(b)}
  for k in sorted(a):
   d=diff(a[k],b[k],p+(k,))
   if d:return d
 elif isinstance(a,list):
  if len(a)!=len(b):return {'path':list(p),'length_expected':len(a),'length_actual':len(b)}
  for i,(x,y)in enumerate(zip(a,b)):
   d=diff(x,y,p+(i,))
   if d:return d
 elif a!=b:return {'path':list(p),'expected':str(a)[:200],'actual':str(b)[:200]}
 return None
