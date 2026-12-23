# Laws and language contrast
SOURCE card owner's direction: remainder nonnegative, divisor zero returns (0,a). PROPOSED library carrier exactly the prior 0361 zrow.0(n) = n, zrow.1(n) = -n-1 for n∈N. Images disjoint and jointly Z; injective on each, hence unique form and zero zrow.0(0). This does not impose offset payload on eventual builtin implementation, which must have one observable form.

INFERENCE Ring operations decode as usual integer +,−,×, negate; compare orders decoded integers, size is absolute value as natural. gcd(a,b)=gcd(|a|,|b|), returns nonnegative signed including gcd(0,0)=0; power(a,n)=a^n, n natural, 0^0=1 empty product. gcd and power domain/refusal are proposed library choices. For nonzero b, let A=|a|, B=|b|, A=B k+s, 0≤s<B. Rows:
| a sign | b sign | q if s=0 | q if s>0 | r if s=0 | r if s>0 |
|---|---|---:|---:|---:|---:|
| a≥0 | b>0 | k | k | 0 | s |
| a≥0 | b<0 | −k | −k | 0 | s |
| a<0 | b>0 | −k | −k−1 | 0 | B−s |
| a<0 | b<0 | k | k+1 | 0 | B−s |
| any | b=0 | 0 | 0 | a | a |
Last row exception to nonnegative remainder, explicitly owner's zero rule. Substitution yields a=bq+r. If two q differ, difference between remainders is nonzero multiple B, impossible since both in [0,B). For b=0 the identity alone forces r=a, sign included; only q=0 is stipulated. So for a<0 the remainder is negative, and "never negative" holds for b≠0 only. All rows uniquely encode including q=0.

## Five primary sources opened 2026-12-23 UTC
- SOURCE Python language reference §6.7: https://docs.python.org/3/reference/expressions.html — modulo "same sign as its second operand (or zero)"; // floor, zero raises ZeroDivisionError. Thus 7//−4=−2, rem−1, not Loom's −1,3.
- SOURCE Rust standard i64 div_euclid/rem_euclid https://doc.rust-lang.org/std/primitive.i64.html — least nonnegative remainder as examples ±7 and ±4, panics zero or MIN/−1. Euclidean nonzero agrees, bounded type and zero differ.
- SOURCE Java Math floorDiv/floorMod https://docs.oracle.com/en/java/javase/26/docs/api/java.base/java/lang/Math.html — truncating / default vs floorDiv, floor modulus same divisor sign; zero ArithmeticException and MIN/−1 wraps on ordinary floorDiv. Negative divisor differs.
- SOURCE OCaml Zarith Z https://ocaml.org/p/zarith/latest/doc/zarith/Z/index.html — ediv_rem returns q,r with "a = b * q + r and 0 <= r < |b|"; raises Division_by_zero; arbitrary precision. Same nonzero rule, different zero.
- SOURCE Haskell 2010 Report §6.4.2–3 https://www.haskell.org/onlinereport/haskell2010/haskellch6.html — quot truncates toward zero, div toward negative infinity, paired quotRem/divMod. Neither pair universally Euclidean for negative divisor. The accessed clause only gives division laws for nonzero divisor; zero result UNSURE in that clause. It also says gcd(0,0) raises a runtime error, unlike proposed library gcd0; exponent zero is 1 even at base zero.
INFERENCE Exactly one semantic policy should be taught, not implicit host operator; two-row internal form avoids negative zero but makes negation arithmetic. Total divisor zero means clients must explicitly reject zero if an equation/inverse demands nonzero denominator; identity alone is not a nonzero proof.
