"""Deterministic sequence oracle and measured E3-AST prices."""
import random,collections,heapq,json,hashlib,time,sys,csv,pathlib
from structures import *
sys.setrecursionlimit(30000)
seed=42720261223
total=collections.Counter()
def check(kind,actual,expected):
 assert actual==expected,(kind,actual,expected)
 total[kind]+=1
def op(name,*args):
 o,p=run(name,*args);total['paid_events']+=p[2];return o
# Four independent structures per sequence, interleaving ops.
for seq in range(2000):
 rng=random.Random(seed+seq)
 q=((),());qp=collections.deque(); hp=(); pyh=[]; m=();pym={}; s=();pys=set()
 for step in range(24):
  k=rng.randrange(32);v=rng.randrange(1000);branch=rng.randrange(8)
  if branch==0: q=op('queue_push',q,k);qp.append(k)
  elif branch==1:
   out=op('queue_pop',q)
   if qp:check('qpop',out[0],qp.popleft());q=out[1]
   else:check('qempty',out,())
  elif branch==2:hp=op('heap_push',hp,k);heapq.heappush(pyh,k)
  elif branch==3:
   out=op('heap_pop',hp)
   if pyh:check('hpop',out[0],heapq.heappop(pyh));hp=out[1]
   else:check('hempty',out,())
  elif branch==4:m=op('map_insert',m,k,v);pym[k]=v
  elif branch==5:check('lookup',op('map_get',m,k),(pym[k],) if k in pym else ())
  elif branch==6:s=op('set_add',s,k);pys.add(k)
  else:check('member',op('set_has',s,k),int(k in pys))
  # End-to-end invariants and in-order value equivalence after every op,
  # independent queue/heap content extraction.
  def unlist(l):
   out=[]
   while l:out.append(l[0]);l=l[1]
   return out
  def scanheap(h):
   return [] if not h else [h[0]]+scanheap(h[2])+scanheap(h[3])
  check('queue_values',unlist(q[0])+unlist(q[1])[::-1],list(qp))
  check('heap_values',sorted(scanheap(hp)),sorted(pyh))
  check('map_values',entries(m),sorted(pym.items()))
  check('set_values',entries(s),[(k,1) for k in sorted(pys)])
 check('queue_invariant',op('queue_ok',q),1)
 check('heap_invariant',op('heap_ok',hp),1)
 check('map_invariant',op('map_ok',m),1)
 check('set_invariant',op('set_ok',s),1)
 if (seq+1)%100==0: print('completed',seq+1,flush=True)
print(json.dumps(dict(sequences=2000,steps=24,seed=seed,counts=total),sort_keys=True),flush=True)
