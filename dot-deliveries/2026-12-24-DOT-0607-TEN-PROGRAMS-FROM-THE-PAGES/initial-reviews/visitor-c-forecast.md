# First solutions and predictions (before execution)

Source template: docs/start/first.json; MODEL.md complete example and rules for references/sites, offers and grant. WRITE.md: "Each site is used in one place" and "Every site must be used." SHEET.md: "get" gives field I from 0; compare returns order.0/1/2; pool tuples contain names, not inline values. LONG-LOOPS.md: "A name may stand in a list many times, but no two names may have the same value." I used a local AST-to-JSON source generator to avoid repeated site IDs, not to evaluate programs. The two files per task contain the same definitions and pool; only admission differs. E4 EDITION.md E4-a: "A start asks for it by \"profile\":\"a4-pair\"." I interpret MODEL's no multiplication/division as E3 only, overridden by E4; I use E4 WORDS and operation table.

| Task | Approach, predicted first and second public results | Specific source and assumption |
|---|---|---|
| T01 | max(a,b)=a+(b-a), 11,13 | LONG-LOOPS: "The larger of a and b is a + (b − a)." |
| T02 | add mul(3,a),mul(2,b), 26,18 | E4 WORDS "A product" example; SHEET add. Multiplication parameter order immaterial. |
| T03 | If b=0 return 0, otherwise call ceil with divmod pair. ceil compares r=0 and returns q or q+1. Results 4,0. | E4 WORDS "Take them out with get at 0 and at 1." SHEET branch only evaluates chosen case; helper avoids case directly inside a primitive. |
| T04 | and(shr(x,k),7), 6,0 | E4 WORDS "shr drops low digits" and bitwise "without a fixed length"; 90>>2 =22, 22&7=6. |
| T05 | compare x to zero; literal empty tuple case 0 else option.1(sub(x,1)). option.0(⟨⟩), option.1(8). | SHEET case expression "without the count that the pool has"; option built in. |
| T06 | carry i, total, tuple and n, update total by low bit using and 1. 3,0. | LONG-LOOPS walk and "When the list is long"; E4 WORDS bitwise. Empty list never gets a field. |
| T07 | tail recurse count with shr(n,1) and add and(n,1) to total. 4,0. | LONG-LOOPS "Let nothing wait"; E4 shift/bitwise. 45 binary 101101. |
| T08 | recursive gcd(b,r) where r=get(divmod(a,b),1), if b=0 return a. 6,0. | E4 WORDS division pairs, MODEL "A call may stand anywhere." Assumption primitive as first get operand is permitted and divmod is ordinary prim. |
| T09 | compare fields i and j then shrink i,j; j starts max(length-1,0); if i>=j return 1, otherwise mismatch returns 0. 1,0. | LONG-LOOPS "Leave early"; WRITE "A choice and a loop"; SHEET sub saturates at 0. Empty list has i=j=0, so no get. |
| T10 | guard b>0, r<b, then compare a to b*q+r, 1,0. | E4 WORDS product; SHEET compare; LONG-LOOPS nested case. No actual finding of quotient. |

Uncertainty before run: documentation refers to E3 as newest then E4 as not installed/frozen, so the intended E4 runner availability remains an assumption. I also don't know whether admission allows an unused empty pool value or selection on an unpriced structural root; SHEET's "ordinary report ignores it" and LONG-LOOPS "What isn't used does no harm" imply yes. No source besides permitted visitor pages was consulted. No actual costs predicted; MODEL's 1000000/100000 grant is chosen.
