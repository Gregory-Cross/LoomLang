# 0312 · What I expect, written before opening PROOFS.md, bounds.py, calculator.py, checker.py, certify.py

Clock: 2026-12-23T05:19Z. Read so far: the task, EDITION.md, PROGRAM-INPUT.md, sample starts of the edition, the author's REPORT.md. Nothing else of the delivery.

Notation: bits(0)=1; an operand has width a in [a0,a1]; m=max(a,b); p(s)=bits(2(s+2)); h = width of a natural, 1 on every tuple and case. All below INFERENCE from E3-b.

## 1. My own interval rules, row by row

| Row | Work | Construction | Result | Trap |
|---|---|---|---|---|
| add, two naturals | a+b+3(m+1)+4p(a+b): increases in a and b, so its ends lie at the corners | bits(x+y) | from widths: {1,2} if a=b=1; {a+1} if a=b>=2; {m,m+1} if a≠b. From value intervals: [bits(x0+y0), bits(x1+y1)] | width 1 holds 0, so 1+1 widths give 1 or 2 (0+0, 1+1); "a=b gives a+1" is false at 1 |
| sub, two naturals | 2a+b+4p(a+b)+2(m+1): increasing, ends at the corners | bits(max(x-y,0)) | {1} if a<b; [1,max(1,a-1)] if a=b; [1,a] if a=b+1; {a-1,a} if a>=b+2. Decreasing in y | lower end of the result uses the UPPER end of b. Hull over a box: low = min over pairs, i.e. at (a0,b1); high at (a1,b0) |
| compare, two naturals | a+b+4+4p(a+b), plus 2m only when a=b | 2 | order case, h=1; tag from interval order | NOT monotone. With a in [1,10], b=5: a=b=5 costs 44, a=10 costs 43. So the upper end needs the diagonal max(a=b=min(a1,b1)) as well as the corner; the lower end at (a0,b0) is wrong only if a0=b0 and an off-diagonal neighbour is cheaper (a0+1 costs +1 and perhaps +4, against 2a0) |
| add/sub/compare, wrong kind | h+h+1 | 0 | none, h=1 | if both a natural and a compound are possible the row is a union of both cases, with an outcome none among the results |
| get inside | 2+bits(i) | 0 | field i | inside and outside cost the same on a tuple: h(t)=1, h(i)=bits(i). So the price needs no decision; the RESULT does: fields with i in the index's value interval, plus none if i1>=j |
| get outside | 2+bits(i) | 0 | none | empty tuple: always outside |
| get wrong kind | h(t)+h(i)+1 | 0 | none | subject natural of width w costs w |
| length | tuple 1+bits(j), else h+1 | tuple bits(j), else 0 | j / none | j=0: (2,1), result 0 of width 1 |
| tuple | s+j+1 | j+1 | h=1, the fields | empty (1,1); a repeated position counts each time |
| case | h(v)+2 | 2 | h=1 | payload h, not deep size |
| literal, local, call, entry | 1 | 0 | - | the call is paid by the caller after ALL arguments; the entry once |
| let | init then body | sum | body | no event of its own |
| rules | 0 beyond the call | 0 | first matching body | an abstract argument may match, not match, or either: rules after a "maybe" stay possible; after a "surely" they do not; if nothing surely matches, unmatched is possible |
| analysis | subject, then ONE continuation | | body | same choice, mapped number: that arm; same choice, unmapped: else (no binder); any other subject, also a case of another choice or of another count, a tuple, a natural: none, else NOT run |
| unmatched | price paid so far incl. the call; later arguments, enclosing row skipped | | failure outcome | must be kept apart from returns; an analysis or formation or primitive with a failing child is itself failing with the partial price |
| stop | prefix at a cut | | none | committed work <= min(grant, ideal upper) if the ideal run is finite; lower end 0 (or, if the upper bound fits the grant, no cut). Entry at W=0 pays nothing |

Lower ends: for a run that returns or ends unmatched, L is the min over the possible paths. For a stopped run L must be 0 or a proof about where it stops. "After commit" at the last event: whole price can be paid, still not above U.
The interval of an outcome set must be a union over possible paths: joining two arms into [min,max] is sound; the sum of intervals over successive children is sound for every relation between them (loses correlations, never soundness).

## 2. What could be wrong (what I will try)

1. compare's non-monotone diagonal, upper and lower.
2. width 1 meaning {0,1}; width 1 of a compound; mixing "h=1" of a compound with width 1 of a natural in a join.
3. merging shapes: a union of two cases or tuples of different arity joined into one; a tag separated from its payload. Merging is sound only if the result covers every pair; the loss makes a none or an unmatched outcome possible, never impossible.
4. a none that comes back from an analysis or wrong-kind row and flows into later operations, matches `option.0` arms and rule heads and so counts as option.0(⟨⟩).
5. constructor pattern with empty child list needs the empty tuple as payload: option.0(5) must not match `["con","option",0,[]]`.
6. same choice name with other count: cannot occur in an admitted start, but a domain given by hand to `check` could do so.
7. finite abstract states: a recursion that descends an input structure has finitely many states if the domain is a finite shape. A recursion that counts down a natural (sub x 1 until zero) has values of finite width, but the same abstract state recurs: UNKNOWN expected, never a bound. An accumulator that grows gives infinitely many states: must end by a cap, as UNKNOWN.
8. rank certificate: a cycle must be impossible. Ranks need to be plain non-negative integers; True<2, "10"<"9", 0.5, NaN comparisons are the tricks.
9. the checker needs: the root's row; every callee's row at the SAME abstract argument (or one that covers it); no trust in anything the proposer writes except as a claim to be recomputed.
10. a certificate must say of which document it is; if it holds no digest, the same certificate for another document must fail by recomputation or be right for that document too.
11. if checker recomputes summaries with the same transfer functions as the proposer, a fault in these is invisible to it. The report says so. I predict that 5 of 5 kernel faults pass the checker.
12. caps (UNKNOWN) must refuse, not return something that a caller may take for a bound.
13. native returned width: h, so 1 for all compounds. A bound for "width" says nothing of the size of a compound result.
14. document faults: names used twice, sites with no path from a root, a B14 start, ruled entry, unresolved names. The report says that admission is checked elsewhere; a checker called alone will then certify starts that never run. True vacuously or false, depending on what the claim says: for an inadmissible start the price is 0 and L>0 is false.
15. failure inside argument 2 of a call after argument 1: price is arg 1 + part of arg 2, and no call fee.

## 3. Predictions

- Upper ends sound on the rows; if a fault exists I expect it at compare's diagonal over a width interval, at unions, or at rule heads with nested patterns over unions.
- Certificates with fewer rows, wrong sums, lower rank order: refused. Boolean rank: perhaps accepted (harmless if order still holds). Duplicate JSON keys: accepted by json.load, last wins (harmless to the checker, not to a reader).
- Finite domains by exhaustive widths (all inputs of a shape with widths up to 3 or 4): both ends attained for a single primitive on independent operands; not attained with x-x, or with two arms whose choice depends on the same input.
- "27 faults, all refused by the checker" is to be expected by construction: the checker recomputes with the unfaulted kernel and demands equality, so it refuses every difference. It is no evidence about the kernel itself; the 26 separations from native runs are.
- "26 of 27 separated" plausible.
- Author's random programs feed literals only: uncertain widths are tested by a few of the 100 hand programs, so a kernel fault on wide unions could have been missed.

What would make me RETURN: one admitted start whose run is outside a bound accepted by the checker, or an accepted forged certificate with false numbers.
