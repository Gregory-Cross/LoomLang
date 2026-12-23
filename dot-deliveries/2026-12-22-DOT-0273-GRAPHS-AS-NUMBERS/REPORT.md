# PARTIAL — Graphs as numbers: ordinary E3 plus proposed operations, author evidence only
**Edition 3 does not have bitwise or shift operations.** INFERENCE: all four programs agree at maximum clique size and reached clique count on 1,303 small fixtures, with direct independent finite subset controls. None of the three naive numeric-row extraction forms reduces logical W against the 0264 list/matrix program in this panel. The shifted-cursor form has the lowest W of the three (ties allowed) on every fixture. The 1,103 unambiguously recoverable old fixtures were reconstructed; the 200 random ones are a declared comparable reconstruction, not a verified historical match. The three published Paley raw W,C,paid,Q,L values agree exactly. The 134/344 arithmetic is conditional on stipulated counts, not real graphs, actual execution, feasibility or physical performance. Even the hypothetical low-index primitive substitution below does not beat raw across this panel. **PARTIAL**: no installed extended descriptor or syntax, actual Loom run, native execution, or exact original random generator/records in the available inputs. No general solver research.

## 1. Sources, domain and program
SOURCE: the 21 hashes in INPUT_BINDINGS.json match the bytes obtained as individual public repository blobs at the stated full commits; the base and prior two reports are distinct pinned public inputs. No referenced-but-unlisted source is opened. E3-a names its current closed forms, E3-b defines pairs for natural Add/Sub/Compare and structural forms, E3-c specifies paid ordinary calls and selected whole-result self-calls. PROGRAM-INPUT.md describes input catalogues, site trees, phases and admission; supplied pages are not the exact digest-bound installed descriptor. BITWISE.md “Meaning and construction” and “Work invoice” are PROPOSED B-1 rows for naturals, not E3 descriptor rows. SHIFT.md's “Work invoice” and “Meaning and construction” are proposed SHL/SHR rows. 0263 HANDOFF.md separates digit correctness, finite-set extensionality and actual address/record evidence; its Lean file and individual proofs are not inputs here. 0264 REPORT.md §§3–7 supplies raw traversal, exact event-count formulas and described panel; previous model source, starts and detailed records are not inputs.

PROPOSED: finite simple loop-free undirected labelled graph, labels 0,...,n−1, n≤17 for executable models. Every row is the natural r_i = Σ 2^j for its neighbours j. The ordered outer tuple still has n rows. Require the graph-domain premise as a mathematical precondition, not a new installed admission rule; malformed values, wrong kinds, unknown declarations, actual capacity, scarcity and interruptions are NOT RUN. Ordinary successful return is fully funded in the paper model. Zero is a width-one natural, including empty rows. Incoming rows are supplied, not constructed for free by a priced Loom program; the root candidate mask construction is paid. All models use the same clique visitation order and search tree; no pruning, alternative selection, solver, large instance or optimization of actual search. Differences measured are logical invoices, not CPU instructions, memory, host timings or byte rates.

### Written notation, all definitions
PROPOSED: E3-a3b-like plain definitions and the proposed natural binary primitives `and, xor, shl, shr`. A variable occurrence is a paid local read, a numeral a paid literal read. Calls are paid after left-to-right argument acquisition; each written call position has its own producer. A let is structural. Functions below are definitions, not inline macros. `if cmp(x,y) == less/equal/greater` means analysis of the existing `order` case, with zero/one/two alternatives as in E3. `<=` means two written bodies returning the same expression, not a new primitive. Reach exactly one body; compare still pays. Else none outside appropriate kind is excluded by the domain. Repeat expressions in two written positions only by two fresh site occurrences. `maxf` is a separate ordinary call.

```text
maxf(k,b): if cmp(k,b) == greater then k else b
main(g): let n = length(g) in
           if cmp(n,17) == greater then 0
           else expand(g,sub(shl(1,n),1),0,0)
expand(g,p,k,b): siblings(g,p,k,maxf(k,b))
siblings(g,p,k,b):
    if cmp(p,0) == equal then b
    else let u = lowest(p,0) in
         let t = xor(p,shl(1,u)) in
         let improved = expand(g,and(t,get(g,u)),add(k,1),b) in
         siblings(g,t,k,improved)

# A (original mask & singleton):
lowest(p,i): if cmp(and(p,shl(1,i)),0) == equal
             then lowest(p,add(i,1)) else i

# B (shifted cursor, independent substitute definition):
lowest(p,i): if cmp(and(p,1),0) == equal
             then lowest(shr(p,1),add(i,1)) else i

# C (test by indexed shift, independent substitute definition):
lowest(p,i): if cmp(and(shr(p,i),1),0) == equal
             then lowest(p,add(i,1)) else i
```

The primitive spellings are proposed extension notation; no E3 JSON descriptor or canonical bytes are invented for them. Standard E3 accepts only listed forms and operations and the new imports are therefore NOT RUN on it. This is a complete definition-level program for the proposed natural, funded domain, with no open operational subroutine beyond the named priced imports. E3's actual document grammar and call proof remain a separate responsibility. The zero returned for n>17 is an out-of-domain control, not a clique answer.

For the baseline the source's 0264 raw algorithm is reconstructed as:
```text
main(g): let n=length(g) in if cmp(n,17)==greater then 0
         else expand(g,range(n,nil),0,0)
range(n,p): if cmp(n,0)==equal then p
            else let q=sub(n,1) in range(q,cons(q,p))
edge(g,u,v): get(get(g,u),v)
filter(g,u,p): analyze p as list.0 -> nil, list.1 payload ->
   if cmp(edge(g,u,get(payload,0)),0)==equal
   then filter(g,u,get(payload,1))
   else cons(get(payload,0),filter(g,u,get(payload,1)))
expand(g,p,k,b): siblings(g,p,k,maxf(k,b))
siblings(g,p,k,b): analyze p as list.0 -> b, list.1 payload ->
  let improved=expand(g,filter(g,get(payload,0),get(payload,1)),add(k,1),b)
  in siblings(g,get(payload,1),k,improved)
```
Here list.0(empty) is a pooled literal nil; cons(x,t) is list.1(tuple(x,t)), not a call. Payload positions bind through analysis. Matrix entries 0/1 are pooled inputs, no separate charge for their formation. This reconstruction agrees with the source's exact nine priced-row identities (split into 12 names here, including two Get classes and top/local/call/literal separately) on every new model input. Historical AST identity is not claimed.

## 2. Mathematical proof
INFERENCE. On the finite universe U={0,...,n−1}, define S(x)={j∈U : the j-th binary digit of x is 1}. The finite digit expansion is injective on 0≤x<2^n by uniqueness of canonical radix representation. The proposed BITWISE column equations give S(and(x,y))=S(x)∩S(y) and S(xor(x,y))=symmetric difference. A singleton depends on SHL(1,i)=2^i; if i belongs to S(x), XOR removes precisely i without changing any other digit. SHIFT gives SHR(x,i) with low bit exactly the i-th original bit. The root mask 2^n−1 has all n low digits 1; for n=0 it is zero. These are value equalities, not paid-access trace equalities. They do not require fixed-width complements. No use of a signed low-bit trick.

For nonzero p, let u=min S(p). In A, scan i from 0: AND with the singleton is nonzero iff i∈S(p). In B the invariant is cursor=original p shifted right by i; its low bit is the original digit at i. In C the indexed shift tests exactly that digit without cursor replacement. All three reject i<u and return i=u; all recursive calls increment i and must stop by i=n−1. They are only called with nonzero p. The actual prices differ although the results and number of tests agree.

For expand, fix the implicit increasing clique K of cardinality k along the path; invariant S(p) consists of labels larger than the last label of K (all labels if K empty) adjacent to every K vertex. At sibling continuation S(p) is the remaining suffix in increasing label order. In the nonempty branch let u be its lowest label. S(t)=S(p)−{u} is precisely the subsequent suffix, and AND(t,row_u) intersects this suffix with all neighbours of u. Therefore its labels are exactly those that can extend K∪{u}. Induction on |S(p)| proves that the child's candidates are correct. Every clique written in increasing label order selects an available vertex at each prefix and has exactly one such path. Conversely each reached path forms a clique. Empty clique is included. The children use proper subsets and the suffix strictly shrinks at every nonempty sibling; both the finite traversal and lowest scans terminate. By induction, maxf includes witnessed k and siblings folds the best across every complete child before continuing, so maximum k in the finite union is returned. Equality of cardinality and visits is an exact consequence for these plain mathematical programs. The independent subset oracle uses the graph relation directly, not the mask traversal.

SOURCE/INFERENCE E3-c: self-call at the whole-result position may jump; lowest's failed test and sibling continuation meet this shape. Child expand still has a pending let continuation. The model counts logical calls, not native stack or activation identity. No completion claim about actual evaluator admission or records.

## 3. Exact price equations
SOURCE E3-b and proposed imported rows. Let B(x)=max(1,bit_length(x)), a=B(x), d=B(y), m=max(a,d), p=B(2(a+d+2)), with width of tuples and cases one as contribution h in formations. Every reached event pays exactly once, including interning hits. Construction of zero is one. The natural result cost is B(z), including zero; Compare forms an order case C=2. Structural let/analysis cost zero but can have records. These are logical paired costs only.

| Row | W | C |
|---|---:|---:|
| entry, literal, local, ordinary call | 1 | 0 |
| Add | a+d+3(m+1)+4p | B(x+y) |
| Sub | a+d+a+2(m+1)+4p | B(max(0,x−y)) |
| Compare | a+d+4+4p+2m[a=d] | 2 |
| Get inside, index i | 2+B(i) | 0 |
| Length, tuple j | 1+B(j) | B(j) |
| Tuple, j slots sum h=s | s+j+1 | j+1 |
| Case with payload v | h(v)+2 | 2 |
| AND (proposed) | a+d+min(a,d)+4p+2(m+1) | B(x AND y) |
| XOR or OR (proposed) | a+d+m+4p+2(m+1) | result width |
| SHL (proposed) | a+d+2R+4B(2(R+2))+d+1, R=a+2^d−1 | 1 if x=0 else a+y |
| SHR (proposed) | a+d+2R+4B(2(a+2))+d[d≤B(a)], R=max(1,a−L_d) | max(1,a−y) |
| | L_1=0; L_d=2^(d−1) for d≥2 | |

For either program, let H(r,w,c) be count of reached paid row r of pair (w,c) on the input. Exact W=ΣH w, C=ΣH c, paid=ΣH. These are exact width/contribution histograms for fully funded logical programs, not a claim that Q determines those histograms.

INFERENCE raw 0264 formula (source §5): Q visits including empty; X=Q−1 nonroot visits; L matrix edge looks; S=X−n successful filter looks. Each nonempty sibling produces one child; each successful filter look corresponds uniquely to a nonsingleton clique given its increasing prefix and last two vertices. For each prefix clique with candidate list of size j the look count is binom(j,2), irrespective of which tested edge exists. Thus L=Σ_prefix binom(j,2) and S as stated. Price row count:
| r | Raw |
|---|---:|
| entry, Length | 1 each |
| Compare | n+Q+L+2 |
| Sub, Add | n, X |
| Tuple, Case | X each |
| list Get | 2L+3X+S |
| graph Get | 2L |
| call | n+1+3Q+2X+2L |
| literal | 5+2n+5X+3L+S |
| local | 6+5n+10Q+12X+10L+S |
| analysis, let | n+2Q+2X+2L+2; 1+n+X |

Mask program: X nonempty siblings and Q terminating sibling tests. Let T be all lowest tests: T=Σ_nonempty-clique (1+last label), F=T−X unsuccessful lowest tests. This is exact because lowest always starts at index zero (no order change). Then:
| r | A | B | C |
|---|---:|---:|---:|
| entry, Length, Sub | 1 each | same | same |
| Compare | 1+2Q+X+T | same | same |
| Add | X+F | same | same |
| XOR | X | same | same |
| AND | X+T | same | same |
| graph Get | X | same | same |
| SHL | 1+X+T | 1+X | 1+X |
| SHR | 0 | F | T |
| call | 3Q+2X+F | same | same |
| literal | 5+Q+4X+2T+F | previous+F | same as A |
| local | 4+10Q+15X+2F+2T | A−T | same as A |
| analysis, let | 1+2Q+X+T; 1+3X | same | same |

Derivation: main pays one length, cap comparison, root SHL/Sub and first expand; each visit pays expand and maxf (two reads and comparison plus selected read), initial siblings and eventually a nil return, with one additional sibling step per nonroot child. Each child buys one lowest with (p,0), one XOR and singleton, one intersect and row lookup, one Add and four argument positions for continuation. Each lowest test buys an AND and Compare; A also SHL, C also SHR; B buys SHR on failure only. Failed test buys index Add and call. Return reads i once. Count one charge for each of the operand positions in the displayed definitions. The code asserts all these counts separately on all small cases. Model histogram sums are in TARIFF-HISTOGRAM.json, per-case count/price data in PANEL.csv. A compact histogram is not the absent private observation stream.

## 4. Reconstructed panel and comparison
INFERENCE (executed finite model). Frozen selection in FREEZE.md; Python 3.12.16. 1,100 exhaustive labelled graphs n=0..5, the three modular-residue Paley graphs 5,13,17 (Paley5 deliberately repeats a graph already represented), plus 200 reconstructed labelled random graphs n≤10. The prior report gives seed 264 and uniform n but not exact random calls/order or a complete generator. We use random()<0.5 per increasing pair and do not tune to the old totals. Hence only 1,103 identities are established relative to the report; the 200 new ones are useful comparison controls, not a historical replay. Raw across all 1,303 reconstructed inputs has Q=17,423; prior REPORT.md §6 Q=17,113; disagreement is preserved, not a fault attributed to earlier program. See aggregate counts for exact reconstructable subset and random subset separately. No actual historical stream/control is claimed.

| Paley p | max | Q | L raw | raw W,C,paid | A W,C,paid | B W,C,paid | C W,C,paid |
|---|---:|---:|---:|---|---|---|---|
| 5 | 2 | 11 | 11 | 2,002;135;705 | 6,773;434;818 | 6,148;389;798 | 6,521;436;818 |
| 13 | 3 | 79 | 140 | 17,101;1,043;6,197 | 150,750;10,726;11,418 | 129,237;10,413;11,262 | 139,496;11,341;11,418 |
| 17 | 3 |154 |292 |34,331;2,044;12,415 |418,078;30,555;27,468 |354,218;30,663;27,162 |389,553;33,038;27,468 |

The old Paley raw row counts and paired totals match exactly, independent maximum 2,3,3 respectively; T=34,702,1802 for all mask methods. 255 nonzero masks of width≤8 tested each helper, three arms; all agree with explicit bit-position check. Four traversal arms checked against direct all-subset oracle on all 1,303. Standalone audit recalculates per-fixture Q, L=Σbinom(candidate count,2), T=Σ(last label+1), result and all aggregate paid totals without importing model or symbolic code. Results are ordinary paper values and calculated charges.

| Arm | W exact 1,103 old fixtures | C same | W all 1,303 | C all | paid all | lowest helper W incl initial call and reads |
|---|---:|---:|---:|---:|---:|---:|
| raw | 2,447,731 |164,237 |3,221,400 |214,151 |1,147,349 |0 |
| A |9,089,023 |591,479 |13,368,879 |885,018 |1,462,610 |8,823,744 |
| B |8,198,946 |533,420 |11,996,811 |805,986 |1,430,370 |7,451,676 |
| C |8,704,987 |594,303 |12,785,036 |894,852 |1,462,610 |8,239,901 |

Mask W wins versus raw: 0/1,303 each (the empty graph is not a hidden positive win). B is best or tied among masks in 1,303; A and C best/tied only once (empty graph). This is specific to the 3 helper definitions and quoted width fees, not a general lower bound for numeric rows. A spends ~66% of W in the lowest helper; B ~62%. Even the fewer paid operations do not automatically give a saving (B paid 1,430,370 vs raw 1,147,349 in this panel). Width pricing matters; B is not construction-cheapest for every case (Paley17 A C=30,555, B C=30,663). Largest row categories by W: raw Compare 1,130,463; A AND 3,865,598, Compare 3,052,314, SHL 2,701,530; B Compare 3,003,554, AND 2,950,631, Add 1,757,892. These are logical counts, not actual machine performance.

## 5. Conditional n=134 and 344 arithmetic (NOT RUN)
PROPOSED: supplied counts Q=2,700,000 and Q=890,000,000 interpreted as including the empty clique. If they exclude it, add 1. Q alone does not fix L, T, widths or cost. In particular S=X−n≤L≤(n−1)X, X≤T≤nX. For a transparent scenario, fix L=2S and T=floor((n+1)X/2), i.e. two filter looks per success and mean test index about halfway through the label interval; these are **assumptions**, not estimates of the specified graphs. The latter only gives a count scenario, not an assertion it is realizable by any graph. Change only the cap literal to n in the mathematical program; actual model remains capped at 17. Do not generate, solve or run a large graph. 
For each row bound the possible fee by ranging over widths only: labels, k, best and scan index fit B(n), each row/candidate mask fits n digits, zero width one, except root SHL result n+1. SHL work reserves a+U_d even when the actual amount is small. Get index width 1..B(n). With independent min/max per row, multiply by row count and sum. This gives conservative intervals, not jointly attained extrema. Root SHL and Sub priced by known widths; exact c range for all others bounded by the relevant max width and 1. The raw Compare uses 1..B(n) and all graph Gets use 3..2+B(n). Cases and list tuple contributions have their proper fixed parts. No assignment of empirical large-instance width distributions is made.
The symbolic script takes integers n,Q,L,T only and enumerates width pairs at most 344×344, with no graph data or traversal. SYMBOLIC.log and SYMBOLIC.json include per-row sub-totals and the broader outer interval when L and T vary across their full safe ranges. Exact arithmetic under the specified count scenario:

| n | Arm | W lower–upper | C lower–upper |
|---:|---|---:|---:|
|134|raw|542,693,069–1,023,288,580|32,399,868–51,300,799|
|134|A|19,056,594,179–283,803,645,604|935,549,934–51,767,080,971|
|134|B|17,914,494,605–182,193,233,513|932,849,935–27,166,040,149|
|134|C|17,963,094,587–183,383,933,072|935,549,934–27,527,840,015|
|344|raw|178,889,982,360–355,999,969,556|10,679,999,659–17,800,002,403|
|344|A|15,813,519,984,836–513,219,834,424,755|775,634,999,830–108,237,794,878,739|
|344|B|14,876,349,985,892–348,144,859,610,767|774,744,999,831–55,272,559,938,422|
|344|C|14,892,369,985,874–349,101,609,609,692|775,634,999,830–55,578,719,938,078|

The scenario's upper budget contributions have largest components A's test AND and SHL or B/C's test AND and SHR (all T-related), versus raw Compare. Those are upper interval contributors, not measured actual cost shares. Even raw without L fixed spans very wide outer W intervals; the interval arithmetic and different unknown T show why exact quoted large costs cannot follow from Q alone. No runtime, capacity, practical speedup, feasibility or optimized search recommendation follows. The symbolic arithmetic is a diagnostic for language tariff decision, not a workload to execute.

## 6. Further operation proposals, with paired pricing
All PROPOSED, not rows of BITWISE/SHIFT or E3, no implementation or approval. Natural semantics: let a=B(x), d=B(i), h=B(a); one canonical natural output, no returned integer/negative representation. Define index-low(x) as the least set position, or a sentinel a if x=0 (always distinguishable, nonzero answer <a). popcount(x)=Σ binary digits. bit(x,i)=the i-th bit, 0 if i≥a. None is introduced for malformed values; full wrong-kind rules and installed invariants remain open. New rows must have their own metering/observation authority.
For first two, quote W=a+h+4B(2(a+2))+2(a+1), C=B(result). Safe R=h as both results ≤a; four fields of width B(2(a+2)) for digit index, counter or first set position, size and stage state; all at most a. Charge read-only funded scan of ≤a columns plus bounded output emission ≤h and initialization/stop overhead; never infer result width from headers alone. For bit quote W=a+d+1+4B(2(a+d+2))+d+(d+2), C=1. R=1, reserve four common fields and a d-digit amount field. A header showing the amount necessarily out of range can return zero without reading x under a separately documented rule, but the quote stays full. Otherwise collect i's amount digits under work hold, read its bounded indexed bit if in range, emit one digit. At most d+2 scheduled operations beyond per-argument/reservation charges, quote uses width-only quantities. Both new rows need full specification of grant cuts, safe quote metadata and output witness before integration. No source changes or implicit refund to E3.

INFERENCE: calculate substitutions on arm A's reached logical values. Replace lowest(p,0) in each nonzero branch by index-low(p), preserving the already-obtained local read fee. Alternatively replace A's SHL+AND test with bit(p,i), preserve two local reads, charge new event and Compare(0/1,0) (price changes because old result could have multiple digits). This is one paid event in place of several and thus a *new proposed tariff*, not a transparent compilation optimization. For popcount there is no call in the same program; gain is zero; using it for some new computation would change the traversal and is outside this study. No counterfactual large runs or optimization.

| Decision on measured finite panel | W all 1,303 | C all 1,303 | Difference vs corresponding unmodified A W,C | Status |
|---|---:|---:|---|---|
| Keep E3 matrix/list |3,221,400|214,151|baseline alternative|Model arithmetic, 0 installed runs|
| Import A with current proposed tariffs |13,368,879|885,018|0,0|Model arithmetic|
| Import B with current proposed tariffs |11,996,811|805,986|not a single substitution|Model arithmetic|
| Import C with current proposed tariffs |12,785,036|894,852|not a single substitution|Model arithmetic|
| New index-low instead of A helper |5,181,501|352,538|−8,187,378 W; −532,480 C|counterfactual only|
| New bit instead of A's test |10,317,862|622,119|−3,051,017 W; −262,899 C|counterfactual only|
| New popcount, untouched A traversal |13,368,879|885,018|0,0|not called|

The choice by this specific small tariff study is keep raw E3 baseline and, if choosing a new natural operation, examine index-low first for the missing semantics and metered proof obligations. It reduces the awkward extraction cost more than the single-bit row in this fixed comparison; neither by itself gives a win against raw. There is no conclusion about physical execution or other algorithms.

## 7. Reproduction, corrections and trust boundary
- FREEZE.md before numerical runs; FIRST.log retained initial full panel values. Exact masks literal/local count derivation completed afterward and checked in FINAL.log; all numerical model outputs unchanged. AUDIT-FIRST.md records first audit path error; AUDIT.log is successful retry only. SYM arithmetic in SYMBOLIC.log. Both assumptions for the scenario are in symbolic.py before execution, with no fitted/tuned values.
- Commands from delivery folder: `python -B model.py`, `python -B symbolic.py`, `python -B audit.py`. Each actual run was serialized via flock on the shared scratch lock and Bash `ulimit -v 1048576` (1 GiB). Python 3.12.16; no run hit cap. Exact finite bound n≤17 and 1303 cases, 255 low-index cases per helper, fixed width arrays only on symbolic rows. No source imports or network in scripts. Source hashes are independently checked by audit before reading numerical results.
- PANEL.csv is not a real stream; it is the exact data file with arms and scalar counts, COUNTS.json is totals and scope breakdown. TARIFF-HISTOGRAM.json exact paid histogram, SYMBOLIC.json assumption/interval rows. Timing is release information only, no wall-time benchmarking.
- Trust public input manifests, mathematical width/finite-set arguments, model's explicitly written paid events and independent arithmetic checks. Not a proof that E3 actually admits the extension, that the C compiler preserves records, that actual access traces satisfy imported rows, or that real capacities or large instances are acceptable. NOT RUN: installed reference/compiled program, Lean, native, private exact records, interruption/refusal paths, large graph and solver work. Independent review and installation remain separate.
