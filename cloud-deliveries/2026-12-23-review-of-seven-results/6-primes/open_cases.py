"""The three undecided damaged programs, mmul s60, zero := u with u = two, three, four (the product 0*b is answered by u).
Reduction (REVIEW.md, section 3): a composite n is accepted with a true list of rows only if n is odd, a square p^2 divides n, u^(p-1) = 1 mod p^2,
u^((n-1)/2^(j+1)) = 1 mod n for some j >= 1 with 2^(j+1) | n-1, and u^((n-1)/(q 2^(j+1))) != 1 mod n for every odd prime q | n-1.
Search over n = p^2 k. Planted: without the last condition there must be hits."""
import sys,time
def factor(m):
    out=[];d=3
    while m%2==0: m//=2
    while d*d<=m:
        if m%d==0:
            out.append(d)
            while m%d==0: m//=d
        d+=2
    if m>1: out.append(m)
    return out
t=time.time()
print('p < 10^6, u, u^(p-1)=1 mod p^2:',[(u,p) for u in(2,3) for p in range(3,10**6,2) if p%u and pow(u,p-1,p*p)==1 and all(p%d for d in range(3,int(p**.5)+1,2))])
for u,p,K in((3,11,400001),(2,1093,60001),(2,3511,60001),(4,1093,60001),(4,3511,60001)):
    weak=0;hit=[]
    for k in range(1,K,2):
        n=p*p*k
        if n%3==0 and u==3 or pow(u,n-1,n)!=1: continue
        j=1
        while (n-1)%2**(j+1)==0:
            e=(n-1)//2**(j+1)
            if pow(u,e,n)==1:
                weak+=1
                if all(pow(u,e//q,n)!=1 for q in factor(n-1)): hit.append((n,j))
            j+=1
    print('u',u,'p',p,'n <',p*p*K,'| pass without the last condition:',weak,'| pass all:',hit[:5],'| s',round(time.time()-t))
