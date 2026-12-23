"""Statements of GROWTH.md on numbers. nodes(p): number of nodes of the whole certificate tree (equal children counted each time)."""
import math,spec
from functools import lru_cache
M=200000;s=bytearray([1])*(M+1);s[0]=s[1]=0
for i in range(2,int(M**.5)+1):
    if s[i]: s[i*i::i]=bytes(len(range(i*i,M+1,i)))
P=[i for i in range(M+1) if s[i]]
@lru_cache(None)
def tree(p):                       # nodes, depth
    if p==2: return 1,0
    c=[tree(q) for q,_ in spec.factor(p-1)];return 1+sum(a for a,_ in c),1+max(b for _,b in c)
w=[(tree(p)[0]-(2*math.log2(p)-1),p) for p in P];print('primes up to',M,':',len(P),'| largest of nodes-(2 log2 p - 1):',max(w),'(must be <= 0)')
print('planted bound nodes <= log2 p fails for',sum(tree(p)[0]>math.log2(p) for p in P),'primes')
print('bits <= 2 log2 n, n<=M:',all(n.bit_length()<=2*math.log2(n)+1e-9 for n in range(2,M)))
print('child <= (p-1)/2 for p>3:',all(q<=(p-1)//2 for p in P if p>3 for q,_ in spec.factor(p-1)))
print('distinct factors <= log2(p-1):',all(len(spec.factor(p-1))<=math.log2(p-1)+1e-9 for p in P if p>2))
print('100 digits: bits',(10**99).bit_length(),'to',(10**100-1).bit_length(),'| scale E4, E3 in 10^9:',round(5257178*(333/61)**3/1e9,2),round(9011333*(333/31)**3/1e9,1))
import csv,sys
if len(sys.argv)>1:
    for r in csv.DictReader(open(sys.argv[1]+'/PRICE-TABLE.tsv'),delimiter='\t'):
        n=int(r['n']);assert int(r['digits'])==len(str(n)) and int(r['bits'])==n.bit_length(),r
        if r['E3_W']: print(n,'W/B^3',round(int(r['E3_W'])/n.bit_length()**3),'W/B^4',round(int(r['E3_W'])/n.bit_length()**4,1),end='; ')
    print()
