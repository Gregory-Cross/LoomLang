# 0284 · What the reviewer expects (written before the author's scripts, cases and results were opened)

Read so far: the brief, EDITION.md (E3), LENGTH.md, COMPARE.md, BITWISE.md, SHIFT.md, a1_nat.c, m1_nat.c. Not read: any file of the author.

## Rules from the pages

1. bits(x) is the binary length, with bits(0)=1. So bits is not injective at the bottom: 0 and 1 both have width 1. Every formula "2^(w-1) <= x < 2^w" fails at x=0 only. I expect the author's uniqueness statement to need this exception.
2. Edition 3 has 7 natural-valued sources: literal, input, Add, Sub, tuple length. No width operation. `length` of a natural is `length.wrong-kind`: W = h+1, C = 0, result none. So a width operation written as `length` would change an existing meaning; it needs a new operation, a new row, and a new descriptor digest.
3. Prices, with a, b operand widths, m=max, p=bits(2(a+b+2)):
   - Add: a+b+3(m+1)+4p / bits(x+y)
   - Sub: 2a+b+4p+2(m+1) / bits(max(x-y,0))
   - Compare: a+b+4+4p, plus 2m when a=b / 2
   - tuple length: 1+bits(j) / bits(j)
   - literal, local, call, entry: 1 / 0
   - get inside: 2+bits(i) / 0; get outside h(t)+h(i)+1 / 0
   - case: h+2 / 2; tuple: s+j+1 / j+1. `prices.py` computes these.
4. A width row by analogy with tuple length has W = 1+bits(a) or (with the natural's own contribution h=a) W = a+bits(a), and C = bits(a) with a=bits(x). LENGTH.md's quote is (argument contribution + bits(j)): a tuple contributes 1, a natural contributes its width a (PRICE rule: "h for natural width"). So a row that charges 1 for the natural argument departs from the page's own rule. I expect this to be the main clash.
5. Every natural row of edition 3 pays its header contribution, so "the header is free to read" is about digit access, not about price.

## The C text

6. m1_nat_width reads limbs[count-1]. It assumes count>=1 and a nonzero top limb unless count=1. It does not check either. The value is not stored: there is no width field, so "O(1) from the header" means from count and the top limb.
7. A helper of the author for the width of a width must handle: zero, a top limb of 1 and of 2^31, count 0 (invalid), an untrimmed value, overflow of (count-1)*32.

## Where an error is likely

- zero (width 1, not 0); the pair 0/1 in uniqueness;
- "the number of steps of a walk is log2" at exact powers of two (one step off);
- the walk's threshold against the direct width: constants, the entry, reads and calls forgotten;
- density: a claim "at most 1/k" at small n;
- the width of XOR at equal widths: [1, max(1,a-1)], not [0,a-1];
- C: shift by 32, `x & -x` on 0, `__builtin_clz(0)`, narrowing of size_t;
- Lean: `Nat.log2 0 = 0`, `Nat.size 0 = 0`; bits(0)=1 differs from both. Lemma names or tactics that need Mathlib.
