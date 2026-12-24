"""Independent bounded proof search for C(n) using available-natural sets."""
import sys,time,json
from functools import lru_cache
def bits(x):return max(1,x.bit_length())
def value_cap(b):
    L=1
    while (L+1)*(L+2)//2-1<=b:L+=1
    return (1<<L)-1
def binary(n):
    s=[1]; ans=[]
    for b in bin(n)[3:]:
        x=2*s[-1];ans.append((s[-1],s[-1],'+',x));s.append(x)
        if b=='1':
            ans.append((x,1,'+',x+1));s.append(x+1)
    return ans
def cost(path):return sum(bits(z) for a,b,op,z in path)
def solve(n):
    upper=binary(n); u=cost(upper); nodes=0; peak=0; failpasses=0
    lower=bits(n)*(bits(n)+1)//2-1
    if u==lower:return u,upper,nodes,peak,failpasses
    targetcost=bits(n); half=(n+1)//2
    # If need a larger maximum to enable final arithmetic, every new width up
    # to the half-target's width must have been produced, and no step can
    # jump a width. This lower bound is safe even if overshoot then subtract.
    halfwidth=bits(half)
    while u>lower:
        cap=value_cap(u-1)
        seen={};path=[]
        def DFS(S,rem):
            nonlocal nodes
            nodes+=1
            # n not held, final cost reserved.
            if rem<targetcost:return False
            M=S[-1]; L=bits(M)
            if L<halfwidth and rem < targetcost + halfwidth*(halfwidth+1)//2-L*(L+1)//2:return False
            if M<half and rem<targetcost+bits(M+1):return False
            old=seen.get(S,-1)
            if old>=rem:return False
            seen[S]=rem
            SS=set(S)
            # Test goal last step directly, including overshoot−smaller.
            for a in S:
                if n-a in SS:
                    path.append((a,n-a,'+',n));return True
                if a-n in SS:
                    path.append((a,a-n,'-',n));return True
            if rem<targetcost+2:return False # no useful new width-1 values
            choices={}
            for j,a in enumerate(S):
                for b in S[:j+1]:
                    for z,op in [(a+b,'+'),(a-b,'-')]:
                        if z>1 and z<=cap and z not in SS and z!=n and bits(z)<=rem-targetcost:
                            choices[z]=(a,b,op,z)
            # Heuristics order only; no targets cut by value outside proved cap.
            for z,w in sorted(choices.items(),key=lambda zw:(abs(n-zw[0]),-zw[0])):
                path.append(w)
                if DFS(tuple(sorted((*S,z))),rem-bits(z)):return True
                path.pop()
            return False
        hit=DFS((1,),u-1)
        peak=max(peak,len(seen))
        if not hit:
            failpasses+=1;break
        assert cost(path)<u and path[-1][-1]==n
        upper=path.copy();u=cost(upper)
    return u,upper,nodes,peak,failpasses
if __name__=='__main__':
    lo=int(sys.argv[1]);hi=int(sys.argv[2])
    for n in range(lo,hi+1):
        t=time.monotonic();c,p,nodes,peak,passes=solve(n)
        assert cost(p)==c
        print(json.dumps(dict(n=n,C=c,lower=bits(n)*(bits(n)+1)//2-1,nodes=nodes,peak=peak,failed_budget_passes=passes,seconds=round(time.monotonic()-t,6),path=p)),flush=True)
