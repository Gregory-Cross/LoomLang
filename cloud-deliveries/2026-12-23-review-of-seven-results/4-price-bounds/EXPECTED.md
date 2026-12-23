# Expected, written before the checkers, proofs, tests and logs were opened

Read so far: the first paragraph of REPORT.md, FORMAT.md, HANDOFF.md, the edition page (EDITION.md). Written 2026-12-23.

## What a bound must say

A start fixes a program, one input, a grant (W,C) and the ordinary observer. The reference run then has one record. Let paid(run) = (w,c,e): work debited, construction debited, number of committed events, summed over the whole record.

1. Prefix claim: lo <= paid(run) <= hi in each of the three places. It must hold for every way the run ends: a value, an unmatched call, a cut (a refused purchase) by work or by construction, also at the first event. A refused purchase debits nothing, so it is not in w, c or e. The request that was refused is not bounded by the claim, and the text must say so.
2. A lower bound for the full (unlimited) price is a lower bound for the cut price only if the run cannot be cut. If the grant may be too small, the lower end must drop. Sound drop: if hi_W <= W and hi_C <= C no cut can occur and lo stays. Otherwise something like lo = the entry's price if the grant pays for it, (0,0,0) if not. A "lower bound min(lo, grant)" would be FALSE: a run may stop with much left over (a big purchase refused).
3. Upper end: min(hi, grant) in W and C is sound. For events, hi_E stays (a cut run has fewer events). Each event costs at least one unit of work, so E <= W too.
4. Width of the result: only if there is a returned value; [lo,hi] of h(value) (h=1 for a tuple and a case). A claim "null" says that no run returns.
5. Unmatched calls: price with its own box; the callee's rule heads may fail at any activation.
6. Everything is conditional on admission: the checkers do not decide the edition's grounds. A document that is refused before entry has no run, so any claim about it is empty. This must be said; and a checker which says CONDITIONAL for such a document isn't wrong but can mislead.
7. An external interruption in the schedule would be a third way to stop; either refuse such documents or let the lower end drop.
8. A run always ends? A finite table with falling ranks implies it. So the claim includes termination.

## What must be checked for each row (definition, shapes of arguments, rank, summary)

- the body is walked under the abstract arguments: for each operation the price as a function of widths is monotone or its extremes taken correctly. Danger: add's construction bits(x+y) in {m,m+1} (and exactly a+1 if a=b>=2; x=y=0: bits 0 =1; 0+1: 1; 1+1: 2: a=b=1 gives {1,2}); sub's result width can be anything from 1; the price of sub is not symmetric; compare of equal widths costs 2m more, so the upper end is not at the corner (hi,hi) only but the largest over pairs, and the lower end similarly; p=bits(2(a+b+2)) monotone.
- several widths: a domain [n,lo,hi] is a set of widths, repeated reads of the same local are correlated but treating them as free is sound.
- get with an index known only by width: inside, outside both possible; get on an index of width 1 is 0 or 1; the returned shape must be the union of reachable fields plus none.
- length of a tuple with known arity: exact width of j.
- wrong kinds: price h(x)+h(y)+1, result none (option.0(empty)).
- case_of: only the branches whose tag is possible; other choice: structural none with no price; else branch.
- let: no price; local read 1; literal 1.
- call: 1, then the callee's row for argument shapes that contain the actual ones; then a rank strictly smaller; self calls included.
- ruled calls: try heads in order; a head is certain, impossible or possible on a shape; unmatched only if no head is certain.
- the entry is called with 1 for top.entry.
- failure in a child stops the rest: the box of the unmatched outcome is a prefix price, and must contain the prefix up to EACH place where failure can occur.
- rows: unique by (definition,args); every dependency present; ranks strictly fall; root row is the entry with the actual input shape; the summary at least contains the recomputed one.
- digest of the exact bytes.

## Where two checkers could share a fault

- one reader of the document (JSON decode, pool, literals, digits low bit first), the shape of literals/inputs, the domain validity check, digest check, wrapper that compares the top bound: a fault there is seen by neither.
- one tariff table, or two tables typed from the same misreading of EDITION.md: compare +2m, sub a+b+a, tuple s+j+1, h of tuple = 1.
- the prefix rule for cut runs (point 2 above) if in the wrapper.
- the same abstract idea (width intervals, tuple shapes): shared incompleteness, not a shared error, but a false lemma (e.g. add's {a+1} for a=b>=2, or "sub of equal widths loses a digit") would be in both.
- Python integers, json module, recursion limits, dict equality (True == 1, 1.0 == 1!). I'll try true, 1.0, 1e0, "-0", big numbers.
- Assumptions on admission: both skip the same grounds.

## False claims I will make

(true prices from the reference evaluator, each claim shown false against an actual run)
a lower bound too high; upper too low; inner row wrong with right top line; wrong result width; missing case branch; wrong program digest; self call with a rank that does not fall (loop with no end, and a loop that ends); too small a bound for a loop; proof for another program; rows reordered (harmless: should be accepted or refused without a wrong claim) and duplicated with a different content; cut run with a full lower bound; result width null for a run which returns; true/1.0 in place of 1; a proof for the same program with another input.
Then a search: all one-unit changes at each number of true proofs on small programs of my own making, judged by actual runs: count accepted claims that are false. Expected: 0.
Programs of my own: random term generator over all operations including wrong kinds, get outside, nested cases, ruled definitions with partial heads, bounded recursion on a chain of case values, with full, small and zero grants. Expected: no actual price outside an accepted bound; UNKNOWN allowed.

## Faults I will plant

In copies, one at a time: in each kernel (add's m+1, compare's 2m, sub's operand order, tuple's s, case +2, dropped else branch, unmatched price dropped, rank test <=, dependency test dropped) and in each shared part (width of a literal, input shape, cut rule, digest check). Expected: a fault in one kernel that makes the box too small is caught by the other kernel; a fault in the shared part by neither. So "two kernels" would be justified, "two checkers" only as far as the unshared part goes.
My own judge (compare actual price with claim) is tested by a claim off by one unit.

## Caps

Expected: time and memory bounded for: a pool of n tuples each naming the former twice (2^n unfolded), a tuple of 10^5 places, deep nesting, a get over many different fields chained (shape sets grow), Ackermann-like calls, numerals of 10^6 digits, a proof file of many MB. Each should end in UNKNOWN or REFUSED within the cap and within `ulimit -v`.
