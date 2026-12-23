# Exact logical tariff recurrences and fixed-width extrema

SOURCE: E3-b 18 priced rows and 7 structural rows, E3-c self-call rule; 0265 §§2–3. Executable model cost_model.py counts these rows for normal return, not physical work, live-cell peak, native depth, emitted record line count or compiler speed. Work, construction, and successful paid event count are triples (W,C,E). Addition componentwise. A number of comparisons is tracked separately. Each paid step=one Commit; structural records may add more lines than E. Event totals do not establish actual emitted wire.

Let b(x)=max(1,binary length(x)), u(x)=b(x) for natural item, u(x)=1 for pair item; K(x) denotes key. For two item keys of widths a,b, m=max(a,b), p=b(2(a+b+2)) (here b(·) denotes bit length function), their paid Compare row is H=(a+b+4+4p+2m [a=b], 2, 1). Child key selections are (2,0,2) for natural, (10,0,6) for pair (each get uses local/index literal/inside get price 3). Use Q(x,y)=H plus the corresponding child selections. Q's construction is always 2. A local or literal is (1,0,1); each ordinary call (1,0,1) plus own arguments and reached body. Each get of a pair field named by local plus index 0 or 1 is (5,0,3). cons formation excluding children is (u(x)+7,5,2): tuple=(u(x)+4,3,1), case=(3,2,1). The list's contribution is one regardless of length; item may be a pair. A named cons adds two local reads. No charge for let or analysis of an obtained subject, whose expression still pays. No memo hits avoid rows.

INFERENCE: by explicitly generated ASTs in LIBRARY-*.txt and R1–R15 of 0265, this table lists every normal-return branch's local price not including any nested function bodies. It includes actual reads and call events for those nested calls. For each branch sum local price plus body price(s), recursively:

| Definition, branch | Local triple | Additional body(s) |
|---|---:|---|
| main IR/MR/MT | (3,0,3) | sort body (includes top entry in local triple) |
| main IT | (4,0,4) | sortT body |
| rev nil | (2,0,2) | none |
| rev cons x | (u(x)+22,5,13) | rev tail |
| sortR nil | (2,0,2) | none |
| sortR cons x,t | (16,0,12) | sortR(t), insR(x,sorted t) |
| insR nil | (u(x)+10,5,5) | none |
| insR stop at y | (11,0,7)+Q(x,y)+(u(x)+9,5,4) | none |
| insR pass y | (11,0,7)+Q(x,y)+(u(y)+11,5,6) | insR(x,t) |
| sortT nil | (2,0,2) | none |
| sortT cons | (18,0,14) | insT then sortT |
| insT nil | (u(x)+13,5,8) | rev(prefix,r) |
| insT stop at y | (11,0,7)+Q(x,y)+(u(x)+12,5,7) | rev(prefix,r) |
| insT pass y | (11,0,7)+Q(x,y)+(u(y)+12,5,7) | insT on shorter s |
| split stop even | (10,3,6) | rev(prefix,nil) |
| split stop odd | (16,3,10) | rev(prefix,nil) |
| split continue x | (u(x)+35,5,22) | split on fast shortened by 2 |
| sortMR nil | (2,0,2) | none |
| sortMT nil | (2,0,2) | none |
| sortMR/MT singleton | (8,0,6) | none |
| sortMR n≥2 | (28,0,22) | split, both sortMR bodies, mergeR |
| sortMT n≥2 | (29,0,23) | split, both sortMT bodies, mergeT |
| mergeR x empty | (2,0,2) | none |
| mergeR y empty, x not | (3,0,3) | none |
| mergeR both, choose v | (22,0,14)+Q(xh,yh)+(u(v)+11,5,6) | mergeR |
| mergeT x empty | (4,0,4) | rev(acc,y) |
| mergeT y empty, x not | (5,0,5) | rev(acc,x) |
| mergeT both, choose v | (22,0,14)+Q(xh,yh)+(u(v)+12,5,7) | mergeT |

Illustrative audit: insR pass reads s (1), two Gets each (5), compares two fresh keys (Q), reads y(1), two recursive args x,t(2), pays call(1), cons formation (u(y)+7,5,2); sum exactly its row. split continue reads fast (1), get f1 (5), reads f1 (1), gets f2 (5), reads slow (1), both get x/t (10), calls split(t,f2,cons(x,pfx)) with arguments (4 reads, cons formation u(x)+7,5,2), call (1): W=u+35, C=5, E=22. The slow nil branch under the continue condition is syntactically covered but impossible by split invariant; its two-root-literal tuple is not priced in the domain theorem. Every real execution is finite by PROOF.md; independent AST interpreter and specialized formulas agree on all 968 sample executions and eight primary start documents. Proof is by composition of sequential child prices and induction on decreasing measures, not empirical regression.

## 1. Uniform-width formulas

INFERENCE: fix bit width B for each key, B≥2, and payload arbitrary admitted contents for pair lists (price depends on key width, not payload size). Let u=B (natural) or 1 (pairs), q=4B+4+4b(4B+4)+2 (natural) or +10 instead of +2 (pairs); e=3 or 7. All reached Q=(q,2,e). To make the two extrema attainable with distinct values in one width class, require n≤2^(B−1). Where this condition is not met, formulas are still componentwise bounds, but upper or lower optimum at fixed B may not be attained. There is no finite size-only natural/comparison work maximum without a key width restriction; n≥2 can force arbitrarily wide paid comparisons. IR/IT natural singleton also constructs a cons with width-dependent contribution, while unchanged merge singleton does not. Construction and paid counts have combinatorial bounds independent of numeric widths. We do not claim an exact cross-width minimum jointly over all arbitrary key sequences: chosen tariff and data domain matter.

**Insertion formula.** During insertion into a sorted list of size m, scan j entries before a stop comparison (j<m) or reach nil (j=m). Let S=sum j over all n insertions, U=#stop comparisons, V=n−U=#nil finishes. S≥0, S≤n(n−1)/2, U≤n−1, and total comparisons S+U. IR:

    P=(3,0,3)+n(16,0,12)+(2,0,2)
      +V(u+10,5,5)
      +U(u+20+q,7,11+e)
      +S(u+22+q,7,13+e)

IT:

    P=(4,0,4)+n(18,0,14)+(2,0,2)
      +V(u+13,5,8)
      +U(u+23+q,7,14+e)
      +S(u+23+q,7,14+e)
      +S(u+22,5,13)+n(2,0,2)

Last line is reversed-prefix replay, once per insert. For each insertion, increasing j by one adds one pass branch price; at j=m−1→m replace a stop branch by a pass and nil branch (extra cost positive componentwise), so price strictly increases in j for W,C,E, except comparisons for that last transition tie. Thus jointly minimal at j=0 (each insertion except first stops, S=0,U=n−1); maximal j=m (S=choose(n,2),U=0). n=0 empty sums. IR minimum ascending (or equal); maximum descending distinct. IT minimum descending distinct; maximum ascending (or equal). Freeze shorthand "min ascending/equal max descending" applied to suffix-first only: prefix-first reverses this. Difference inherent in stable tie branch/traversal direction; retained. All are ordinary semantic patterns, no claim of actual stack failure or large actual input.

**Merge formula.** For n≥2 put a=floor(n/2), b=n−a. Split price exact (slow left prefix entries all width u):

    D(n)=a(u+35,5,22)+(10+6*(n mod 2),3,6+4*(n mod 2))
        +a(u+22,5,13)+(2,0,2).

Let L be number comparisons in merge (also chosen prefix length); r=1 iff right empties while left nonempty, else r=0. With both halves initially nonempty, min(a,b)=a≤L≤n−1; when a<b, minimum L=a forces left empty; when equal lengths, left-empty still lower local base cost. Hence all componentwise minima attained by L=a,r=0 and maxima by L=n−1,r=1. Merge body price:

    M_R(n,L,r)=L(u+33+q,7,20+e)+(2+r,0,2+r)
    M_T(n,L,r)=L(u+34+q,7,21+e)+(4+r,0,4+r)
               +L(u+22,5,13)+(2,0,2).

Let T_R(0)=T_T(0)=(2,0,2); T_R(1)=T_T(1)=(8,0,6).

    T_R(n)=(28,0,22)+D(n)+T_R(a)+T_R(b)+M_R(n,L,r)
    T_T(n)=(29,0,23)+D(n)+T_T(a)+T_T(b)+M_T(n,L,r).

Add wrapper (3,0,3). Use min L=a,r=0 or max L=n−1,r=1 at every node to bound full tree. Both attainable simultaneously across nodes: ascending contiguous distinct ranks or all equal for min (left first). For max, construct rank assignment recursively: largest rank to left, next-largest to right; any a−1 remaining smallest ranks to left and remaining to right; recurse within both lists using assigned ordered ranks. Each child remains sorted by ranks on return, and final two globally ordered entries belong to right then left. Thus the two fronts persist until comparison n−1, right empties then. Recursive assignment only mathematical for n10000; supplemental small controls n≤10 check construction. Proof of maximal L relies on last two different sides, not alternating entire merge. n=0,1 never reaches split/merge.

**Open-call depth:** counts active sequence of paid body invocations including top entry, with E3-c self replacement; does not count expression frames, physical holders, pending records, stack bytes, or allocations. IR exactly n+2 (sortR chain reaches nil; insertion depth along that chain ≤n+2). IT exactly 2 at n=0, 4 otherwise (main, sortT, insT, rev); sortT, insT, rev self calls replace. MR relative depth d(0)=d(1)=1 for sort body; n≥2 d(n)=max(3,1+d(a),1+d(b),2+L). Top adds one. Thus simultaneous min/max L also bounds depth. MT replaces merge chain and reverse, so replace 2+L by 3; d(n)=ceil(log2 n)+2 for n≥2 and main adds one. No claim mergeT has no temporary list; it constructs a prefix and restores with five extra logical construction cells per chosen item. Compare this tradeoff to MR's pending frames.

## 2. Symbolic price tables and freeze correction

Original SYMBOLIC.json contains B=14 rows for n10/100/10000 (formula upper/lower bounds, not runs). B=14 allows only 8192 distinct keys; extreme IR max and IT min needing 10000 distinct are not attained in that restricted domain, and all other unproved attainability at n10000 left unclaimed. This was a frozen overstatement of attainability, not a result change. Supplemental SYMBOLIC-TIGHT-B15.json evaluates identical formulas at B=15, enough ranks for all n≤10000, and thus gives actual extrema on that width domain. No length-10000 list created or run. Extrema construction checked separately on small uniform-width n≤10. Table columns W / C / paid events / open-call depth; all exact integer formulas conditional on successful logical run.
| n | item | arm | smallest | largest |
|---:|---|---|---:|---:|
| 10 | naturals | IR | 1351 / 68 / 256 / 12 | 6310 / 365 / 895 / 12 |
| 10 | naturals | IT | 1422 / 68 / 327 / 4 | 8091 / 590 / 1596 / 4 |
| 10 | naturals | MR | 3920 / 282 / 1237 / 8 | 5349 / 352 / 1476 / 12 |
| 10 | naturals | MT | 4535 / 357 / 1492 / 7 | 6344 / 477 / 1871 / 7 |
| 10 | pairs | IR | 1283 / 68 / 292 / 12 | 5900 / 365 / 1075 / 12 |
| 10 | pairs | IT | 1354 / 68 / 363 / 4 | 7051 / 590 / 1776 / 4 |
| 10 | pairs | MR | 3410 / 282 / 1297 / 8 | 4779 / 352 / 1576 / 12 |
| 10 | pairs | MT | 3815 / 357 / 1552 / 7 | 5424 / 477 / 1971 / 7 |
| 100 | naturals | IR | 14401 / 698 / 2596 / 102 | 652555 / 35150 / 80905 / 102 |
| 100 | naturals | IT | 15102 / 698 / 3297 / 4 | 841356 / 59900 / 150906 / 4 |
| 100 | naturals | MR | 77565 / 5669 / 22259 / 53 | 114158 / 7468 / 28269 / 102 |
| 100 | naturals | MT | 90068 / 7249 / 27178 / 10 | 136427 / 10333 / 36786 / 10 |
| 100 | pairs | IR | 13793 / 698 / 2992 / 102 | 621455 / 35150 / 100705 / 102 |
| 100 | pairs | IT | 14494 / 698 / 3693 / 4 | 740956 / 59900 / 170706 / 4 |
| 100 | pairs | MR | 66821 / 5669 / 23523 / 53 | 101872 / 7468 / 30561 / 102 |
| 100 | pairs | MT | 74900 / 7249 / 28442 / 10 | 116119 / 10333 / 39078 / 10 |
| 10000 | naturals | IR | 1449901 / 69998 / 259996 / 10002 | 6549755005 / 350015000 / 800090005 / 10002 |
| 10000 | naturals | IT | 1519902 / 69998 / 329997 / 4 | 8449635006 / 599990000 / 1500090006 / 4 |
| 10000 | naturals | MR | 15321593 / 1128333 / 4144835 / 5003 | 23710870 / 1541396 / 5512041 / 10002 |
| 10000 | naturals | MT | 17826692 / 1451373 / 5099342 / 17 | 28458311 / 2159481 / 7292674 / 17 |
| 10000 | pairs | IR | 1389893 / 69998 / 299992 / 10002 | 6249645005 / 350015000 / 1000070005 / 10002 |
| 10000 | pairs | IT | 1459894 / 69998 / 369993 / 4 | 7449595006 / 599990000 / 1700070006 / 4 |
| 10000 | pairs | MR | 13124921 / 1128333 / 4403267 / 5003 | 21160144 / 1541396 / 6006509 / 10002 |
| 10000 | pairs | MT | 14725508 / 1451373 / 5357774 / 17 | 24176947 / 2159481 / 7787142 / 17 |

Prices for the two ordinary 12-number / 8-pair starts have actual varying key widths and are in START-EXPECTED.json, not obtained from this uniform-width table. No exact wall-time or installed machine-work bound follows. Programmatically reproducible prices use the frozen branch recurrence in cost_model.py, and actual syntax-tree prices on the small control in starts.py.
