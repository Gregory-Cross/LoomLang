"""Shared: my own cycle type, inversions, major index (words with values 0..n-1)."""
def ctype(w):
    n=len(w); assert sorted(w)==list(range(n)); seen=[0]*n; out=[]
    for i in range(n):
        k=0
        while not seen[i]: seen[i]=1; i=w[i]; k+=1
        if k: out.append(k)
    return tuple(sorted(out))
def inv(w): return sum(w[i]>w[j] for i in range(len(w)) for j in range(i+1,len(w)))
def descents(w): return [i for i in range(1,len(w)) if w[i-1]>w[i]]   # i = 1-based place of the larger letter
def maj(w): return sum(descents(w))
def partitions(n,m=None):
    m=m or n
    if n==0: yield (); return
    for k in range(min(n,m),0,-1):
        for r in partitions(n-k,k): yield tuple(sorted(r+(k,)))
