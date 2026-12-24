"""Independent enumeration of attainable result widths vs PAGE I-c S.
S is header/row-level approximation, so aggregate all sign choices in row."""
import sys
sys.path.insert(0,'model')
from generate import calc,bits
from collections import defaultdict
from itertools import product
def S(row,a,b):
 m=max(a,b)
 if row in ('iadd.sum','isub.sum'):return {a+1} if a==b>=2 else {m,m+1}
 if row in ('iadd.difference','isub.difference'):return set(range(1,max(1,a-1)+1)) if a==b else set(range(1,m+1)) if abs(a-b)==1 else {m-1,m}
 if row=='imul.integer':return {1,m} if min(a,b)==1 else {a+b-1,a+b}
 if row=='idivmod.short-negative':return set(range(5,b+5)) if a==b-1 else {b+3,b+4}
 if row=='idivmod.funded':return {a+4} if b==1 else set(range(max(5,a-b+4),a+5))
 if row=='idivmod.funded-negative':return {a+4} if b==1 else set(range(5 if a==b else 6 if a==b+1 else a-b+4,(a+5 if a<=2*b-3 else a+4)+1))
 return None
actual=defaultdict(set)
for x,y in product(range(-127,128),repeat=2):
 for op in ('iadd','isub','imul','idivmod'):
  z,w,c,row=calc(op,x,y);a,b=bits(x),bits(y)
  if S(row,a,b) is not None:actual[row,a,b].add(c)
holes=[];bad=[]
for (row,a,b),v in sorted(actual.items()):
 want=S(row,a,b)
 if not v<=want:bad.append((row,a,b,sorted(v-want)))
 if v!=want:holes.append((row,a,b,sorted(want-v)))
print('groups',len(actual),'actual not contained',bad,'extra conservative widths',holes)
