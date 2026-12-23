# 0298 — permutations with inv = maj, by cycle type

**Verdict: PARTIAL, bounded author evidence.** No cycle-type-refined product formula or convincingly subfactorial counting algorithm was found. A proved suffix-feasibility method avoids examining every completed permutation (13.6-fold fewer completed words at n=9), but still visits many prefixes. To complete the fallback we supply a fully specified candidate E3 program, a proof of its interval cuts and tally, and exact logical prices from a reference-row *model* for n=1..5. **NOT RUN:** actual E3 reference evaluator/native image, installation, private event/public projection replay and independent external review; none is claimed to pass. No novelty claim. The search was bounded, not a proof that there is no earlier formula.

**INFERENCE (executed).** Three per-type enumeration checks agree through n=9, including 3,634 matches in all 22 cycle partitions at n=8 and 26,620 in all 30 at n=9. A distinct standardized recurrence agrees on all nine unrefined totals. Exact modeled prices and the per-type output of the candidate program agree with the independent count through n=5. All frozen computational bounds were respected.

## 1. Scope, source binding and literature

SOURCE: all 20 input blobs were obtained as bytes from the public LoomLang Git objects named in card 0298: base `7bae139e15a710fc57c1136afbb8a795c8b267cc` and the prior public author delivery at `71bbdec6afef74da47f736d8ad8ce100ea0d90b3`. The SHA-256 of each byte stream was recomputed against the supplied list before use; see INPUT_BINDINGS.json and HASHES.txt. No other repository source files used. In particular, E3 is the draft at `compiler/m2/editions/E3/EDITION.md`, not an accepted future edition. The historical `dot-deliveries/2026-12-22-DOT-0227-QUESTIONS-WITHOUT-A-FORMULA/REPORT.md`, question P, supplies n≤7 and reports n8 as NOT RUN in that delivery; this card independently names the n8 target. We distinguish these.

Use the zero-based word p=(p_0,...,p_{n-1}) of 0,...,n−1, the map i↦p_i, inv counting i<j with p_i>p_j, and maj=sum of k∈{1,...,n−1} with p_{k−1}>p_k. For cycle partition λ, define F_λ(x,y)=Σ_{type(p)=λ} x^{inv(p)}y^{maj(p)}, and a_λ=[z^0]F_λ(z,z^{-1}). Shift both labels and mapping by one to obtain the usual one-based convention; statistics and cycle lengths are invariant under that simultaneous relabeling.

### Closest sources (accessed 2026-12-23 UTC)
All links below lead to the primary publication, abstract or author manuscript; quotations are short, from the accessed text.

| SOURCE | Decisive material | INFERENCE: scope/limit |
|---|---|---|
| D. P. Roselle, *Coefficients associated with the expansion of certain products*, Proc. AMS 45 (1974), DOI [10.1090/S0002-9939-1974-0342406-X](https://doi.org/10.1090/S0002-9939-1974-0342406-X); as stated and used by Joshua P. Swanson, *On a theorem of Baxter and Zeilberger via a result of Roselle*, preprint 2019 and journal 2022, [arXiv:1902.06724](https://arxiv.org/abs/1902.06724), Theorem 2.2 | Exact generating function Σ_n H_n(p,q)z^n/((p)_n(q)_n)=∏_{a,b≥0}(1−p^a q^b z)^{−1}. Swanson’s Definition 2.1: “bivariate” inv/maj “generating function on” the symmetric group (math notation paraphrased). The original Roselle paper was located bibliographically; the exact displayed equation was read in Swanson, not independently transcribed from Roselle. | H_n sums over the full symmetric group. The partition sums in Swanson §2 are about repeated values in multisets of pairs/partitions of set blocks, not cycle type of the underlying permutation. The diagonal is obtainable with this product but not its individual λ components. |
| Andrew Baxter & Doron Zeilberger, *The Number of Inversions and the Major Index of Permutations are Asymptotically Joint-Independently Normal*, 2010/second edition 2011, [author-hosted PDF, combinatorial interlude pp.5–6](https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimPDF/invmaj2ndEd.pdf) | “When you chop off i from π to form π′ you always lose n − i inversions”. Equation (Fni) obtains the bivariate enumerators by final letter, standardizing the survivors. The asymptotic independence is a limit theorem, not an exact class-specific diagonal count. | We implemented its Laurent specialization as a separate aggregate check. Removal and standardization change the map's domain and range differently, so the proof does not preserve conjugacy type. |
| Adriano Garsia & Ira Gessel, *Permutation Statistics and Partitions*, Adv. Math. 31 (1979), 288–305, [author-hosted PDF](https://people.brandeis.edu/~gessel/homepage/papers/perm-stats.pdf), opening paragraph | “A generating function for the joint distributions of the five statistics in (1.1) may also be obtained.” The result refines the inversion/major/descent statistics with inverse-side descent and major information. | This is additional exact unrefined statistic information; it does not assert a cycle-type-indexed inv/maj polynomial. |
| Ira Gessel & Christophe Reutenauer, *Counting permutations with given cycle structure and descent set*, JCTA 64 (1993), 189–215, [publication abstract](https://www.sciencedirect.com/science/article/pii/009731659390095P), [doi](https://doi.org/10.1016/0097-3165(93)90095-P); [earlier Reutenauer abstract](https://www.mat.univie.ac.at/~slc/s/s21reut.html) | “the scalar product of two special characters of the symmetric group”; early abstract states the functions are attached to cycle structure and descent set. A second open attempt on the journal text errored; the abstract, not the proof, was verified. | Since maj is determined by Des, this gives its exact marginal conditioned on λ, and its refinement by every descent set. Inversion number is not a function of (λ, Des): explicit predicate separator below. No valid inference from a product of the two marginal distributions. |
| John Shareshian & Michelle Wachs, *Eulerian quasisymmetric functions*, Adv. Math. 225 (2010), 2921–2966, [publication abstract](https://www.sciencedirect.com/science/article/pii/S0001870810001933), [author preprint](https://arxiv.org/abs/0812.0764) | “major index and excedance number on permutations of fixed cycle type”. Their Q_{λ,j} organizes cycle type/number of excedances and DEX descent data and specializes to the joint maj/exc enumerator. | exc is not inv. A change of Mahonian statistic must preserve the other observations to answer this card; the fixed-cycle-type formula for exc/maj is not that change. |
| Jesse Campion Loth, Michael Levet, Kevin Liu, Eric Nathan Stucky, Sheila Sundaram, Mei Yin, *Permutation Statistics in Conjugacy Classes of the Symmetric Group*, 2023 preprint [arXiv:2301.00898](https://arxiv.org/abs/2301.00898), abstract and introduction | “explicit formulas for the first moments of several statistics by conjugacy class”. The paper gives a framework for weighted inversion statistics and higher moments under sufficiently long cycles. | Moments and long-cycle independence results are not the finite exact joint law on every λ. A first moment does not determine a diagonal mass. This is the strongest newer lead to extend, not an answer we verified. |

SOURCE: [OEIS A207018](https://oeis.org/A207018) also lists the unrefined sequence 1,1,2,4,10,28,116,576,3634,26620,... with n=0 included. It is used as an external sanity cross-reference, not as a proof of any refined count. The exact literature claims above are about their stated statistics, not priority of the result in this packet.

**Searches and negative scope.** Mathematical search terms used, including the following literal combinations:
- permutations inversion major index equal diagonal joint distribution cycle type inv maj descent Gessel Reutenauer
- joint distribution inversion number major index permutations cycle type inv maj conjugacy class Mahonian
- Shareshian Wachs Eulerian quasisymmetric functions cycle type descent excedance
- Gessel Reutenauer counting permutations with given cycle structure and descent set 1993 pdf
- permutations inv maj equal inversions major index joint diagonal enumeration product formula 3634
- joint distribution permutation bimahonian polynomials inv maj Foata Zeilberger inversion major index equality
- "inversions" "major index" "cycle type" permutations distribution joint
- "inv" "maj" "conjugacy classes" permutations statistic joint
- "inv" "maj" "3634" permutations
- Baxter Zeilberger number inversions major index permutations recurrence ending integer
- Roselle 1974 permutations by number of inversions major index generating function joint distribution product Roselle inv maj
- permutations inversion major index cycle type joint distribution conjugacy classes "inversion" "major" "cycle" exact
- "major index" "inversions" "cycle type" joint distribution permutation statistics conjugacy class inv maj exact count
- "inversions" "major index" "conjugacy classes" "joint" distribution permutation mathematics
- "inv" "maj" "cycle type" permutation generating function joint distribution
- Garsia Gessel permutation statistics and partitions 1979 descent inversion major index generating function primary paper
- Roselle coefficients associated expansion certain products 1974 Duke Mathematical Journal Roselle journal pdf

No verified exact refined diagonal formula found in these sources. Search coverage is limited to the results and primary passages retrieved, not all thesis databases or all full text. No claims made from community pages or snippets of a source whose decisive result is not accessible.

## 2. Exact methods and why the shortcut stops

INFERENCE (proof). Let there be k chosen prefix labels, m=n−k labels remaining in sorted set U, and previous label v (sentinel with zero smaller labels at k=0). Define i as the sum of all inversion contributions of earlier chosen labels to the remaining labels *at their times of choice*, and j as the contribution to maj of already decided edges. Then i counts every inversion whose first position is already chosen; the unknown inversion count lies in [0,binom(m,2)]. The unknown maj lies in [0, Σ_{a=k}^{n−1}a] (including zero at k=0). Thus a completion with equality can exist only if i≤j+Σ_{a=k}^{n−1}a and j≤i+binom(m,2). Strict violations allow a cut, equality stays. This does not depend on cycle type and cannot lose any passing permutation.

When choosing the j'-th label of U (zero-based), it contributes j' inversions, because precisely j' smaller labels remain. It adds k to maj iff the previous label exceeds it. At next step, m decreases by one and the bounds become U_inv−(m−1) and U_maj−k. At m=0 both bounds vanish and equality is exact. This incremental method uses the same definition as the direct pair count without the same implementation.

INFERENCE (stronger rank method). We can go beyond intervals without storing the entire suffix: r is the number of remaining labels smaller than v. For fixed n, let G(m,r) be all achievable future differences inv−maj. It satisfies
```
G(0,r) = {0}
G(m,r) = union over 0 <= t < m of
         {t - (n-m)*[t<r] + z : z in G(m-1,t)}.
```
Proof: choosing rank t adds t inversions and adds n−m to maj exactly when t<r. After deletion, t remaining labels are smaller than the selected label, regardless of their numerical values. All choices are represented once by their ranks. Induct on m to conclude both inclusion directions. Hence retaining precisely the prefixes where −(i−j)∈G(m,r) is sound and complete. At the first choice k=0, set r=0; the initial nonexistent adjacency then costs zero. The m=0 set requires exact difference zero. G can be precomputed as sets of integers of width O(n²) with O(n²) states; naive time O(n^5), storage O(n^4). The output cycle statistic still requires retaining the permutation labels.

Every successful word is generated exactly once by the unique sequence of ranks in its successively smaller U sets. Every live prefix in the exact arm has at least one passing extension, so the number of live prefixes is at most (n+1)a_n; at most n children can be tested per live prefix. This is output-sensitive, but not a polynomial bound on a_n. Incremental rank pruning visits far fewer *complete words*, yet a visited prefix and a direct full-word calculation are not equivalent units. No measured wall-time win asserted, and a_λ still needs cycle computation. This is the useful partial shortcut, not a proven rapid cycle-index formula.

**Why type+descent is insufficient.** Executed separator (audit.py, n=5): zero-based words 03241 and 14230 both have type (1,1,3) and ordinary descent set {2,4}, hence maj=6. The first has inv=4, the second inv=6. Their equality predicates differ. This refutes the pointwise claim that the type/descent invariant determines equality. The inverse symmetry also fails: 120 has inv=maj=2, whereas its inverse 201 has inv=2, maj=1 and the same cycle type (3). These are not impossibility theorems about all enumerative formulas.

**Marginal control.** For unrestricted permutations let F_{m,i}(z) count z^{inv−maj} of length m ending in zero-based rank i. Base F_{1,0}=1. Removing the final i standardizes earlier labels, so the previous final rank t≥i iff its original label exceeded i. Appending i adds m−1−i inversions, and a descent of weight m−1 iff t≥i. Hence
```
F_{m,i}(z) = Σ_{0≤t<m−1} z^(m−1−i−(m−1)*[t≥i]) F_{m−1,t}(z).
```
Summing the zero coefficient recovers the unrestricted a_m. This recurrence is the diagonal Laurent specialization of Baxter–Zeilberger's final-rank recurrence (their (Fni), one-based). It ran 3,628 coefficient updates through m=9 and agreed with every total. It forgets the actual position-to-label map, so it does not recover type labels. Proposed next mathematical experiment: a partial-permutation DP retaining open directed path endpoints and sizes, plus closed cycle lengths and the final-rank difference state; two prefixes can merge only if all those descriptors match. This is a state-sufficiency hypothesis, not a demonstrated saving or a claim of novelty.

## 3. Bounded results (all exact Python author checks)

INFERENCE (executed): direct word enumeration uses pair counts and undirected union-find components of the permutation graph (exactly its directed cycles); prefix enumeration uses incremental charges and a separate cycle-following traversal. Each has independent traversal and cycle extraction; both necessarily share the definitions of order and descents. Compare full maps, not just totals. Exact suffix arm and interval arm share prefix enumeration code, distinct pruning conditions. The independent Laurent marginal adds a separate counting route. All results are in COUNTS.json; logs include visits and separators. Size n=7 reproduces 77 single 7-cycles and 102 of type (1,6) from prior 0227.

| n | n! direct complete | matches | nonzero types | interval prefix nodes | exact G prefix nodes |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 | 2 | 2 |
| 2 | 2 | 2 | 2 | 5 | 5 |
| 3 | 6 | 4 | 3 | 16 | 14 |
| 4 | 24 | 10 | 5 | 63 | 43 |
| 5 | 120 | 28 | 7 | 306 | 152 |
| 6 | 720 | 116 | 11 | 1,773 | 691 |
| 7 | 5,040 | 576 | 15 | 12,044 | 3,752 |
| 8 | 40,320 | 3,634 | 22 | 93,573 | 24,667 |
| 9 | 362,880 | 26,620 | 30 | 819,226 | 187,274 |

At n=9 exact G visits 187,274 prefixes, compared with 819,226 for interval cuts, tests 79,658 failed prefixes, and reaches only 26,620 successful completed words; its suffix table has 46 nonempty-state computations including the terminal states. The raw arm examines 362,880 words. Compared with the uncompacted interval arm this is 77.1% fewer prefix visits; compared with raw full-word count it is 51.6% as many visits, but these units are not a wall-time comparison. No cap met: 2,000,000 candidates or prefixes per size per arm. See COUNT-LOG.txt. These runs use integer arithmetic in Python, not a run of the Loom implementation.

### Complete n8 refined row
| Type (ascending parts) | Count |
|---|---:|
| 1,1,1,1,1,1,1,1 | 1 |
| 1,1,1,1,1,1,2 | 3 |
| 1,1,1,1,1,3 | 14 |
| 1,1,1,1,2,2 | 18 |
| 1,1,1,1,4 | 51 |
| 1,1,1,2,3 | 94 |
| 1,1,1,5 | 130 |
| 1,1,2,2,2 | 30 |
| 1,1,2,4 | 234 |
| 1,1,3,3 | 106 |
| 1,1,6 | 337 |
| 1,2,2,3 | 120 |
| 1,2,5 | 352 |
| 1,3,4 | 315 |
| 1,7 | 572 |
| 2,2,2,2 | 11 |
| 2,2,4 | 90 |
| 2,3,3 | 95 |
| 2,6 | 257 |
| 3,5 | 243 |
| 4,4 | 112 |
| 8 | 449 |

All n1..9 rows, including the 30 types of n9, are in COUNTS.json, with zero absent partitions. No additional size evaluated.

## 4. Proposed fallback E3 program and proof

SOURCE: EDITION.md E3-a–c defines a3b-pair (analysis enabled), a positive-arity call, ordered children, distinct supplying events, case contribution 1, selected continuation and full coverage, ordinary call/return, and the B14 check. PROGRAM-INPUT.md supplies the literal/local/let/call/tuple/case/prim/get/analysis site grammar and binder spellings. Descriptor.json pins the row definitions. The arithmetic and successful Get formulas follow ADD.md, SUB.md, COMPARE.md and GET.md. TUPLE.md and CASE.md include older b4-pair domain restrictions; E3-b explicitly supersedes these through case-contribution-one (CASE.md), so every list case contributes one. CALL.md supplies the earlier positive-arity charge; E3-b and E3-c govern the actual argument-witness and control rules. The separate LET, ANALYSIS, RESULT, OUTCOME and OBSERVATION pages distinguish control from visible evidence. LENGTH, MATCH and UNMATCHED are present but their operations are unused. No external function or solver assumed.

PROPOSED: PROGRAM.json gives the complete site graph, declarations and fixed pool for a plain unary `main(n)` (a3b-pair). The executable generator/desk price evaluator is e3_model.py (15 definitions). The graph itself uses only E3 local, literal, let, call, tuple, case, case_of, get, and natural add/sub/compare. No host operation occurs in the candidate E3 expression. All lists encode `list.0(empty)` and `list.1(tuple(head,tail))`. The input is one admitted natural n. The result is the association list of (ascending cycle partition, count), with no duplicate keys. The program enumerates only through its interval-pruned search, not the exact G arm; the two are separately proved above. The output table is sorted by the outside Python checker only for comparison: sorting is not an uncharged E3 operation.

**Instantiation contract.** Supply the generated program/declarations/pool of PROGRAM.json in an E3 M2-offer-1 start. A distinct input natural goes in the pool once (zero/one already have labels; reuse rather than duplicate them). Map the single offered handle to that label under admissions. Select `["main","entry",1]`; profile a3b-pair, export b, scope serial-root, no-external-interruption; builtin_pool is empty, both W and C are supplied, all obsolete mode/fixture/statement/result-map/reading fields absent. For n1..5 use the grant pair below or a larger one. The batch/start, admission identities, descriptor/canonical/hash labels and build context must be bound independently to the actual reader and installed artifact as demanded by E3-a and PROGRAM-INPUT; no installed identities assumed or fabricated. The program is supplied in exact graph form, not a claimed full installed purchase capture.

**Complete definitions by role.** The actual tree nodes are in PROGRAM.json; these are their mathematical contracts.
- range(m,a) prepends m−1 down to 0 to a; tri(m,a) adds m−1 down to 0 to a. Both recurse on m−1 until m=0. rev(a,b) pops heads from a onto b.
- search(n,m,k,prev,inv,maj,u,h,pre,rest,tab) receives sorted remaining list rest of length m, reversed chosen prefix pre of length k=n−m, u=binom(m,2), h=Σ_{a=k}^{n−1}a, inv and maj as defined in §2, and current tally tab. For m=0 leaf compares equality. Otherwise strict bound violations return tab unchanged; remaining states use scan.
- scan takes m−1, k, updated bounds u−(m−1), h−k, pre; its rest is the as-yet untried suffix of the candidates, skipped is their already-tried prefix reversed, j is its length, tab is accumulated. For each x at the current head, reconstruct the remaining ascending list by rev(skipped,tail), charge rank j, push x on the reversed prefix, increment k by 1, and apply desc(prev,x,k,maj), which adds k iff prev>x (k=0 harmless). Recursively search that extension, then continue scan with x added to skipped and j incremented. Eventually the current scan rest is nil and it returns the tab. The invariant is precisely the unique rank enumeration and interval proof above. Every update to bounds is nonnegative so truncated Sub equals ordinary nonnegative difference.
- leaf reverses pre into permutation word only if inv=maj; typekey receives the word, initial sorted list of all vertices and empty lengths. idx(a,i) follows the zero-based list positions. remove(a,x) returns the list omitting its unique x. walk(p,x,start,todo,len) removes x, looks up successor p[x] and increments len. If successor=start, return remaining list and length; otherwise recurse from successor. The cycle lemma is elementary: a bijective finite map decomposes into disjoint directed cycles. Starting at any unvisited vertex and following successors must return to that vertex before repeating another, and cannot step into a previously closed cycle. Thus every idx is in range and every remove finds exactly one item. walk strictly decreases remaining unvisited size; nil fallback in idx/remove is never needed on this domain. typekey restarts at the first remaining vertex and insert maintains nondecreasing lengths. By induction it returns the complete ascending cycle-length partition.
- same compares two natural lists componentwise, returning 1 only when equal length and equal fields, else 0. bump finds exactly the matching key and increments its count or appends a new pair at the nil base. Induction on table length preserves unique keys and increases the selected count exactly once. main calls tri, range, then search with empty prefix, inv=maj=0, and empty table.

Thus termination (strictly decreasing finite subroutine lists/counters and finite search), soundness, completeness and tally uniqueness follow. No choice analysis sees the wrong tag. For every call under the design each argument's producer is a separate reached paid root (or let-body root if present); each argument has a separate occurrence subtree and even equal values are read/formed separately. No origin is passed in lieu of reading. This establishes the argument-event distinction in the uninterrupted abstract execution, not a measured holder/ticket machine invariant. All B14 primitive operands, after peeling let bodies, are non-analysis; calls are not inspected through by the B14 rule. Audit.py checks all 15 definitions, all 27 analyses (full choices), all 61 primitives, all 22 get sites, call arities and 215 written argument positions. Local binders match d.parameter, d.site, and d.site.bN. All written sites reached by a tree visit per definition, no sharing. Runtime admission, image binding, actual ticket records and physical storage limits remain NOT RUN.

### Exact modeled prices n=1..5

SOURCE (E3-b): b(x)=max(1,bit length of x), a,b operand widths, m=max(a,b), p=b(2(a+b+2)). Natural Add costs W=a+b+3(m+1)+4p, C=b(x+y). Natural Sub costs W=a+b+a+4p+2(m+1), C=b(max(x−y,0)). Natural Compare costs W=a+b+4+4p+2m·[a=b], C=2. Tuple j fields W=Σ h(field)+j+1, C=j+1, with h(width on natural,1 on every tuple/case). Case formation W=h(payload)+2, C=2. Inside Get W=2+b(index), C=0. Local, literal, ordinary call and top entry each (1,0). Let, analysis, return transfer are structural, so no paid event. Intern hits do not reduce the price; construction is cumulative logical construction.

INFERENCE (model): evaluator traverses the actual generated site trees left to right, one tariff at each priced node, one top entry, no extra callee entry. It uses a separate representation of values (integers, tuples and tagged cases), measures widths exactly, and checks every reached Get is inside and natural-operand operation is well-kinded. It only visits the selected analysis branch. There is no grant shortfall or external interruption in the priced trace; W and C below are the exact cumulative prices of these abstract runs, sufficient as grants since every debit is nonnegative. Computed table agrees with the independent enumeration at n1..5. Per-row counts and W/C sums are PRICES.json and PRICE-LOG.txt. This is reference-row modeling, not actual reference/compiled purchases.

| n | W | C | paid events |
|---:|---:|---:|---:|
| 1 | 970 | 84 | 262 |
| 2 | 3,196 | 280 | 863 |
| 3 | 10,750 | 939 | 2,847 |
| 4 | 41,862 | 3,687 | 10,759 |
| 5 | 192,563 | 16,972 | 47,098 |

**Day estimate (not a run).** One microsecond per paid event gives 86,400,000,000 events/day. At n1..5 observed paid events per n! are 262, 431.5, 474.5, 448.3, 392.5. An intentionally crude forward model of 400 paid events per raw permutation puts n11 at 15,966,720,000 events ≈4.44 hours and n12 at 191,600,640,000 events ≈53.2 hours. Therefore lean **n≈11** within a day under the stipulated rate; at n11 the cap is ≈2,164 events per permutation and at n12 ≈180.4. Varying 400 by a factor two (200–800) keeps the crossing at n11. But type-table lookup, repeated list walks, and pruning rates all change with n, so this is an estimate only, not a proven upper bound. It assumes a cost per *event*, not a cost per work unit or private record byte. No n>5 E3 price simulation or large test executed. The actual image can run out of storage/record bandwidth, counter range or grant long before these estimates; those are separate issues.

## 5. Pattern and attempt to break it

PROPOSED conjecture: for every n≥1 and integer partition λ of n, there exists at least one permutation of type λ with inv=maj. All cycle partitions are present at n=1..8. The extra independent n9 panel, predicted before the runs, was a deliberate falsification attempt: check every one of the 30 integer partitions against three exact counts, not merely against the total. No counterexample there. The first untested n=10. No universal theorem claimed.

There are easy infinite subfamilies. An m-cycle followed by fixed points is represented by word (1,2,...,m−1,0,m,...,n−1), with inv=maj=m−1 (m=1 identity). For λ=(2^k,1^{n−2k}), reverse the first 2k labels and fix the rest: exactly k transpositions, all descents in positions 1..2k−1, total inv=maj=binom(2k,2). For several arbitrary larger cycles, putting simple cycles in consecutive blocks shifts later descent positions without shifting their internal inversion counts; no simple direct-sum argument extends those subfamilies. An honest next test would target partitions with many nontrivial cycles and no fixed points rather than only n-cycles. The stronger inverse stability and type-plus-descent determination are already refuted by the explicit examples above.

## 6. Reproduction

The files and logs in this delivery are independent of any installed native image. From this delivery directory, run successively, never in parallel, with a shared queue-check lock and 1 GiB virtual-memory limit:
```sh
flock "$CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B count.py' > COUNT-LOG.txt 2>&1
flock "$CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B e3_model.py' > PRICE-LOG.txt 2>&1
flock "$CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B audit.py' > AUDIT-LOG.txt 2>&1
```
CHECK_LOCK is a caller-selected common serialization lock, not a repository path. A reached 2,000,000-visit cap, 10,000,000-paid-event cap, 10,000-word separator cap or 2,000,000 recurrence-update cap raises an error and is not recorded as pass. Execution finished each with exit 0 (logs included). The freeze precedes the counting run; model source was hashed before the price run; supplementary controls were frozen before their own execution. The data, scripts and proof are author evidence. An outside reader should independently check literature, generate by canonical cycle decompositions and compare table rows, and run a suitably bound E3 reference purchase against the model. Only that last run can change NOT RUN to run evidence.

**Bottom line:** the unrefined product and exact class/descents results are real literature, but neither fixes the joint statistic on classes. The residual-difference test is a useful checkable compression of the *statistical* suffix; it is not yet compression of the *cycle* suffix. The candidate E3 fallback provides a small exact exercise demonstrating the distinction.
