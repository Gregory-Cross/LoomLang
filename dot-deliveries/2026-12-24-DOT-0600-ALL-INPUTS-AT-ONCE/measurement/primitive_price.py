"""Exact comparator primitive subtotal, independent of evaluator execution."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def bits(x):return max(1,x.bit_length())
def price(n,cs):
 N=1<<n
 cols=[]
 for i in range(n):
  h=1<<i;v=((1<<h)-1)<<h;span=2*h
  while span<N:v|=v<<span;span*=2
  cols.append(v)
 W=C=0
 for i,j in cs:
  x,y=cols[i],cols[j];a,b=map(bits,(x,y));p=bits(2*(a+b+2))
  lo,hi=x&y,x|y
  W+=4*(a+b)+8*p+2;C+=bits(lo)+bits(hi)
  cols[i],cols[j]=lo,hi
 return W,C
if __name__=='__main__':
 print('id\tn\ts\tpacked_primitive_W\tpacked_primitive_C\tscalar_primitive_W\tscalar_primitive_C')
 for d in map(json.loads,(HERE/'NETWORKS.jsonl').read_text().splitlines()):
  n,c=d['n'],d['c'];w,k=price(n,c);N=1<<n
  print(d['id'],n,len(c),w,k,42*N*len(c),2*N*len(c),sep='\t')
