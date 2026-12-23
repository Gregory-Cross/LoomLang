# 0277 · Sorting a list, with proof that nothing is lost

**PARTIAL — four stable sorting libraries with conditional correctness and exact logical tariff recurrences; bounded author models pass.** All 51,688 runs (6,461 lists × four arms × natural and position-labelled pair representations) match stable Python ordering and full-item multiplicities. Eight complete candidate E3 start documents are produced, with exact model tariffs and static shape checks. No actual installed descriptor, E3 reader/admission, native compiler, physical resource qualification, or canonical wire record is available or executed. Thus not installed or machine-proved library; all the mathematical proofs and model prices are conditional on the specified E3 rules, not production evidence. Full pair-payload equality for arbitrary admitted values is not claimed by the key-multiset use; natural equality is exact.

## Recommendation

**PROPOSED: MT as first long-list library, with IR as an independent small-list baseline.** MT retains stable mergesort's O(n log n) number of comparisons and, under the E3 self-tail rule, keeps the binary recursion depth logarithmic. MR pays fewer logical cells and work for the same traversal, but retains a linear merge call chain when both halves interleave heavily. IR is simpler and costs much less on already increasing short lists; IT buys constant open invocation depth but retains quadratic comparisons and duplicates the temporary prefix's construction costs. In this mathematical domain the depth is pending invocations, not host bytes; the reason to select MT is a predictable logical structure for later qualification, not a demonstrated machine-performance result. One alternative if an actual runtime cheaply handles deep pending frames is MR. No choice adopted.

## What was bound and checked

SOURCE: the 18 public-input rows of INPUT_BINDINGS.json list exactly the files individually obtained as public Git blobs at the stated pinned base and earlier 0265 delivery commit. Each staged byte string's SHA-256 is independently rechecked by cost_model.py before use. No unlisted source opened; no descriptor.json, installed evaluator capture, actual native code, private review, or API outside the quoted pages. E3/EDITION.md E3-a–d and PROGRAM-INPUT.md "The document" govern shape; E3-b and the corresponding CASE/TUPLE/GET/COMPARE/LET/CALL/ANALYSIS pages govern relevant forms; RESULT/OUTCOME/OBSERVATION delimit conditional return versus incomplete evidence. ADD and SUB consulted for general paid-phase standing; neither used. MATCH and UNMATCHED are outside plain-definition use; LENGTH unused. Proof rules 0265 R0–R6,R9,R10,R13–R15 applied explicitly in PROOF.md, with A1–A6 as premises. The earlier proof report may not establish actual admission or record correspondence.

INFERENCE: natural-key list carrier is nil=L.0(empty), cons=L.1(tuple(item,tail)); pair item is a two-field tuple with natural key and arbitrary admitted payload. Compare keys, never discard or re-form payloads. Libraries IR/IT/MR/MT:
- IR: sort suffix, recursively insert earlier item before equals.
- IT: consume original prefix in order, insert next item after equal keys with reversed temporary prefix; all scan/restore loops self-tail.
- MR: split into contiguous halves using fast/slow traversal, recursively merge the earlier half first on ties.
- MT: same split/recursion, tail merge into reversed prefix then tail reverse.
Proofs establish sortedness, full multiset preservation, stability of individual input occurrences, and termination from decreasing measures. No new primitive. Both uses: nub keeps first original representative per key; same sorts and then checks equal key sequences (multisets, not sets). Natural use is value-multiset equality, pair use key-multiset equality. See PROOF.md for proofs and separators.

Definitions complete in LIBRARY-naturals.txt and LIBRARY-pairs.txt, generated from the exact expression grammar in starts.py. The chosen four main entry bodies respectively are sortR(s), sortT(s,nil), sortMR(s), sortMT(s) (the nil argument is supplied by sortMT to mergeT). This distinction is why the main wrapper costs (3,0,3) for MT. In every document the resolved main parameter is s, not a parser convention. E3 permits named catalogue nil, tuples, cases, Get and Compare; no nullary calls. All branches written; the slow=nil branch in split's continuing case is impossible on the proved invariant. All source shapes generated as distinct site trees.

## Runs

INFERENCE: panel frozen before runs (FREEZE.md). Record sums below are over all ordinary logical paid events in the named panel, not wall time or size. Both result and position payload order were checked against Python's stable sort and item multiplicity independently from either paper model. No per-step trace retained for the large panel; control interpreter runs actual abstract expression trees, without installed Loom, to compare local tariff and depth recurrences. Receiver wire is not generated.

| panel | item | arm | W | C | paid | key compares | max open calls |
|---|---|---|---:|---:|---:|---:|---:|
| exhaustive | natural | IR | 3008314 | 388938 | 1180535 | 48264 | 8 |
| exhaustive | natural | IT | 5037432 | 734136 | 2281440 | 60248 | 4 |
| exhaustive | natural | MR | 6382600 | 756142 | 3374615 | 47154 | 8 |
| exhaustive | natural | MT | 7655887 | 991912 | 4162211 | 47154 | 6 |
| exhaustive | pair | IR | 3374363 | 388938 | 1373591 | 48264 | 8 |
| exhaustive | pair | IT | 5476408 | 734136 | 2522432 | 60248 | 4 |
| exhaustive | pair | MR | 6710721 | 756142 | 3563231 | 47154 | 8 |
| exhaustive | pair | MT | 7969857 | 991912 | 4350827 | 47154 | 6 |
| random | natural | IR | 204770246 | 22855298 | 53222364 | 3262264 | 202 |
| random | natural | IT | 306389671 | 40858875 | 103666056 | 3440550 | 4 |
| random | natural | MR | 69748076 | 7520699 | 28380289 | 563274 | 201 |
| random | natural | MT | 85384680 | 10337069 | 36758110 | 563274 | 11 |
| random | pair | IR | 222870976 | 22855298 | 66271420 | 3262264 | 202 |
| random | pair | IT | 317050632 | 40858875 | 117428256 | 3440550 | 4 |
| random | pair | MR | 70618081 | 7520699 | 30633385 | 563274 | 201 |
| random | pair | MT | 84628642 | 10337069 | 39011206 | 563274 | 11 |

5,461 exhaustive n=0..6 over four values (sum 4^j), 1,000 pseudo-random n=0..200 from fixed seed 277, crossed with both representations, all four arms, unique position payload for pairs. Exactly 51,688 comparisons to Python; no run timed out or capped. Natural random panel: MR used 69,748,076 W vs MT 85,384,680 (+22.4%); C 7,520,699 vs 10,337,069 (+37.5%). MT's depth 11 vs MR 201. Both use same key comparisons 563,274. IR's 204,770,246 W and IT's 306,389,671 show insertion's long-list cost. IT reaches at most four open calls. The small exhaustive panel has different mix: IR cheapest, MT costlier, as expected for short lists.

Independent expression-tree interpreter, distinct from specialized branch recurrence in cost_model.py, agrees in exact W,C,E, comparison counts, depth and values on 968 small cases (all lengths 0..4 over three values × both representations × four arms) and 8 sample starts. Twenty-four extra controls for nub/same agree with independent stable filtering and Counter of keys. Static check on all 8 resolved JSON documents: unique catalogue content, acyclicity, correct offered content, site tree reach, lexical scope, positive matching arity, full branch coverage, B14 Get/Compare operand restriction; actual names bound by installed descriptor not established. The JSON framing is one compact UTF-8 document plus LF; no field invented outside supplied E3 form. Bound grants are successful model W,C exactly; all eight predicted leftover pairs (0,0), selected main.entry debit (1,0). Context K0/H0 labels and stated digest are placeholders requiring independent real binding, not verified descriptor bytes.

| candidate start | W | C | paid | compares | depth |
|---|---:|---:|---:|---:|---:|
| numbers-IR | 2540 | 316 | 834 | 43 | 14 |
| numbers-IT | 3350 | 464 | 1344 | 42 | 4 |
| numbers-MR | 4014 | 464 | 1910 | 33 | 14 |
| numbers-MT | 4897 | 629 | 2427 | 33 | 7 |
| pairs-IR | 1280 | 150 | 499 | 20 | 10 |
| pairs-IT | 1637 | 218 | 739 | 19 | 4 |
| pairs-MR | 2233 | 260 | 1157 | 17 | 10 |
| pairs-MT | 2676 | 345 | 1430 | 17 | 6 |

Number start [8,4,0,4,6,1,8,3,1,5,2,4] → [0,1,1,2,3,4,4,4,5,6,8,8]. Pair start with keys [3,1,3,0,1,3,0,1] and original positions 0..7 → [(0,3),(0,6),(1,1),(1,4),(1,7),(3,0),(3,2),(3,5)] for each arm. Exact normalized expectation at START-EXPECTED.json. The reference reader's producer, actual visits and full linked-exact record replay are NOT RUN; this is only a desk expected answer.

## Exact price and extrema; what changed from freeze

PRICE.md includes actual per-branch E3 row decompositions and conditional recurrences, uniform-width fully attained work/construction/events extrema and depth formulas, natural and pair cases. n=10,100,10000 formulas only; the 10000 case **never executed or materialized**. No fixed-n unrestricted work maximum when varying key widths; exact work depends on keys. At fixed width B with enough distinct keys (n≤2^(B−1)), simultaneous attained extrema for ascending/descending insertion and contiguous merge ranks proved. At n10000 use B15 for attainable bounds. Original B14 frozen table preserved as bound table, because 8192 available ranks cannot realize every distinct-key witness. The added B15 formula-only computation is supplemental, no data or algorithm tuning. Checked extrema against all 874 permutations (sum n! for n=0..6) × four arms × both representations: 6,992 passes, including W,C,E and comparisons. Freeze mistakenly wrote 873 instead of 874, actual count and loops preserved. Independent tiny constructive controls n≤10, 176 passed, also check exact depth extrema. Freeze's shorthand min ascending/max descending only for IR; IT is opposite, due to insertion after equality. No failed results adjusted.

Concrete choice: for wide fixed keys B15 and length 100, MR W range 77,565–114,158 (natural), MT 90,068–136,427; MR depth 53–102, MT 10. For n=10000 symbolic MR W range 15,321,593–23,710,870, MT 17,826,692–28,458,311; MT depth exactly 17. These are mathematical invoices for finite normal runs and not instructions to launch a large run; actual capacity unknown. The complete natural/pair tables and associated C,E,depth in PRICE.md and JSON files.

## Missing evidence and reader next actions

- Actual descriptor bytes and receipt binding, actual reader and admission, complete canonical private/public bytes, native compilation and resource/capacity behavior: NOT RUN by card's input and read/test constraints. The two source models share the mathematical tariff functions but not traversal or price accumulation. Neither independent implementation nor formal proof kernel is qualified; reader selected by coordinator remains essential.
- General pair equality beyond natural comparison: not available as a verified primitive; key-equivalence use explicitly narrower. No total physical stack or retained-memory theorem.
- Exact width-constrained attained B14 extremes for n10000 not all established; B15 full attainable table supplied under explicit width premise instead. No exact global smallest W over arbitrary varying-width sequences; recurrences compute exact W for any stated input and width class extrema supplied.
- No record fault, unusual workload, capacity stress or solver work; no compiler/source modifications. Check logs preserved, all checks serial under 1 GiB. See commands below.

Reproduce in packet scratch with its pinned public inputs staged by repository path one directory above delivery: use the Python commands in COMMANDS.md. No actual E3/native invocation is supplied. All reported PASS counts are model/static checks under stated bounds, not native or compiler PASS. Author evidence only; review, gate, main integration and installation separate.
