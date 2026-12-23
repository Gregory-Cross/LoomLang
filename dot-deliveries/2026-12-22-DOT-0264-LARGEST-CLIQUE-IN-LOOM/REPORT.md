# Dot 0264 — PARTIAL: exact small-graph educational model; installed E3 execution not established

**Verdict (INFERENCE from executed model and separate desk audit).** Both candidate programs return the maximum clique cardinality on every one of 1,303 small graph instances (2,606 runs); the unpruned one also visits exactly the independent number of cliques, including the empty clique. The simple greedy-colour bound visits fewer nodes on the three Paley examples but costs more logical work on **all 1,303** instances in this particular panel. This is a measured bounded result, not an algorithmic performance theorem. The requested Paley-13 start documents and exact trial-tariff calculations are present. They are **candidate documents**, not installed reference captures. The exact E3 descriptor, referenced rule tables and installed admission/receipt/byte oracle are not among the 17 inputs. No native build, installation, reference replay, full private record or compiled agreement is claimed. The n=134 discussion is a symbolic expectation only, not a run or a real graph search.

## 1. Authority and assumptions

- SOURCE: `compiler/m2/editions/E3/EDITION.md` E3-a–c specifies the a3b-pair syntax, scope and trial charges. E3-a names the exact descriptor digest but K0/H0 are labels and receipt binding is separate; E3-g requires additional reviewed support and frozen evidence. E3-e describes the ordinary projection and private evidence, not a licence to invent an installed stream.
- SOURCE: `reference/ocaml/PROGRAM-INPUT.md` “The document” specifies natural/tuple/case pool entries, one unary entry, member names and reader restrictions; §53 and E3-a constrain the written site tree. PI's record statement specifies an event record per reached event, structural records where applicable and one terminal projection.
- SOURCE: `docs/spec/evaluator/ADD.md`, `SUB.md`, `COMPARE.md`, `TUPLE.md`, `GET.md`, `LENGTH.md`, `CASE.md` give width, contribution and field selection distinctions. Use E3-b's newer tariff and case contribution of one where earlier trials have narrower rows. GET on a funded in-range tuple index returns the existing slot and costs zero construction; it is not an option wrapper. `ANALYSIS.md` specifies branch selection and payload binding, structural reading A, and how outside-choice none skips else. `CALL.md` and `LET.md` explain evaluated arguments, paid call and free binding/forwarding. `MATCH.md`/`UNMATCHED.md` concern ordered rule-head selection and failure; the proposed tree uses no ruled definitions. `RESULT.md` concerns separately checked results; none are supplied here. `OUTCOME.md` and `OBSERVATION.md` distinguish producer, run outcome and observed evidence; model rows cannot stand in for an absent producer capture.
- PROPOSED: Domain: simple undirected loop-free graphs with labelled vertices 0 through n−1, n≤17, square rows with values 0 or 1 and symmetric zero diagonal; exact arithmetic, successful funded ordinary return. The entry is explicitly capped at 17 by Compare; out-of-domain inputs have no clique-answer interpretation. No claim about malformed graph admission, scarcity, interruptions, held identities or capture bytes. The witness sought is a maximum **size**, not all maximum edge sets. The proof counts cliques in the raw traversal.
- INFERENCE: All 17 pinned public files at commit `7bae139e15a710fc57c1136afbb8a795c8b267cc` rehash correctly (`audit.log`, `INPUT_BINDINGS.json`). This establishes those bytes, not the unprovided source tables referred to within them. The code is an isolated standard-library educational model only.

## 2. Graph representation decision

PROPOSED: use an outer tuple of n rows, each row a tuple of n canonical naturals 0/1. Membership `edge(g,u,v)=get(get(g,u),v)` is exact on the stated domain. Choose this because the current E3 Get tariff makes indexed selection cheap; do not infer physical constant-time cost from a logical price.

Two controls keep the outer tuple and replace each row by (i) a tuple of neighbours in increasing label order, scanning by index; (ii) a tagged list with list.0(empty), list.1(tuple(head,tail)), scanning sequentially. No additional membership primitive. All three row readers return 0 or 1. Their written forms and membership charges are generated and independently hand-accounted in `educational_model.py`. SOURCE `E3-b` gives Get (2+bits(index),0), Compare's natural tariffs, structural case selection, paid reads and call. Thus for the matrix, isolated three-local caller plus ordinary edge call and three reads in its body, the exact pair is (11+bits(u)+bits(v),0). The other readers require repeated Compare, and array scan requires Length, index increment and paid recursion.

INFERENCE: Actual desk comparisons below use every ordered (u,v), including diagonal. The byte counts are compact UTF-8 JSON plus final LF of a complete candidate raw start with the corresponding edge reader and otherwise the same search body, fixed `comparison` identity; inputs are interned uniquely by content. Input-field sizes and minima/maxima are in `representation.csv`. W and C are **sums** of isolated membership calls, not a complete search.

| Graph | Form | Complete-start bytes | W, every ordered look | C, every ordered look |
|---|---|---:|---:|---:|
| Paley 5 | matrix | 4,659 | 365 | 0 |
| | tuple neighbours | 5,764 | 4,495 | 310 |
| | tagged neighbours | 5,695 | 2,025 | 90 |
| Paley 13 | matrix | 5,427 | 2,847 | 0 |
| | tuple neighbours | 6,397 | 86,388 | 5,603 |
| | tagged neighbours | 9,343 | 38,132 | 1,638 |
| Paley 17 | matrix | 6,003 | 5,049 | 0 |
| | tuple neighbours | 6,861 | 199,362 | 13,022 |
| | tagged neighbours | 12,560 | 87,179 | 3,672 |

The neighbour tuple has a smaller input-only section for these inputs (e.g. 1,073 versus matrix 1,234 at n=13), but its written scanning program reverses this size advantage. The tagged list can have a larger pool despite fewer live neighbours, because each distinct tail, head+tail tuple and associated case requires a catalogue node. Shared equal contents are interned only once; repeated locations are not erased. These are particular encodings and cases; they do not force a general best representation.

**Correction from the first implementation check:** the first hand-accounting comparison predicted W=219 rather than the model's 218 for the absent Paley-5 neighbour (0,0). Inspection showed direct `length(ns)` is the third argument to array_scan, not a staged length followed by a fresh local read. Removed that spurious read from the formula, and likewise counted only two paid events (value read and call) after forming the direct list scan argument, not three. The source expressions already had the correct order. Retained `model-first-check.log`. Final pass checks **all 483 ordered vertex pairs per representation** (25+169+289), both membership and price. Final sizes above use the corrected replay, not the early estimate.

## 3. Programs

PROPOSED: candidate documents `paley13-raw.json` and `paley13-colour.json`; exact byte hashes in the output binding. Both use the declared choice list/2, ordinary roots, analysis of order/3 and list/2, and ordinary non-nullary calls. No source extensions, surface loop, division, bitwise primitive, external solver or implementation-specific shortcut. Each node in the tree is a distinct written site. The small model uses explicit branches and immutable values, and retains no completed clique collection. The raw traversal is given diagrammatically below; these names and operations correspond to the generated definitions, not an additional efficient algorithm.

    range(n, p): if n==0 then p else range(n-1, cons(n-1,p))
    edge(g,u,v): get(get(g,u),v)
    filter(g,u,p): if p empty then nil
                   else if edge(g,u,head(p))==0
                     then filter(g,u,tail(p))
                     else cons(head(p),filter(g,u,tail(p)))
    expand(g,p,k,best): siblings(g,p,k,max(k,best))
    siblings(g,p,k,best): if p empty then best
                     else let improved = expand(g,filter(g,head(p),tail(p)),k+1,best)
                          in siblings(g,tail(p),k,improved)
    main(g): length(g) <= 17 ? expand(g,range(length(g),nil),0,0) : 0

Here the actual main binds Length once and reuses the binding; schematic calls above omit repeated local reads and compare's exact written branches. The raw program counts visits in the desk model, not as part of the Loom answer. Both n=13 documents fund (10^12,10^12) in the candidate grant. INFERENCE: the predicted ordinary return is 3; this is not a runner projection. Source E3-b defines work/construct on reached operations only, and E3-e names the required separate receipt bindings. Both documents are framed as one JSON object + LF with all E3 top fields, selection [main,entry,1], one offered handle and uniquely interned inputs. Exact file lengths 5,429 (raw) and 8,242 (colour). Independent shape check confirms child references, complete coverage tags, scope, positive arity, no disconnected site, case ranges/content uniqueness, and no direct processor analysis operand after peeling let bodies in the B14 screen. Call arguments are paid local/literal, Get, arithmetic, Length or ordinary nested-call origins in these written forms, not a structural none; the full installed distinct-witness ledger and input walk limit check are not supplied.

PROPOSED: the second program replaces expand by the following and adds three functions. All candidate-set lists supplied to siblings remain in increasing order. The greedy colouring examines a separate view, not a new graph.

    nonadj(g,u,a): true iff each vertex in a is nonadjacent to u
    partition(g,p,a,r): scan p once, add u to a if nonadj(g,u,a);
                        otherwise cons u to r. Return r.
    colour(g,p,c): if p empty return c.
                   else colour(g,partition(g,p,nil,nil),c+1)
    expand(g,p,k,best):
       b = max(k,best)
       if k + colour(g,p,0) <= b then b
       else siblings(g,p,k,b)

`partition` collects independent class a and the remaining vertices r. Reversing r in this auxiliary routine is allowed; greedy order is not a claimed invariant of optimal clique traversal, and this list never becomes a siblings candidate list. The original costs, not a fit or learned predictor, are used. The program obtains only size; pruning equality is correct for size, not enumeration of every optimal clique.

## 4. Hand proof and termination

INFERENCE from the proposed code, independent of the compiler.

**Raw completeness and uniqueness.** At each expand, consider the implicit clique K of k distinct vertices selected along calls. Inductively, candidates p are exactly the available vertices larger than the last chosen vertex (all vertices if K empty) adjacent to every vertex in K; the p of a siblings call is the suffix not yet visited at that level. Initially `range(n,nil)` builds all vertices in increasing order by decrementing and prepending. A sibling vertex u is adjacent to every vertex already in K, and `filter(g,u,tail(p))` retains exactly the larger vertices which also have edge u-v. Thus the child K∪{u} is a clique, its candidate list satisfies the invariant, and each child chooses one distinct next vertex. Conversely, take any clique written in increasing order: every successive vertex is in the parent's candidate set, and the unique traversal's corresponding child always occurs. No other path spells that increasing vertex sequence. This includes the empty clique at root. There are no duplicates. `max` extends best to the actual current size; siblings passes the best from its entire child traversal into the remaining traversal. Thus the final size is exactly the maximum.

**Bound.** At the start of a partition pass a is empty. Induct on the pass: a has no edge between any two of its vertices. Appending u only after testing it against every member preserves independence. The vertices sent to r are the disjoint complement of a in the input. A nonempty pass picks its first vertex, because nonadj with empty a returns 1; so r strictly shrinks. Recursively colour r; the disjoint independent classes cover p. Any clique in p uses at most one vertex of each class. Therefore at most c additional vertices can occur in any extension of K where c=colour(g,p,0); every extension has size ≤k+c. We have already updated b using a witnessed clique size k, and b is a maximum witnessed size from the prior traversal. If k+c≤b all skipped extensions have size no better. Returning b therefore preserves the sought maximum size. In particular ties do not prove there is no other maximizing clique. Surviving visits are still unique by the raw invariant; excluded visits are not counted as reached.

**Termination.** `range` strictly decreases n; `filter`, `nonadj` and `partition` strictly shorten the input list each recursion; `colour` strictly decreases its residual list. No re-insertion into the searched candidates occurs. Between successive nested expand calls the size of the candidate set strictly decreases, and within each siblings traversal the residual suffix strictly decreases. Hence the recursion tree is finite even without pruning. The proof uses valid inputs and mathematical natural arithmetic, not physical capacity. E3-c specifies jump only for self-call in whole-result position through root, let body and selected branch. The generated range, sibling continuation, nonadj, partition and colour self loops are all in that position. A filter rejection can tail-jump; a filter acceptance has a cons pending and cannot. `expand`→`siblings` is a cross-definition call, not a self jump. The sibling's child-result let also needs a pending continuation. Each descendant clique needs at most two such open activations, plus at most n+1 pending filter activations and a fixed helper margin; a conservative ordinary-activation bound on this domain is 3n+12. Actual logical maxima (not physical memory): across the panel 13 in either arm; for Paley 5/13/17 raw 7/10/12, colour 8/10/12. The model explicitly counts self-tail replacement without claiming native stack layout or limits. Python's internal recursion is not this logical depth.

## 5. Tariff formula and exact measured prices

SOURCE `EDITION.md` E3-b: let b(z)=max(1, bit length(z)), h(z)=b(z) for a natural, one for tuple/case; a,b operand widths, m=max(a,b), p=b(2(a+b+2)). Prices are paired W,C. INFERENCE: summing exact row histograms gives both raw and greedy answers. This is exact for the specified fully funded desk run, not elapsed time, memory usage or a stream byte count.

| Reached row | W | C |
|---|---:|---:|
| top entry, call, literal or local read | 1 | 0 |
| Add | a+b+3(m+1)+4p | b(x+y) |
| Sub | a+b+a+4p+2(m+1) | b(max(0,x−y)) |
| Compare | a+b+4+4p+2m·[a=b] | 2 |
| Inside Get | 2+b(i) | 0 |
| Length | 1+b(j) | b(j) |
| Tuple j fields with sum contribution s | s+j+1 | j+1 |
| Form case with payload v | h(v)+2 | 2 |

For each row r and exact width/contribution class z count n(r,z), then W=Σ n(r,z)W(r,z), C=Σ n(r,z)C(r,z) and paid steps=Σ n(r,z). Unpaid structural lets and branch selection price zero but need records. The model explicitly accounts interning hits as charged formations, repeated reads as separate paid events, no allocation charge on Get. The greedy program additionally counts every call/scan and compare in its independent-class construction. Its cost cannot be inferred from just clique visits and edge looks; the histogram supplies the missing counts. The six `*-tariffs.json` files are the actual integer classes for each Paley arm and are re-summed by the separate audit.

For the raw arm there is also a closed **event-count** formula entirely in measured quantities. Let Q count visits including the empty clique, X=Q−1, L=edge looks, S=X−n (successful filter looks). Each non-singleton clique uniquely corresponds to a successful look on its last two vertices given the preceding clique. Every filter call checks one pair per reached nonempty cell, with one terminal nil per sibling child. Each nonempty sibling branch reads its head once and tail twice from the pair (one read to filter, one for continuation); a successful filter reads its head again to form the result.

| Row | Number |
|---|---:|
| Top, Length | 1 each |
| Compare | n+Q+L+2 |
| Sub, Add | n, X |
| Tuple, Case | X each (=n+S) |
| List slot Gets | 2L+3X+S |
| Graph row/entry Gets | 2L |
| Calls | n+1+3Q+2X+2L |
| Literal reads | 5+2n+5X+3L+S |
| Local reads | 6+5n+10Q+12X+10L+S |
| Case analyses | n+2Q+2X+2L+2 |
| Let extensions | 1+n+X |

All nine priced-row identities were asserted on all 1,303 raw executions against the corresponding AST meter row counts. Widths still matter: identical Q and L do not imply exact work without operand widths and contribution classes.

### Executed Paley panel

INFERENCE: the graphs use quadratic residues modulo prime p=5,13,17; independent oracle histograms (clique size→count) are 5: {0:1,1:5,2:5}; 13: {0:1,1:13,2:39,3:26}; 17: {0:1,1:17,2:68,3:68}. Root also derived these by stepping subsets over the modular residue definition independently. Total clique visits for raw match these counts; both returns match largest nonzero size.

| p | Arm | Visits | Edge looks | Bound prunes | Paid steps | W | C | Open depth | Core-line model |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | raw | 11 | 11 | 0 | 705 | 2,002 | 135 | 7 | 864 |
| 5 | colour | 8 | 19 | 6 | 1,191 | 3,641 | 277 | 8 | 1,487 |
| 13 | raw | 79 | 140 | 0 | 6,197 | 17,101 | 1,043 | 10 | 7,508 |
| 13 | colour | 22 | 174 | 19 | 7,067 | 20,901 | 1,566 | 10 | 8,677 |
| 17 | raw | 154 | 292 | 0 | 12,415 | 34,331 | 2,044 | 12 | 15,021 |
| 17 | colour | 68 | 440 | 58 | 18,245 | 54,291 | 3,918 | 12 | 22,421 |

A "prune" is an expand returning without entering its siblings body, including empty residual lists; it is **not** a count of skipped nonempty branches. Core-line model is paid records + two lines per analysis enter/select + one let-extension per reached let + one projection, using the indicated E3-c and PI convention. It excludes any unbound transfer, identity, cleanup, diagnostic or private probe lines; no claim of actual stdout line count. Both model runs omit resource refusal, interruptions and exact witness bytes, and all are fully funded by assumption.

## 6. Panel and independent controls

INFERENCE: 1+1+2+8+64+1,024=1,100 labelled graphs for n=0…5 (all edge masks, no quotient); 200 reproducible Bernoulli random graphs with n uniform from 1…10 using Python seed 264; Paley 5/13/17, for 1,303 tested instances (the p5 duplicate is explicit rather than silently removed). Primary comparator enumerates all vertex subsets directly and tests their edges, not traversal or colouring. Independent audit reconstructs every graph from the labelled generator or modular residues and uses a different bitmask recurrence with one vertex removed, checks 2,606 recorded outcomes and all raw counts. It does not import the primary interpreter. Source and logs are delivered. No actual graph above 17 is created; both scripts guard n≤17.

On this fixed panel, aggregate unpruned costs are 1,120,900 paid events, 3,149,087 W, 209,810 C, 17,113 visits and 18,618 edge looks. Greedy-colour costs 1,843,404 events, 5,606,336 W, 423,678 C, 12,164 visits, 30,421 edge looks and 8,482 bound-prune returns. Raw W lower on 1,303/1,303; no ties. This comparison answers exactly the specified educational program and small panel. It does not license a wider solver claim, nor a conclusion against colouring bounds in other representations/cost models.

## 7. n=134 close to half density (symbolic calculation, NOT RUN)

PROPOSED mathematical model only: independent edge inclusion probability 1/2 with n=134. Near-half density by itself does **not** specify an expected clique count. A balanced complete bipartite graph would have only empty, singleton and pair cliques (4,624); a concentrated clique of size 95 with the other vertices isolated has almost the same number of edges (4,465 versus 4,489) but 2^95 subsets of its core alone. These are symbolic contrasts, not generated graphs. This is why the assumed distribution, not density alone, must be stated.

INFERENCE: For G(n,1/2), a specified k-subset is a clique with probability 2^{−k(k−1)/2}. Hence E[Q] = Σ_{k=0}^n binom(n,k)·2^{−k(k−1)/2}. For a raw edge look consider the increasing vertices consisting of a prefix of length k−1 and the two next vertices u<v, each adjacent to every prefix vertex. All edges of their union except u-v must be present. This gives E[L] = Σ_{j=2}^n binom(n,j)·2^{1−j(j−1)/2} = 2(E[Q]−1−n), regardless of whether the last tested edge is present. This is a counting identity for the described traversal, not a sampled heuristic.

`symbolic-134.json` computes these finite **rational** sums and substitutes them into the row-count identities. For the hypothetical uncapped raw traversal's successful return (the delivered program is capped at 17), natural widths of these values are 1…8. Use the min and max possible row prices: Compare 23…60 W, Add 24…56 W with second operand one, Sub 23…55 W with second operand one, graph Get 3…10 W, list Get 3 W, cons tuple 5…12 W and case 3 W. Construction widths 1…8 for Add/Sub, length yields width 8, cons tuple/case 3+2, Compare 2. Without distribution of reached widths, this bounds the expectation rather than estimating falsely exact W. Results rounded to nearest integer for readability:

| Quantity | Symbolic mean / interval for mean |
|---|---:|
| Q (incl. empty) | 870,111 |
| Edge looks | 1,739,952 |
| Paid logical steps | 71,344,648 |
| Written site reaches (including structural) | 79,175,376 |
| Core record lines (normal-success counting convention above) | 86,135,862 |
| Logical W | 174,885,428–329,760,739 |
| Logical C | 10,441,203–16,532,913 |

These large numbers are arithmetic on the binomial expression only. No n=134 instance, generation, traversal, native execution, timing, threshold measurement or performance optimisation was attempted. The specified distribution is not the owner's particular nearly-half graph; no guarantee, runtime prediction or installed capacity follows. The greedy arm is not extrapolated: its visited set and colouring cost depend on encountered structure and evolving incumbent, so a clique count alone cannot supply it.

## 8. One language operation worth considering

INFERENCE: Compare is the largest work category in every Paley tariff histogram (raw Paley-13 5,872 of 17,101 W, raw Paley-17 11,721 of 34,331). The natural Compare on (0/1,0) costs (24,2), and its zero literal contributes another (1,0), despite the value already being a bit. A general fused graph-edge primitive would combine two Get and the call body, but the existing row reader is already cheap. Merely eliminating inner Gets' overhead is not the largest demonstrated cost.

PROPOSED: a general **priced two-branch test of an obtained bit against zero**, with explicit zero/nonzero branch, preserving evaluation order and refusing values outside the advertised bit domain rather than pretending an arbitrary natural is a bit. A hypothetical draft price (2,0) for that operation (one already-obtained natural, no emitted order case) leaves the cost of obtaining the operand unchanged, charges the conditional itself, and replaces exactly the above (25,2) term. E3 has no such row, and it would change the event/debit/receipt contract, not qualify as a silent compiler optimisation. Among the two narrow options this gives the larger **demonstrated conditional** saving: 23 W and 2 C for each existing edge look, all of which return a bit and take that comparison in both arms here. The proposal is at the level of a tariff experiment only; no new operation or implementation is delivered.

| Paley n | Raw saving W/C | Colour saving W/C |
|---:|---:|---:|
| 5 | 253 / 22 | 437 / 38 |
| 13 | 3,220 / 280 | 4,002 / 348 |
| 17 | 6,716 / 584 | 10,120 / 880 |

These are counterfactual arithmetic, neither measured speedups nor refunds to existing runs. For the n=13 raw case, 3,220 W is about 18.8% of its work, and 280 C about 26.8% of its logical construction; no further substitutions (range, helper booleans, broader compare) are counted. For comparison, replacing the matrix reader by a hypothetical primitive with price (2+bits(u)+bits(v),0) and unchanged three argument reads saves only 6 W per look. A whole set-filter construction primitive might save more but would require a larger value-formation, interruption and authority contract; that is untested and outside this card. The cheap bit branch is the narrow, best evidenced choice here, not a claim of global optimality over imaginable language designs.

## Deliverable boundary

INFERENCE: The arithmetic and model tests are reproducible by the two supplied scripts. Missing: exact installed descriptor bytes/contract, admission gate and full call witness records, actual ordinary/linked-exact/capture bytes and physical run resources. Any later integration must use a separately authorized and independently reviewed native lane before claiming reference or compiled agreement. All listed outputs are educational author evidence. No repo edits, build, install, external solver, held-out or large-graph computation was done.
