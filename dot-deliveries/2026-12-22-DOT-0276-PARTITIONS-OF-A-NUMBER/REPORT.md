# 0276 · Partitions of a number by two unlike recurrences

**PARTIAL — mathematical proofs and both complete candidate E3 programs, independently checked model values and exact logical tariffs.** All 128 frozen arm/start combinations returned the independent product-convolution answer; the two executable author models returned **22,755,290,216,580,025,259 (65 bits)** at n=420. A separate ledger recurrence checked work, construction, paid steps and structural/regular line counts for every row. The proof of Euler's recurrence includes the sign-reversing involution and all exceptions; executable small involution checks passed. Actual E3 descriptor bytes, installed admission, actual reference execution, origin/ticket identities, serialized private wire, native execution and independent installation are **NOT RUN**. Thus this is a complete conditional *mathematical/model* answer and two proposed start documents, not a claim that either is certified by the installed compiler.

## 1. Binding and scope

SOURCE: all 18 listed public inputs were fetched in a separate cloud scratch checkout as individual Git blobs at their full specified commit IDs. INPUT_BINDINGS.json records exactly the path, commit and expected digest of each. Their actual bytes were checked before use and rehashed in this packet's final packaging. The base is `7bae139e15a710fc57c1136afbb8a795c8b267cc`; the earlier 0265 report is the named prior delivery. No other source file or repository code was read or run. References inside the admitted pages to unlisted files are opaque labels.

SOURCE: E3/EDITION.md E3-a specifies a3b-pair, positive-arity resolved calls, list-like cases declared by name and indexed tuples; E3-b rows 19–47 give the exact prices; E3-c states the call origin and whole-result self-jump rules; E3-e distinguishes successful publication from private staging and from incomplete transmission. PROGRAM-INPUT.md lines 16–55 give member and binder structure, lines 75, 134, 136 identify regular event, analysis and let lines. ADD.md / SUB.md specify natural results and sufficient holds; COMPARE.md order tag; TUPLE.md / CASE.md ordered contributions; GET.md inside access; LET.md structural binding; ANALYSIS.md branch selection; CALL.md distinct earlier producers; MATCH.md / UNMATCHED.md concern ruled definitions, unused here. RESULT.md / OUTCOME.md / OBSERVATION.md limit the ordinary-return conclusion. Prior report 0265 supplies R0–R15 and A1–A6; see §4 below.

PROPOSED: a3b-pair, no declared rules or guards, no external-interruption schedule, plain unary entry main(n) with natural input. Values are finite, immutable. In the paper model all prices are paid in written order. The proposed descriptor digest in E3 is source prose, not descriptor bytes in the input manifest; context labels K0/H0 are labels only. No installed provenance or successful parse is inferred from static shape checks.

## 2. Mathematics

INFERENCE: let p(n) count unordered partitions of n into positive integer summands. Permit the empty partition of zero, so p(0)=1. Write f_k(n) for those with largest part at most k, and f_k(n)=0 for n<0. Then f_0(0)=1, f_0(n)=0 for n>0, and for k≥1,

```
f_k(n) = f_(k-1)(n) + f_k(n-k),      n>=0
p(n)=f_n(n).
```

Proof: partitions split disjointly according as no part equals k (count f_(k-1)(n)) or at least one part equals k. Removing exactly one such part is a bijection from the latter class to partitions of n-k with parts ≤k. The recurrence computes left to right in n because k>0. When n<k the second summand is zero by the negative-index convention. For n=0 every row's first entry remains 1. All partitions of n have largest part ≤n, including the empty partition when n=0. This proves A's recurrence without subtraction of counts or double counting.

INFERENCE: work in the ring of formal power series over integers. For each fixed coefficient, only finitely many factors contribute. The recurrence just proved gives

```
P(x)=sum(n>=0) p(n)x^n = product(j>=1) (1+x^j+x^(2j)+...) .
D(x)=product(j>=1)(1-x^j),  P(x)D(x)=1.
```

The coefficient of D at weight n is the signed sum of distinct-part partitions of n, sign (-1)^r for r parts. Here is a sign-reversing involution proof of its coefficients, rather than assuming the pentagonal-number theorem.

Represent a nonempty distinct-part partition by a1>a2>...>ar>0. Let s=ar (smallest); let t be the length of its initial descending consecutive run, i.e. a_i−a_(i+1)=1 for i<t, and t=r or the following gap exceeds 1.

* If s≤t, remove the smallest part s and add one to each of the first s remaining parts. This is possible iff s<r. Distinctness remains: increased prefix has the same internal gaps and its final gap has increased; the rest is unchanged. The new initial run has length exactly s (or ends at s when there are exactly s remaining parts), and the new smallest is >s. The weight is unchanged and the part count decreases by one.
* If s>t, subtract one from the first t parts and append a new part t. For t<r the following gap was ≥2, so it remains positive, and appended t<s. For t=r, the new old smallest is s−1; appending t requires s−1>t. This only fails when s=t+1=r+1. Otherwise distinctness and positivity remain, new smallest t, new initial run of length ≥t, unchanged weight and part count increased by one. The new smallest t is less than the new count of parts, so the first transformation is legal.
* Under either legal transformation the conditions of the other hold and reverse exactly the changes, because the first s or t parts remain the specified prefix in order. Thus the legal partitions cancel in pairs.

The exceptions in the first branch require s=r (because s≤t≤r and s<r failed), hence t=r and all parts consecutive, ending in r. Their weights are r²+r(r−1)/2=r(3r−1)/2. The exceptions in the second require s=r+1 and t=r, giving weight r(3r+1)/2. The empty partition contributes 1. Both exceptions for each r have sign (-1)^r. This proves

```
D(x)=1+sum(k>=1)(-1)^k [x^(g_-(k))+x^(g_+(k))],
g_-(k)=k(3k-1)/2, g_+(k)=k(3k+1)/2.
```

Extract the coefficient of x^i, i>0, in P D=1, using p(t)=0 for t<0. Rearranging over integers gives Euler's recurrence

```
p(i)=sum(k>=1)(-1)^(k+1) [p(i-g_-(k))+p(i-g_+(k))].
```

Only g≤i terms matter. The positive and negative totals can be accumulated separately as naturals; the positive total minus the negative total is p(i)≥0 by the combinatorial definition, so final truncated Sub agrees with ordinary subtraction. This explains why intermediate signed subtraction (which would be incorrect if truncated) is not used. The offset gaps are g_+(k)−g_-(k)=k and g_-(k+1)−g_+(k)=2k+1. This follows directly from the formulas. The sign is positive for k odd, negative for k even; flip only after g_+(k).

CROSSCHECK.log records a retrospective finite check of this involution on all 2,035 distinct-part partitions of weights 0..30, with exactly nine unpaired exceptions, including the empty partition. This is a check of a proof, not its basis.

## 3. Both programs

PROPOSED. PROGRAM-A.json and PROGRAM-B.json are the complete resolved program trees; START-A-30.json and START-B-30.json embed those same trees with the frozen input and price. The following notation presents their entire computation. `nil` means the admitted list.0(empty) literal. `cons(x,y)` is the written expression list.1(tuple(x,y)), not a function call or hidden operation. A list analysis binds its cons payload p (the ordered pair); H(p)=get(p,0), T(p)=get(p,1) expand each time as written get expressions. Every numeric condition is a written Compare followed by total analysis of its order tag, with the same branches duplicated when two tags have the same answer. Every `if`, `case`, `let` below denotes the corresponding E3 syntax; none is a counted-loop primitive. All expressions have individually printed sites in JSON. Arithmetic is natural. All calls have positive arity.

### A. Largest-part rows and delayed list

```
main(n) = outer(n,1,cons(1,zeros(n,nil)))
zeros(k,r) = if k=0 then r else zeros(sub(k,1),cons(0,r))
rev(x,r) =
  case x of nil -> r
          | cons p -> rev(T(p),cons(H(p),r))
last(x,r) =
  case x of nil -> r
          | cons p -> last(T(p),H(p))
outer(n,k,row) =
  if k>n then last(row,0)
  else outer(n,add(k,1),rowbuild(row,zeros(k,nil),nil,nil))
rowbuild(old,front,rear,out) =
  case old of nil -> rev(out,nil)
            | cons p ->
      case front of nil -> rowbuild(old,rev(rear,nil),nil,out)
                  | cons q ->
          let s=add(H(p),H(q)) in
          rowbuild(T(p),T(q),cons(s,rear),cons(s,out))
```

The old row is in ascending coefficient order. The queue is front followed by reverse(rear); it holds k entries, initially zero, newly produced coefficient at the back. Let old be the suffix of the previous row starting at m, and out the reverse of the first m new values. The head of that queue before a consume step is zero for m<k, otherwise f_k(m-k). Pop head and append s=f_(k-1)(m)+head, so the invariant holds at m+1. If front is empty and old nonempty, rear holds all k entries; since k≥1, reversing rear puts a nonempty list in front and resetting rear preserves queue order. This repair cannot repeat without consuming. At old empty, rev(out,nil) returns the entire new row in ascending order. A row with L=n+1 entries needs floor(n/k) refills: after each k consumed and only if another entry remains.

### B. Signed pentagonal totals

```
main(n) = next(n,1,cons(1,nil))
next(n,i,history) =
  if i>n then
    case history of nil -> 0 | cons p -> H(p)
  else next(n,add(i,1),
            cons(scan(history,1,1,1,0,0,0,0),history))
scan(xs,offset,g,k,phase,sign,pos,neg) =
  case xs of nil -> sub(pos,neg)
           | cons p ->
      let tail=T(p) in
      let later=add(offset,1) in
      if offset=g then
        let pos1=if sign=0 then add(pos,H(p)) else pos in
        let neg1=if sign=0 then neg else add(neg,H(p)) in
        if phase=0 then
          scan(tail,later,add(g,k),k,1,sign,pos1,neg1)
        else
          scan(tail,later,add(g,add(add(k,k),1)),add(k,1),0,
               sub(1,sign),pos1,neg1)
      else scan(tail,later,g,k,phase,sign,pos,neg)
```

Before next(i), history is the reversed list p(i−1), ..., p(0), which is nonempty. At scan offset d, xs begins with p(i−d); g is the next unprocessed generalized pentagonal offset. Phase 0 denotes g_−(k), phase 1 denotes g_+(k). Sign 0 means plus, 1 minus, initially 0 for k=1. At a hit pos or neg accumulates this exact history entry, and g advances by k or 2k+1 (both strictly positive); the latter step increments k and flips sign. At a miss g>d, so consuming one entry loses no contribution. The invariant is that pos and neg contain exactly respective contributions for offsets already visited. At empty xs, all offsets 1..i have been examined, and pos−neg=p(i) as proved above. The positive final difference is represented by natural Sub. The newly returned coefficient is prepended, so the history invariant holds at i+1. The nil arm in next's terminal analysis is unreachable on the proved domain.

No writable vector, extra division, multiplication primitive, bitwise operation, recursion over giant integers, or hidden list operation is required. A's temporary row/queue has O(n) list elements in the abstract algorithm, and B retains O(n) history entries. These are mathematical content bounds, not runtime allocator/live-ticket, intern-table, record, or native memory claims.

## 4. Proof from the written text (0265 calculus)

INFERENCE / PROPOSED: instantiate R0 (entry), R1/R2 (literal/local reads), R3 (let), R4 (plain call), R5/R6 (tuple/case formation), R7/R8/R9 (Add/Sub/Compare), R10 (case analysis), R13 (Get), R14 and R15 (well-founded recursion and whole-result self tail loops). No R11 rule head is needed and no R12 Length is written. Their application is to the exact trees delivered, not to an alternate program with a priced hidden condition or table.

* For zeros, induction on k proves it returns k zero entries followed by the original r. For rev, induction on the length of x proves reverse(x) followed by r; each step consumes T(p) and extends r by H(p). Both calls are tail invocations. For last, induction on length of x proves a nonempty x returns its last value, empty returns incoming r. R10 selects only the matching nil/cons branch; the other branch is not evaluated. Get is inside on every reached H/T because the list invariant requires list.1 with a pair payload. R13 reads existing fields; R5/R6 stage and commit ordered fields before making list values visible.
* For A's rowbuild take measure 2 length(old)+[front empty and old nonempty]. On refill, length old unchanged and front becomes nonempty so the measure drops by one. On consume length old decreases and the flag grows by at most one, so measure strictly decreases. The returned row assertion is exactly the queue invariant in §3. Calls to rev are already proved, no mutual recursion. For outer use max(n−k+1,0), strictly decreasing when k≤n. Every iteration proves its complete rowbuild before passing it as argument to outer; R4 assigns a paid caller-site origin to the returned row. End uses last on row f_n(0..n). Start zeros and cons give f_0. At n=0 it reaches last immediately. This proves p(n) and finite return for every n on the admitted domain.
* For B's scan use length(xs), decreasing at every self-call. The two signed subtotals invariant and target gap establish the exact next arguments. At the only final subtraction the natural result is p(i), hence not made incorrect by truncation. For next use max(n−i+1,0), decreasing on every continuation. The history invariant holds from p(0), prepending the proven scan result. On terminal branch H(payload) returns p(n). At n=0 there is no scan and p(0)=1. Every published self jump is whole-result position through selected branches/let bodies, no residual action; evaluate the next vector before replacing bindings. Helper calls with a residual construction (rev/zeros, scan inside cons, etc.) are ordinary calls, not asserted jumps. B14 screen: all primitive/get argument sites avoid a direct analysis root even after peeling lets; calls may contain analysis but are opaque for that source screen.
* Origin check A4: every written call argument root in both concrete site trees is a charged literal, local, Get, natural primitive, tuple, case, or call. All child subtrees are fresh written sites. Each obtained argument has its own last paid root event; sibling positions have disjoint event histories in written order, including equal references. A nested call's own caller-site Commit is its supplying event and not a reassignment of its argument producers. Within constructors and prims, paid children are used to form the root result; subsequent call position uses the root event only. Across visits and activations the fresh reached events are distinct. In tail replacement all next args are obtained before the caller Commit; no consumed producer is reused. This establishes the logical distinctness premise without claiming actual implementation identity/ticket audit. The static script checks the root and tree prerequisites; actual cells/tickets remain a refinement premise.
* The combined R0–R15 proof gives mathematical partial correctness for any admitted normal logical return. For total normal return use the decreasing measures above and funding lemma of 0265 R14/A1–A6. Exact pair recurrence §5 is finite for each n; all paid prices are positive in W and nonnegative in C, so that pair funds every finite prefix, hence the entire normal derivation as long as physical/record capacity, no host stop, valid descriptor/admission and ordered reference correspondence premises hold. It is componentwise least for this healthy deterministic path: removing one unit on an axis with a positive total must cause some first unpaid event (or earlier precondition failure, if admission/physical premises do not hold). This is not an executed shortfall test.

This relies on A1 (valid admitted natural, complete resolved start, including actual E3 profile), A2 (meaning and prices), A3 (actual reference semantics plus atomic Commit and private-order refinement), A4 (actual origin/tickets), A5 (adequate capacity and no external interruption or delivery failure), A6 (ordinary mathematical induction). Staging happens privately under the full hold before a joint Commit (E3-b), not after; the mathematical model counts completed logical events, not their physical publication fragments. No claims of actual reader admission, private stream, native correctness or proof-kernel certification are made.

## 5. Exact healthy logical price recurrence and regular line count

SOURCE E3-b: for x,y naturals let a=bits(x), b=bits(y), m=max(a,b), p=bits(2(a+b+2)), bits(0)=1, h(n)=bits(n) and h(tuple)=h(case)=1. The price q is a pair. One paid event for each reached priced expression (including entry). The normal count of *regular logical record lines* is E+L+2A+1, where E=paid events, L=reached let extensions and A=reached analyses. This uses PROGRAM-INPUT.md line 75 for each private event plus final projection, lines 134 and 136 for two analysis lines and one let extension. No ruled definition/matcher lines or reader line; ordinary and linked-exact use same number of regular logical lines, but selected fields differ. Not the number of physical probe lines or bytes. The exact canonical wire is not checked.

The recurrence for a given environment produces (value, total pair, E,L,A) by summing the ordered children's records and components and then one row as follows. This is exact, not an upper bound; the AST model executes it and a second implementation calculates its pair using block/scan equations (crosscheck.py).

| Written form | Row increment (W,C); E,L,A increments |
|---|---|
| literal or local | (1,0); 1,0,0 |
| top entry | (1,0) plus body; 1,0,0 |
| plain call | obtain ordered arguments, (1,0), then body; 1,0,0 |
| let | initializer then extended body; (0,0); 0,1,0 |
| case analysis | subject then selected body; (0,0); 0,0,1 |
| tuple j fields | (sum h(fields)+j+1,j+1); 1,0,0 |
| case tag | (h(payload)+2,2); 1,0,0 |
| Add | (a+b+3(m+1)+4p, bits(x+y)); 1,0,0 |
| Sub | (a+b+a+2(m+1)+4p,bits(max(x−y,0))); 1,0,0 |
| Compare | (a+b+4+4p+2m[a=b],2); 1,0,0 |
| Get inside | (2+bits(index),0); 1,0,0 |

Define q_op(x,y) as the row above and Q_op(x,y)=(2,0)+q_op(x,y) for two direct reads. Put O(x)=(bits(x)+7,5) for cons formation over obtained natural and list (tuple then case) without its children's reads. Each H/T of a bound pair costs (5,0) from the read, literal, Get. Additional closed pair recurrence used in crosscheck.py:

* Z(0)=Q_compare(0,0)+(1,0). Z(k)=Z(k−1)+Q_compare(k,0)+Q_sub(k,1)+(11,5). Rev of list u has (2+sum_{x in u}(20+bits(x)),5 length(u)). Last for L entries has (12L+2,0).
* A starts with (8,0)+O(1)+Z(n). At k=1..n add Q_compare(k,n)+Q_add(k,1)+(9,0)+Z(k), then new row cost; finish with Q_compare(n+1,n)+(3,0)+Last(n+1). Write a=f_(k-1)(m), b=f_k(m-k) or zero, s=a+b. Each consume step adds (41+2 bits(s),10)+q_add(a,b); each refill adds (9,0)+Rev of previous block of k new entries. End of row adds (4,0)+Rev of new row. These include all calls, reads and formations; no consume fees on the empty-row branch.
* B starts (14,5). For i=1..n add Q_compare(i,n)+Q_add(i,1)+(12,0)+O(p(i))+Scan(i); finish Q_compare(n+1,n)+(6,0). Scan offset d begins (6,0)+Q_add(d,1)+Q_compare(d,g). Miss adds (9,0). Hit adds twice Q_compare(sign,0)+(7,0)+q_add(chosenSubtotal,p(i−d))+Q_compare(phase,0) and an update: at phase0 add (8,0)+Q_add(g,k), at phase1 add (6,0)+Q_add(k,k)+(1,0)+q_add(2k,1)+(1,0)+q_add(g,2k+1)+Q_add(k,1)+Q_sub(1,sign). Finish scan with (1,0)+Q_sub(pos,neg). This accounts for both sign tests and the actual nested argument expressions. Cost comparisons use natural widths of the actual operands, including the 1-bit zero.

All positive rates include construction even on a content hit; no deductions for shared list tails or equal arithmetic results.

The following independent formulas give exact paid and structural counts. Let L=n+1, R(l)=11l+2 (rev paid), Z_E(k)=11k+4, Last_E(l)=8l+2, F_k=floor(n/k). The number of rowbuild consumes is L, not n, and the number of refills is F_k. Define

```
E_A = 10+Z_E(n)+6+Last_E(L)
      + sum(k=1..n) [15+Z_E(k)+24L+F_k(9+R(k))+4+R(L)] .
L_A = nL.
A_A = (n+1)+(n+1)+(L+1)
      + sum(k=1..n)[(k+1)+2(L+F_k)+1+F_k(k+1)+(L+1)] .
```

The first analyses are zeros(n), outer, last; each row adds zeros(k), old and front subjects, refill reverse and final reverse. Each consume adds one let. For B, let a_i,b_i be the number of positive k with g_-(k)≤i, g_+(k)≤i, respectively. A miss costs 19 paid, a first hit 36, a second hit 44; base scan on empty costs 4. Each of i offsets contributes two let extensions and two analyses; each hit adds two let extensions and three analyses. Then

```
E_B = 15+20n+sum(i=1..n)[4+19i+17a_i+25b_i].
L_B = sum(i=1..n)[2i+2(a_i+b_i)].
A_B = n+2+sum(i=1..n)[1+2i+3(a_i+b_i)].
```

These exact recurrence checks use numerical rows directly, not the site transpiler. They match all 128 frozen rows at both axes and at every count aggregated for line totals.

## 6. Freeze, runs and prices

INFERENCE: FREEZE.md and FROZEN-CODE.sha256 bind the plan and source before any model run; see actual start/end command times and logs. The two programs and an independent reference make no installed compiler input claim. Each computed value was separately compared to a product of geometric factors: starting polynomial 1, for k=1..420 build a fresh polynomial q by distributing each coefficient p[j] to indices j,j+k,...≤420 independently; no largest-part current-row recurrence or pentagonal terms. This evaluates the formal product, verifies all frozen n, and shares only elementary natural arithmetic. A second script separately calculates pairs/counts by equations above and checks both n30 start structures and grants; its post-run audit is explicitly retrospective. The independent checker imports neither primary model nor generated functions.

| n | Arm | p(n) | bits | W | C | Paid steps | Regular logical lines |
|---:|:---|---:|---:|---:|---:|---:|---:|
| 0 | A | 1 | 1 | 86 | 9 | 30 | 39 |
| 0 | B | 1 | 1 | 46 | 7 | 15 | 20 |
| 10 | A | 42 | 6 | 19,190 | 3,078 | 6,179 | 7,524 |
| 10 | B | 42 | 6 | 11,459 | 855 | 1,897 | 2,504 |
| 30 | A | 5,604 | 13 | 187,078 | 29,575 | 48,618 | 58,617 |
| 30 | B | 5,604 | 13 | 84,845 | 6,770 | 12,848 | 17,027 |
| 50 | A | 204,226 | 18 | 580,851 | 89,439 | 130,662 | 157,073 |
| 50 | B | 204,226 | 18 | 224,006 | 18,564 | 32,625 | 43,240 |
| 60 | A | 966,467 | 20 | 879,011 | 133,851 | 186,925 | 224,528 |
| 60 | B | 966,467 | 20 | 319,142 | 26,791 | 45,780 | 60,677 |
| 100 | A | 190,569,292 | 28 | 2,845,051 | 420,305 | 510,071 | 611,570 |
| 100 | B | 190,569,292 | 28 | 866,013 | 75,152 | 119,305 | 158,042 |
| 400 | A | 6,727,090,051,741,041,926 | 63 | 76,086,826 | 10,445,516 | 7,992,252 | 9,558,937 |
| 400 | B | 6,727,090,051,741,041,926 | 63 | 13,943,411 | 1,288,423 | 1,708,095 | 2,257,652 |
| 420 | A | 22,755,290,216,580,025,259 | 65 | 85,588,390 | 11,724,172 | 8,809,964 | 10,536,445 |
| 420 | B | 22,755,290,216,580,025,259 | 65 | 15,389,035 | 1,424,602 | 1,878,005 | 2,482,022 |

128/128 value comparisons, 128/128 independent work/construction/paid/let/analysis/line checks, 2 statically audited candidate documents. Total primary model paid events 25,907,834; largest run 8,809,964; neither frozen cap was hit. Both n=420 calls returned the same 65-bit natural, whereas p(400) still fits in 63 bits. No native host records emitted. The row-level ledger RESULTS.json contains per row counts and aggregate W,C; RUN.log and CROSSCHECK.log preserve actual check counts and measured command limits.

At n=30 the proposed starts' ordinary result is 5604. Both ordinary paid-fuel pair balances after normal return are exactly (0,0) with the supplied grant. Linked selection is the real unary `main.entry` first visit with selected debit (1,0) and the corresponding grant minus (1,0): A (187077,29575), B (84844,6770). These are expected logical projections, not installed byte streams. The input starts are compact UTF-8 JSON with LF, distinct catalogue contents, all sites in scope, complete analyses, positive arity, no rule-dependent B14 operand. Descriptor/source compatibility during actual load remains unverified.

## 7. Which compiler test to run

INFERENCE: B is the cheaper healthy logical test at n=420: 1,878,005 paid events versus A's 8,809,964, work 15,389,035 versus 85,588,390, construction 1,424,602 versus 11,724,172. This tests long arithmetic more efficiently, including two natural subtotal paths, a proved nontruncating Sub on potentially wide intermediates, repeated order tag selection and multiargument self tail replacement. B exercises additions and subtractions on wide values with long read-only histories and dense selection; it is not a claim of compiled speed. A is a distinct immutable-allocation and ownership exercise: row turnover, reversing block buffers and reversed accumulators, repeated cons with aliasing of values and tails, and ordinary calls suspended while the next row is built. Both hit multiargument call origin checks; neither covers malformed inputs, wrong-kind primitives, rule selection or interruption. Run the two n30 candidate starts first if an independent reviewer can bind the precise installed edition. A and B's different value transformations, plus the third coefficient convolution, give an independent semantic anchor; exact paid-pair and structural counts create separate predictions. No reason to run large native workloads before admission and normal replay of the small exact starts pass.

## 8. Replay boundary

PROPOSED: see COMMANDS.md for the serial Python run and the exact model limits. The generated MODEL-A.py.txt / MODEL-B.py.txt are readable model code, not repository source or compiler outputs. make_model.py creates all resolved definitions, checks shape and evaluates strictly in source order using only the provided prices; q and count totals in crosscheck.py are independently formulated. The model is deliberately content-based, does not intern or emulate ticket moves, publication, partial byte delivery, or physical storage, and does not contact an installed evaluator. Those checks are NOT RUN. The reviewer should bind actual input descriptor and actual compiled image, check positions/visits/activations/origins and full line/wire equality on both n30 starts, and independently review the proof. The author packet does not claim review, owner decision, release or installation.
