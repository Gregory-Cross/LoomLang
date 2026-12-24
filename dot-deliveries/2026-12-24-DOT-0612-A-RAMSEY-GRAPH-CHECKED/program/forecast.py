from math import comb
for n,k in ((5,3),(17,4),(42,5)):
 raw=2*comb(n,k)
 # Bound states of increasing-index prefix search: for each chosen prefix of
 # size <k there are at most n+1 scanned indices, and each k-subset once.
 bound=2*((n+1)*sum(comb(n,j) for j in range(k))+comb(n,k))
 anchored=2*comb(n-1,k-1)
 print(n,k,raw,bound,anchored)
