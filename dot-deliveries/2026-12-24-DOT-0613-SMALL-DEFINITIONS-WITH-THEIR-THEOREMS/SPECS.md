# Frozen ten tasks (result convention common)
For each task all indicated operands must be naturals; otherwise return option.0(()) (including wrong kinds). A defined answer is option.1(natural result). Natural comparison predicates return 0 or1 as payload. Division/remainder at divisor zero is undefined, return option.0. No explicit schedule/host guarantees. 
1. eq(x,y): natural equality, payload 1 iff x=y.
2. lt(x,y): strict natural less-than, payload 1 iff x<y.
3. le(x,y): natural ≤, payload 1 iff x≤y.
4. min(x,y): smaller natural.
5. max(x,y): larger natural.
6. mul(x,y): natural product.
7. quotient(x,y): floor integer quotient for positive divisor.
8. remainder(x,y): integer remainder for positive divisor.
9. bit(x,i): bit at natural index i, least significant first (0 or1).
10. mask(i): natural 2^i−1 (i=0 gives 0).
