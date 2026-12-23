"""Independent enumerator and checker for actual Lean program results.
No imports of Lean implementation. Direct cycle traversal, inversion & major count.
"""
import ast,sys,pathlib,collections
P=pathlib.Path
# Multiplicity vector enumeration, not recursion over sorted part positions.
def partitions(n):
 def rec(k,remaining,p):
  if k==0:
   if remaining==0:yield tuple(p)
   return
  for count in range(remaining//k+1):
   yield from rec(k-1,remaining-count*k,[k]*count+p)
 return sorted(rec(n,n,[]))
def inv(w):return sum(w[i]>w[j] for i in range(len(w)) for j in range(i+1,len(w)))
def maj(w):return sum(i for i in range(1,len(w)) if w[i-1]>w[i])
def cycles(w):
 n=len(w);assert sorted(w)==list(range(1,n+1));unseen=set(range(1,n+1));ls=[]
 while unseen:
  a=min(unseen);v=a;c=0
  while v in unseen:unseen.remove(v);v=w[v-1];c+=1
  assert v==a;ls.append(c)
 return tuple(sorted(ls))
EXPECTED={p for n in range(1,15) for p in partitions(n)}
assert len(EXPECTED)==507
if __name__=="__main__":
 if sys.argv[1]=='make':
  P(sys.argv[2]).write_text(''.join(','.join(map(str,p))+'\n' for p in sorted(EXPECTED,key=lambda p:(sum(p),p))))
  print('partitions',len(EXPECTED))
 elif sys.argv[1]=='check':
  rows={};counts=collections.Counter()
  for line in P(sys.argv[2]).read_text().splitlines():
   p,w=map(ast.literal_eval,line.split('\t'));p=tuple(p);assert p not in rows and p in EXPECTED
   assert all(type(x)==int for x in w) and len(w)==sum(p) and cycles(w)==p,(p,w)
   assert inv(w)==maj(w),(p,w)
   # Additional invariant: each prefix is a consecutive interval.
   for k in range(1,len(w)+1):assert max(w[:k])-min(w[:k])+1==k
   rows[p]=w;counts[sum(p)]+=1
  assert set(rows)==EXPECTED,(len(rows),EXPECTED-set(rows))
  print('checked actual Lean words',len(rows));print('per n',sorted(counts.items()));print('all cycle, permutation, inv=maj and prefix-interval checks passed')
  # Every certificate is parsed as data, not eval; tests ensure wrong values fail.
  w=rows[(2,3)];bad=w[:];bad[0]=bad[1]
  try:cycles(bad)
  except AssertionError:print('control duplicate label refused')
  else:raise AssertionError('duplicate label passed')
  assert cycles(list(range(1,6))) != (2,3); print('control wrong cycle type refused')
  assert inv([3,1,2])!=maj([3,1,2]);print('control inv/maj discrepancy refused')
 else:raise ValueError('mode')
