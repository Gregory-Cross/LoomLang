"""Printed frontier: repetition n=6607 fits 10M work, nothing larger tried fits; Hamming s."""
import random
from lib import *
from big import ham
def rep(n):o=(1,)*n;return (n,(o,),n,0,((1,),o),((0,)*n,o))
def cost(n):a=fast([rep(n)],'p',None,10**7)[0];return a
print('6607',cost(6607)[:4],'6608',cost(6608)[0])
r=random.Random(5);T=sorted({8191,8192,16384,32768,65535,65536,71942}|{r.randrange(6609,71943) for _ in range(60)})
print('larger n tried',len(T),'fit:',[n for n in T if not cost(n)[0].startswith('stop')])
T=sorted({4096,6606}|{r.randrange(2,6607) for _ in range(40)});print('smaller n tried',len(T),'not accepted:',[n for n in T if cost(n)[0]!='code0'])
for s in (2,3,4,5,6,7):
    M,n=ham(s);H=[sum((i>>b&1)<<(i-1) for i in range(1,n+1)) for b in range(s-1,-1,-1)];w=((1,)+(0,)*(len(M)-1),vec(M[0],n))
    print('Hamming',s,n,'strong',fast([(n,tuple(vec(g,n) for g in M),3,2,w,strong(H,n,1,1))],'p',None,10**7)[0][:4],'plain',fast([plain(M,n,3,w)],'p',None,10**7)[0][:4] if s<5 else '-')
