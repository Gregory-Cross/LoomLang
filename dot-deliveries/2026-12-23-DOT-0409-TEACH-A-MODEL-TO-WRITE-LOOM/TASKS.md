# Ten tasks (write one independent E3 program per task)
Entry unary main. Inputs and outputs below are abstract values; [..] denotes ordered tuple, [] empty tuple. Return natural 1/0 for yes/no. All inputs have the stated shape, no need to handle malformed variants. No libraries or Python calculations embedded in Loom. Define helpers as needed; recursion allowed. Use only natural literals, tuple construction, get/length, add/sub/compare, let, call, choose. Each program should terminate for every stated input. Do not write test-dependent lookup tables.
1. SUM: input flat tuple of naturals, return sum; empty → 0.
2. MAX: input flat tuple of naturals, return maximum; empty → 0.
3. REVERSE: chain [] or [head,tail], head natural. Return reversed chain, preserving all occurrences. E.g. [2,[4,[]]] → [4,[2,[]]].
4. SORT-CHECK: input [values,evidence], flat natural tuples. Return 1 iff values nondecreasing AND evidence has length max(0,length(values)-1) with every entry exactly the difference of adjacent values (next minus previous). Otherwise 0.
5. EUCLID: input [a,b] naturals. Return gcd, including gcd(0,0)=0. Subtractive Euclid acceptable for these small inputs, handle zeros.
6. SEARCH: input [tree,target], tree [] empty, [n] leaf, or [left,right] branch. Return 1 iff a leaf equals target, else 0.
7. FACTORS: input [n,factors], n natural; factors flat naturals. Return 1 iff every factor≥2 and their product=n (empty product1). No primality requirement. Implement product from addition, no multiply primitive.
8. COUNT: input [values,target], return number of occurrences of target in flat natural tuple.
9. DOT: input [a,b], two equally long flat natural tuples. Return mathematical dot product (implement product by addition).
10. CHECK-SQUARE: input [n,k], return 1 iff k²≤n<(k+1)², else 0. Implement multiplication by addition.
