# 0298: what I expect, written before opening scripts, tables, logs or the program

Written 2026-12-23T04:18:59Z. Only REPORT.md of the result was read.

## My own derivations
1. Interval cuts. Final inv lies in [i, i+C(m,2)]. Undecided adjacencies have weights k..n-1, so final maj lies in [j, j+sum k..n-1]. The cuts are right, also at k=0 (weight 0).
2. G(m,r). Rank t adds t to inv and n-m to maj iff t<r; afterwards t smaller labels remain. The recursion is right. States r<=m, width O(n^2), m children: time O(n^5), storage O(n^4). For n=9: sum_{m=0..8}(m+1)+1 = 46 states. I expect 46.
3. Live prefixes: each has a passing completion and a word has n+1 prefixes, so at most (n+1)a_n. At n=9: 187274-79658 = 107616 live, below 266200.
4. F_{m,i}: appending i adds m-1-i inversions; a descent of weight m-1 iff t>=i. Right.
5. 03241: inv 4, descents {2,4}, type (1,1,3). 14230: inv 6, descents {2,4}, type (1,1,3). 120: (2,2); 201: inv 2, maj 1. Right.
6. Families: (1..m-1,0) gives m-1=m-1. Reversal of 2k labels gives C(2k,2) twice. Right.
7. Direct sum: inv-maj of s+t is D(s)+D(t)-|s|des(t). So D(t)=|s|des(t), D(s)=0 suffices. A fixed point appended at the end changes nothing. So "no simple direct-sum argument extends those subfamilies" should be FALSE as a flat statement: one descent long cycles with many inversions can go last.
8. Nesting (mine): put a word of length m around t, its first a letters before t and the rest after, low values below and high values above. The change of D=inv-maj is linear in |t| and des(t): A|t| - a des(t) + C. So on a line |t|-2des(t)=x some blocks leave D=0 for every size. I will search for such blocks; a closed finite set would PROVE the conjecture for all partitions with parts up to a bound.

## What I expect of the numbers
The rows and totals 1,2,4,10,28,116,576,3634,26620 will agree with an enumeration by canonical cycles. Prefix counts agree if the author counts nodes tested, not only live ones. At n=10 and 11 I expect every partition to occur (the class sizes are far greater than the width of D, except classes with many fixed points, which reduce to smaller n).

## What I expect of the program
- The prices are a model; the likely faults are in the start frame, in the b4 domain rows, and in the event count.
- n=0 should return [([],1)], which is right. A tuple or case should be refused at a comparison or subtraction, not answered.
- The answer proves no more than "this program, on n, returned this table". That the table counts permutations is proved by the text only. The record has no short certificate.
- The contract looks thin: frame, grants, admission form and schema must come from another start.

## Checks and plants
Own C enumeration by cycles; own prefix counter; own word checks; starts through the evaluator with both observers, exact grant and one below on each axis. Plants: a wrong count in a row, a wrong statistic (strict/weak descent, shifted weight), a changed program literal, and a wrong price.

Correction, 2026-12-23T04:38:21Z: I expected a tuple or case input to be refused. It is not: the program ends normally with the built-in none.
