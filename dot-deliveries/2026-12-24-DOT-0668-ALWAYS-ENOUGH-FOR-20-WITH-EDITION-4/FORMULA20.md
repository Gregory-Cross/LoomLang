# 20: numeric E4 source-derived candidate allowance (frozen before experiments)

Typed input (n,s,t,rows) with natural scalars and exactly n natural rows; mathematical graph may be invalid, or s/t zero, or a forbidden subset may exist. Let B=max(3,n+1,bits(n+1),bits(s),bits(t),max_i bits(rows[i])), D=bits(n), c=bits(4B+4), R=2^D. Include all raw row widths, even rows read by symmetry scan before their own validation. Search operates only after all rows <2^n; mask/witness widths ≤n+1. Every left shift has source left operand literal1 and amount n or index i≤n (four source sites); right shifts only by indices ≤n. This matters: E4 shl reserves a result using maximum integer of shift width, not actual shifted answer. The source-specific width/recursion invariant and whole logical proof must be established, not inferred from finite tests.

Actual final E4 Price.lean per-row upper pair Q (W,C) derived algebraically:
- read/call/entry (1,0)
- add,sub (5B+4c+3,B+1); compare (4B+4c+4,2)
- and/or/xor (4B+4c+1,B)
- shl (1+2D+2R+4bits(2(R+2)),n+1), since left operand1, right amount≤n: reserve 1+mostOf(bits(y))≤2^D, gamma b+R. No generic shl bound from result width alone.
- shr (3B+2D+4bits(2(B+2)),B); near reserve≤B and far reserve1; shift width≤D
- get (2B+1,0), length (B+1,B), case (B+2,2).

Header and wrong-kind rows bounded by the above where applicable; actual right-form inputs contain naturals and tuples, no unbounded malformed kinds. Per-body pair Q · V_f: row vectors in BODY20.json. 0667 count proof source tree verifies call tree factorization; hypothetical binary recursion N(n,k)=1 if k=0 or k>n, otherwise 2*C(n+1,k)-1. Whole candidate:
**(1,0)+Q·V_main+(n+1)Q·V_validRows+n(n+1)Q·V_sym+(N(n,s)+N(n,t))Q·V_search**.
Treat this as a conservative source-based mathematical price candidate until actual full program Returns/width proof passes. Not a minimum, host cap or installed run. Reader to evaluate n42,s=t5, B43, D6, c=bits(176); derive numeric Q and dot product independently from table, do not consult evaluated formula JSON.
