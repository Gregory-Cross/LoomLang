Twelve exact finite jobs, each A (E3-era source at E3 and unchanged at
E4) and B (E4-aware source at E4). Size grid n=4,8,16,32, except
where explicit below; result same mathematical object, input conversion
outside tariff declared. All positive modulus, bounded inputs, no
invalid semantic cases. No dependency on protected/private data.

1 gcd(3n+1,n): input two naturals, result 1 (subtract vs remainder).
2 powmod(3,n,17): modular power, exponent n, result 3^n mod17.
3 isqrt(n*n+n): rounded-down root n; n=4,8,16,32.
4 digits10(137n+9): decimal digits least significant first as linked
   pairs ending empty tuple; algorithm counts/subtracts divisor vs divmod.
5 count-ones: n-bit dense alternating word with top bit set,
   input tuple of low-to-high bits in A, packed natural in B; count ones.
6 parity: same word, parity 0/1.
7 test+set: same n-bit word, test and set position n//2; output pair
   (old bit, updated packed natural); A reconstructs from scalar bit tuple,
   B uses bit test/mask. Input representation cost not included.
8 membership: set of even indices in [0,n) plus n-1, query n-1
   (late hit), A tuple scan, B packed bitmap test. False control query n-2
   only when not even (choose n-3, odd) and early query 0; fixed n32.
9 reverse arbitrary natural list: values i%7+1; output linked list
   reversed, both use same tail fold (no bit trick).
10 max arbitrary natural list: values (3i+1)%n; ordinary compare loop,
   both use same source (no native maximum).
11 dot product: two length n vectors values i%7+1 and i%5+1;
   A repeated addition multiplication per pair, B natural multiply.
12 lexicographic compare equal-length binary lists: two n-bit words
   sharing prefix until last bit, A tuple comparison by first different
   element, B compare big-endian packed naturals. Result 0 less, 1 equal,
   2 greater; early-difference control n32, compare equal control n32.
