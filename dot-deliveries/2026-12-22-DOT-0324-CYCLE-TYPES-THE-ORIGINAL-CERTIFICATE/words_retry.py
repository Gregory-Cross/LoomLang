"""Separate memory-efficient witness reconstruction; original proof independent."""
import sys
from functools import lru_cache
from check_original import *
maps,_,_=mapsets()
@lru_cache(None)
def pred(r):
 if len(r)==1:return roots(r[0])
 src=pred(r[:-1]);out={};op=r[-1]
 for s in src:
  for key,lay in maps[op].items():
   t=move(s,key)
   if inside(t) and t not in out:out[t]=(s,lay)
 return out

def actual_word(r,s):
 if len(r)==1:return roots(r[0])[s]
 p,lay=pred(r)[s];return wrap(lay[0],lay[1],actual_word(r[:-1],p),lay[2])
def check(lam):
 r=recipe(lam);ones=lam.count(1)
 if r:
  s=next(s for s in pred(r) if goal([s]));v=actual_word(r,s)
 else:v=()
 v=v+tuple(range(len(v),len(v)+ones));assert cycle_lengths(v)==lam and inv(v)==maj(v),(lam,v)
 return inv(v)
count=0
for n in range(1,int(sys.argv[1])+1):
 for lam in parts(n):check(lam);count+=1
 print(n,count,flush=True)
for lam in ((3,)*17,(2,)*20+(3,)*3,(61,),(2,3,5,9,14,30),(7,)*9,(2,2,3,3,3)+(4,)*11):print('large',sum(lam),check(lam),flush=True)
