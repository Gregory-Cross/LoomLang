# Independent source-to-function reader — card 0465

**PASS on the narrow typed natural complete-return function correspondence.** I read the 0435 source definitions and the 0458 generator's family binding, froze SOURCE-EXPECTATIONS.md and its hash, then read only the candidate-function region of Checker.lean (lines 1–57). I did not read the author's proof or report. This is a by-definition source review, not a Lean compilation or independently observed Loom execution.

| 0435 checker.py | Candidate Checker.lean | Match |
|---|---|---|
| 25–37,50–55,135–163: a4 primitive multiplication, divmod remainder, shift, and bit-and; powmod zero case literal 1 | 12–19: zero case 1, halve e with shift, square and reduce, parity choose | Yes, including nonstandard e=0,n=1; `Nat.mod_zero` convention x%0=x matches source totalized divmod remainder. |
| 52: Euclidean gcd, y=0 returns x | 21–24: gcdLoop same | Yes |
| 53: eight short-circuit tests, strict n<q*q, truncated residue-1 | 26–42: same ordered nested tests | Yes |
| 54: cursor i=length compares q,target; otherwise step then i+1 with q replaced by row.n | 45–47: empty suffix compares q,target; cons step then recurse on tail with r.n | Yes, suffix invariant i≤length, tail=drop i rows |
| 76–77: rows input[0], target input[1], initial q=2 | 49–50: checkPrime | Yes, typed row-list representation |
| 78–80: target=input[0], two factors [1],[2], cert rows [3],[4]; product equality and both prime loops | 53–56: checkFactor | Yes, same product-first checking order |

**Finite separating case:** none found in the claimed typed domain. Controls implied by both definitions: checkPrime([],2)=true; checkPrime([],3)=false; checkPrime([(3,1,2)],3)=true; checkPrime([(3,1,1)],3)=false; checkPrime([(5,2,2)],5)=false (strict size condition); checkFactor(4,2,2,[],[])=true. These are inspection-derived, not executed. No p≠q or factor-ordering condition is introduced.

The first representation difference outside the typed domain is an overlong row (e.g. prime input rows=[(3,1,2,99)], target 3), accepted by 0435's positional projection of the first three fields if fully funded, whereas Row is a typed three-field structure and has no fourth component. Do not advertise equivalence for arbitrary untyped tuple records or arbitrary initial cursor states. Neither the candidate nor this review establishes exact metering, admission, refusal handling, work/construction exhaustion, or byte-level record agreement. I found no source-function mismatch on intended row triples and exact-return natural arithmetic.

The 0458 generator lines 23–28 explicitly calls Program('a4-pair').prime()/factor() with these shapes and therefore binds the reviewed family, but finite generated starts cannot establish a proof about all row lists. 
