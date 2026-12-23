"""Both sides of each claimed frontier on my interpreter, then every later n in a window, W=C=10,000,000.
args: arm family; prints n outcome W C events at the two sides, and every later n that fits again."""
import sys
from own import *
from native_word import word
def parts(f,n):
    if f=='single':return(n,)
    if f=='ones':return(1,)*n
    if f=='twos':return(1,)*(n%2)+(2,)*(n//2)
    a=[];r=n;k=1
    while r: x=min(k,r);a.append(x);r-=x;k=k%5+1
    return tuple(sorted(a))
CL={('constructor','single'):775,('constructor','ones'):18159,('constructor','twos'):21102,('constructor','staircase'):202,('checker','single'):213,('checker','ones'):328,('checker','twos'):275,('checker','staircase'):304}
if __name__=='__main__':
    L=10**7
    for a in sys.argv[2:]:
        arm,f=a.split(':');pr=load(arm.upper()+'.json');lo=CL[arm,f]
        for n in range(lo,lo+int(sys.argv[1])):
            p=parts(f,n);r=run(pr,p if arm=='constructor' else (p,word(p)),L,L)
            if n<lo+2 or r[0]=='result': print(arm,f,n,r[0],*r[2:],sep='\t',flush=True)
        print(arm,f,'window to',n,sep='\t',flush=True)
