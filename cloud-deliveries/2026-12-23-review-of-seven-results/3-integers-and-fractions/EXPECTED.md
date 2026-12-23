# Expected answers for result 0332, written before the author's proofs, checks and test data were opened

Read before writing: EDITION.md (E3), REPORT.md, REPLAY.md, FREEZE.md, the first lines of reader/FREEZE.md (carrier), and the two graphs integer-F.json and fraction-F.json, printed by a small printer of mine. Not read: PROOFS.md, HAND-PRICES.md, READER.md, library.py, panel.py, all other scripts, logs and archives.
Everything here is INFERENCE from the graphs unless a file is named.

## Words
Signed row: zrow.0(n) means n, zrow.1(n) means -n-1, n a natural. So there is no second zero; zrow.1(0) is -1.
Fraction: a pair <signed row, natural d>. Raw: d>0. Canonical: also gcd(|numerator|, d)=1, so 0 is only <zrow.0(0),1>.
Shape: what kind of value an argument is, before any arithmetic. Envelope: the command, a case zcmd.k or qcmd.k holding the argument or the tuple of arguments.
Guard: the test at the start of a function that looks at the shape. W, C: work and construction of E3-b.

## What must hold
Integers (nine commands): 0 fromnat(n), 1 neg, 2 add, 3 sub, 4 cmp, 5 mul, 6 div, 7 size (absolute value as a natural), 8 check(a,b,q,r).
- div: for b≠0 the pair (q,r) with a=bq+r, 0≤r<|b|; for b=0 the pair (0,a). check gives 1 exactly for that pair, otherwise 0.
- A wrong argument gives option.0(<>); check gives 0. A wrong tuple of arguments gives the same. A command of another choice gives option.0(<>) from the case itself.
Fractions (fifteen commands): 0 from integer, 1 read (may be unreduced), 2 neg, 3 add, 4 sub, 5 mul, 6 cmp, 7 inverse, 8 div, 9 gcd of two naturals (answers a bare natural), 10 and 11 harmonic number, 12 and 13 check of a sum and a product with a certificate (u,v), 14 linear system a x+b y=e, c x+d y=f.
- Answer qout.0(value); qout.1 zero denominator or division by zero; qout.2 wrong or unreduced; qout.3 determinant zero; checks 0 or 1.
- Several bad arguments: the first bad one from the left decides between qout.1 and qout.2. In one pair a bad numerator beats a zero denominator.

## Which odd values are accepted, and rightly
zrow.1(0)=-1. Unreduced pairs in read. In a check, an unreduced c is of the right shape but the claim must fail, since u·num+v·den=1 has no solution. check(a,0,0,a) with negative remainder a. No other odd value should be accepted. In the checks a wrong shape and a false claim give the same 0.

## Multiplication along the smaller factor
Let L(n,s,w) be the ladder. Claim: for s≥1 it ends and L(n,s,w)=<w·floor(n/s), n mod s>.
Proof by induction on the least k with 2^k·s>n. k=0: s>n, answer <0,n>, right. Otherwise s≤n and by induction the inner call gives <2w·q', r'> with n=2s·q'+r', 0≤r'<2s. If s≤r': n=s(2q'+1)+(r'-s), 0≤r'-s<s, and the answer adds w. If r'<s: n=s·2q'+r'. Both are right by uniqueness of quotient and remainder. ∎
So get(L(min,1,max),0)=max·min. L(n,0,w) never ends: s stays 0. Every caller must exclude s=0.
Price: for a,b>0 and a≠b the two orders do the same tests on the same widths in another order and then the same ladder, so W and C are equal. For a=b there is nothing to show. With ZERO the orders differ for two non-negative factors: 0·b makes one test against zero, b·0 makes two. I expect mul(b,0) dearer than mul(0,b), for b>0, by exactly the price of a second test. A non-negative and a negative factor meet in one helper called with the same arguments, so there the price is symmetric also at zero.
Cheaper: the ladder has about bits(min) levels instead of bits(b). Its price also depends on the ones in the counter, so min is not always cheaper; for nearly equal factors the extra comparison can cost more than it saves.

## Can another program call it
E3 has no import. A caller must copy the definitions, the declarations of the choices, and the pool constants. I expect:
- Integer library: helpers mixed, diff, ladder, nmul, mulmix, packneg, divpp, divpn, divnp, divnn, checkpos, checkneg, check_core take shapes for granted; nothing in the language protects them.
- Fraction library: it keeps functions named fromnat, neg, size, add, sub, cmp, mul, div, check WITHOUT guards. The integer library has the same names WITH guards. So the two cannot be put into one program as they are, and whoever keeps the wrong copy loses the guards silently. I shall look whether the report says so.
- Some fraction definitions look unreachable from main (div and check and their helpers).

## Faults I will plant
Evaluator: price of get at an outside index taken as inside; price of equal-width comparison without 2m. Oracle: remainder with the sign of the dividend (Python would differ), 0/0 accepted. Ladder: ≤ replaced by <; no swap. Guards: each one replaced by "always accept" in turn, and each test of the tuple length. Wrong-shape list: a library without guards must be caught by my list for every argument position. Prices by hand: a sum with one local read left out must not match.
