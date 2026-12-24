# Independent 0531 reader

**PASS, conditional on pool values restricted to {0,1} (plus E3's reserved empty/none), for construction reduction and n=1..60 exact finite search.** All 30 comparable doubling pairs satisfied the law; universal reverse inequality is OPEN. No evaluator, Lean, work-minimal or literature result from this reader. Read statement and E3 page only; edition hash verified `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` as bound. No lead search/table/proof read. Pre-run freeze q0531/reader.freeze.md sha256 a28466ef272c613e8f94b2c78d10d333f2bc06e53eefa1f33339fa3f78606d3b.

## Reduction

SOURCE E3-a (lines 17,19): pool contains naturals, tuples, cases; both profiles resolve only written forms there; E3-b (29,42,50,53): addition, truncated subtraction and length are the only natural-forming rows, each charges bits(result); tuple formation of arity j charges j+1. E3-c 65–67: reserved empty tuple and none, fresh names even for equal formed values. E3-b 39,45,46 and E3-c 81: get, literal/local, paid call and its matcher preserve already available references, not new natural payloads.

INFERENCE: Walk a particular successful finite run chronologically through commits. Build a straight list of natural add/sub steps, starting with available 0 and 1; maintain all natural contents obtained thus far (not their original formation identities). A natural formed by add/sub has operands already obtained, so append the same operation if its result is still new; otherwise skip. A negative mathematical difference is truncated to 0, already available. All retained numbers may be used twice or more; actual program uses distinct read sites, paid work but zero construction. The erasure preserves existence of a run with construction not greater, not exact event identities or work. Calls (normal or tail), let, analysis, ruled calls and their matcher destructure/pass references and select continuations; they cannot invent a new natural. A call unmatched would not be on a successful returning path. Comparison and case formation produce case/tuple-related values, not new natural contents; their payloads are existing references or empty/none. Get takes a field that already existed. Ignore all such nonnatural formations except for length charging.

For first length returning new natural j: its tuple of arity j must come from an earlier tuple formation of cost j+1, since the initial pool has only 0/1 plus reserved empty/none. Charge that formation once against replacing the first length (construction bits(j)); no same formation can have a second distinct arity. If j already available (including j=0,1), no replacement needed. Construct j from 1 with left-to-right binary method B(j). For j≤11 the simple doubling then optional +1 sequence has cost ≤j+bits(j)+1 (can verify directly: B(1..11)=0,2,4,5,8,7,10,9,13,12,16). For j=2m, B(2m)=B(m)+bits(2m) and B(m)≤m+bits(m)+1 implies bound since bits(m)≤m. For j=2m+1, B(j)=B(m)+2bits(j), so desired bound follows from 2bits(m)≤m for m≥6, which holds at m=6,7 and for higher widths because 2^(L−1)≥2L for L≥4. Thus all length replacements can be paid by distinct original formation+length charges. If some intermediate from replacement is already available it can simply be skipped. Therefore extraction gives a graph of available natural contents with no larger construction.

Conversely any finite straight list can be written as nested lets with an add/sub of two previously bound locals or literals 0/1, followed by the target local. Each literal/local costs (1,0); let structural; each add/sub forms exactly bits(result). Distinct positions get distinct paid reads; even doubling can be written with two separate reads. No calls or analyses needed. Choose sufficient finite work; the list realizes its construction. Discard redundant results and zero, since content reuse is supported and cannot worsen construction. Consequently minimal construction equals the minimum list cost over positive distinct numbers added to available set {1}.

**Scope caveat:** literal tuple of arbitrary arity j consisting only of references to 1 would permit length at construction bits(j) with no tuple formation. If “text may hold no number but 0 and 1” meant only numeric leaves, the proposed reduction and triangular bound fail, e.g. preloaded tuple of four 1s yields 4 at cost3 < triangular bound5. The law explicitly says pool within {0,1}; that must prohibit such nonempty pooled compounds, not merely prohibit other numeric literals. Reserved empty/none harmless.

## Completeness of exact finite search

Each novel value is >1 and its cost is bits(value). A transition either adds any two existing values (same allowed), or subtracts smaller from larger; negative/zero or existing results cannot help. No absolute-value variant adds new negative semantics: ordered larger-minus-smaller is just an admitted orientation. Every new maximum increases width by at most 1 as x+y≤2M and x-y≤M. For target of L bits, first attainment of each width 2..L is a distinct result of that width, so construction ≥ triangular L(L+1)/2−1. Powers attain with doubling. Equality forces exactly L−1 form events, one at each width, and no other construction; max after L−1 steps≤2^(L−1), hence any target of width L achieving bound must equal 2^(L−1). This is an exact paper lower bound.

For a budget b, maximal possible width L is the largest with triangular−1 ≤ b, so every path's maximum value ≤2^L−1. This is a proved value cap, including overshoot for subtraction, not a target-value cutoff. Start with a binary-chain witness upper u; search with budget u−1. DFS only adds novel values, records remaining budget and given set. Equal set with no larger remaining is dominated because future operations and costs depend only on set (and all previously acquired values can be retained in straight lists). Same-result operations have identical construction and successor set, so one representative suffices. Direct final add/sub checks every candidate pair. To reach target n, final predecessor max≥ceil(n/2); prune only if enough work-in-construction budget for all first missing widths up to bits(ceil(n/2)) plus target width is absent, or max too small to get there and budget cannot form any larger value and target. Final target cost reserved in all subsequent choices. Any found better chain updates u; a failed exhaustive search at u−1 proves minimality. If u reaches the triangular bound, lower proof suffices. No other heuristic pruning; value ordering only. Python model, not executed Loom program. 
Commands (each separate shared lock / 4GiB VM limit):
```
flock loom-workshop-r5/build.lock bash -c 'ulimit -Sv 4194304; timeout 90s python -B q0531/reader_search.py 1 30' > q0531/reader_1_30.jsonl
flock loom-workshop-r5/build.lock bash -c 'ulimit -Sv 4194304; timeout 120s python -B q0531/reader_search.py 31 45' > q0531/reader_31_45.jsonl
flock loom-workshop-r5/build.lock bash -c 'ulimit -Sv 4194304; timeout 120s python -B q0531/reader_search.py 46 60' > q0531/reader_46_60.jsonl
```
All exited zero, 60/60 exact rows with witnesses, 99,275 visited DFS calls, largest memoized state count 589, summed in-script search time 0.226643 s. No timeout/memory cap reached. For n=59, one optimum cost30 uses 2,4,3(4−1),7,14,28,31,59 (last 28+31); 23,807 DFS calls, largest table589. No universal doubling proof from this experiment; only possible to compare n≤30 because 2n≤60.

C(1..60):
```
1..10  0 2 4 5 7 7 10 9 11 11
11..20 14 11 14 14 15 14 18 16 19 16
21..30 19 19 20 16 20 19 20 19 23 20
31..40 23 20 25 24 25 22 26 25 25 22
41..50 27 25 27 25 26 26 27 22 27 26
51..60 27 25 30 26 30 25 30 29 30 26
```
0/30 doubling failures, 0/60 triangular failures; equality exactly 1,2,4,8,16,32. Search script and JSONL logs preserve witnesses. This proves finite numerical results under the reduction, not unconditional general law.

## Post-freeze blind comparison

Only after writing the search and completing all three independent runs did I read review-only/STATEMENT.md and table60.txt. The author's statement adopts the strict pool restriction and expressly distinguishes the alternative reading, matching the independent caveat. Compared 60 distinct rows by n: 60/60 exact matches, zero discrepancies. Author numbers were not used in pruning or constructing witnesses.
