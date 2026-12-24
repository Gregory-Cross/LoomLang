"""Independently check the target polynomials of the frozen textbook fixtures (not from their squares)."""
import json,sys
from collections import defaultdict
r={x['name']:x for x in json.load(open(sys.argv[1]))}
def term(n, *vs):
 e=[0]*n
 for i in vs:e[i]+=1
 return tuple(e)
def target(name):
 n,D,P,*_=r[name]['data']; return n,D,{tuple(e):a-b for e,(a,b) in P}
for n,name in [(3,'mean-three'),(5,'five-var-variance')]:
 expected={term(n,i,i):n-1 for i in range(n)}
 expected.update({term(n,i,j):-2 for i in range(n) for j in range(i+1,n)})
 assert target(name)==(n,n*n,expected);print(name,'direct mean-square-minus-square-of-mean numerator PASS')
# lhs product of norms minus the square of the dot product: direct expansion, not witness generation.
expected=defaultdict(int)
for i in range(3):
 for j in range(3):
  expected[term(6,i,i,j+3,j+3)]+=1
  expected[term(6,i,i+3,j,j+3)]-=1
assert target('cauchy-three-pairs')==(6,1,{e:c for e,c in expected.items() if c});print('cauchy-three-pairs direct Cauchy-Schwarz difference numerator PASS')
