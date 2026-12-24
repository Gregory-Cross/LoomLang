"""For each e, the least k (any parity) with N=k*2^e+1 composite and some a, 0<a<N, a^((N-1)/2) = N-1 mod N."""
isprime=lambda n: n>1 and all(n%d for d in range(2,int(n**.5)+1))
for e in range(1,9):
    k=1
    while True:
        N=k*2**e+1
        if not isprime(N) and N>1:
            w=[a for a in range(1,N) if pow(a,(N-1)//2,N)==N-1]
            if w: print(f"e={e} 2^e={2**e} least bad k={k} (odd={k%2==1}) N={N} witness={w[0]}"); break
        k+=1
