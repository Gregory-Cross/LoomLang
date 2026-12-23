"""Statement 1 on random programs. The first line of each pair was the reviewer's first idea; it is false."""
from random_check import *
n=t=0; first=[]; near=0
for seed in range(100000,116000):
    d=envelope(program(seed)); r=Run(d).go(); rho=max(room(x) for x in d["program"]["definitions"].values()); n+=1
    if 2*(r.peak-r.c)>rho*(r.w-r.c+1): first.append(seed)
    assert 2*r.peak<=rho*(r.w+1)+2*min(r.c,max(0,(r.w-1)/2)) or r.w==0
    W,C=d["grant"]["W"],d["grant"]["C"]; assert r.peak<=rho*(W+1)/2+min(C,(W-1)/2)
    t+=2*r.peak==rho*(r.w+1)+2*min(r.c,(r.w-1)/2) and r.w>9
print("programs",n,"none above rho*(w+1)/2 + min(c,(w-1)/2); reached with w>9 by",t)
print("the too sharp c + rho*(w-c+1)/2 is broken by seeds",first[:5],len(first))
