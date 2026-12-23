# 0344 · Independent logical live-cell evaluator

**PARTIAL —** Standalone text determines the logical live peaks for the 30 selected starts given explicit reading choices. All 30 hand-predicted terminal outcomes and peak predictions agreed; 28/30 complete W,C pairs agreed (two manual addition slips corrected below). Eleven supplemental starts matched their predicted peak and stated axes/costs. Patched reference comparison NOT RUN: implementation was neither supplied nor read. Full E3 admission, wire/terminal encoding, rule-selection records and validation are NOT RUN; the sole allowed input cannot establish them. Author evidence, not independent review.

SOURCE: Card pins base 3240bc189346a71dad3962dae1191fb6033a4ff8 and sole text at branch claude/cloud-2026-12-23-limit-on-live-memory full commit 9c00687243c488e8f996f56f21b7dde300a44c1e. Coordinator staged fetched public bytes; independently checked with sha256sum: 1627c140305227668b05d5e31a4f4d70dedbd27a368aa13d243269c0b37f7e4b. Public input manifest and card were the only other project material read. Proposed edition, not adopted behavior.

## Reading and construction
SOURCE: L-b enumerates holders; L-c charges rooms and formed values by identity, L-d checks peak after W,C, L-e projects greatest checked committed peak, L-f supplies syntax and tariffs. DOUBTS.md fixes 18 interpretive choices before implementation; EXPECTED.md records manually derived starts before implementation. FREEZE.txt binds both documents and scripts before execution. ADDITIONAL-EXPECTED.md predates supplemental run.

INFERENCE: A holder map with distinct tokens and a graph of value names implements logical V by a visited-name set and R by activation room stack. Every positive-growth event checks V+R+g before Commit. A same-definition jump leaves room unchanged; retained arguments survive unwinding old scopes. Formations have distinct monotonically increasing names even for equal contents. No physical storage manipulation or guard changes.

model.py takes documents shaped from L-f, emits symbolic JSONL (not official E3 schema). Events give row, ordered operands, planned quote, pre-event V/R/g, phase fragments, outcome, post-Commit A, and direct result name when applicable. Planned quote in a before-quote stop is diagnostic metadata, not emitted reference Quote. Names formed:k stand for text's pairs. Model lacks full intermediate binding/rule-selection lines and exact terminal release ordering. Full document grammar validation and independently declared choice counts are unsupported; admitted tree/DAG subset, simple ordered pattern matching, and document-only pool. Python arbitrary precision computes mathematical prices, not E3 SizePass algorithm. Exact C refusal details, actual bytes, native code, canonical observer records and patched reference remain NOT RUN. Model cap stops with model-bound, never semantic pass.

## Outcomes
INFERENCE: Row19 actual total entry1 + empty1 + two local reads2 + outer tuple5 =9W (manual8W). Row22 entry1 + first empty1 + document read1 + call1 + callee local1 + outer tuple6 (h=1,2) =11W (manual9W). Both C and peak agree; these are arithmetic slips, not text discrepancies. Rows18/J form two independent empty tuples, row19 two slots name same formation: V before outer formation 2 versus1; both total peaks happen to be9 because let reserves larger room. Row21 charges new activation while formed argument remains held. Row22 retains waiting first operand. Row23 visits subject twice, one paid jump, peak4 with no extra-room LiveCheck.

Supplement E records add's work-only hold release (g=3,V=0,R=4,L=6,deficit1); F/G omit LiveCheck with W or C insufficient even when L also fails. Row28 hold interruption only after check; row30 before-quote wins over L failure; row29 committed formation raises peak. H/I call and matching/no-rule both retain paid call. Rule-selection lines on live refusal are not supplied by this model.

## Live versus cumulative construction
SOURCE: L-c “Two formed values with equal content count twice”; L-e item6 says L is height, not balance.

| Program (40 iterations) | C | max A | result |
|---|---:|---:|---|
| A repeat sub by zero |40|6|1|
| B tuple then get field |80|6|1|
| C tuple then length |120|7|1|
| D nested one-field tuple |80|83|40 nested tuples|

A overlaps old/new 1 at Commit; C holds old number via tuple while forming new number. B discards aggregate after get. D keeps all ancestors reachable. These make sense as conservative *logical capacity*, not bytes or total allocations. Room is syntax-based including unvisited branches, so can exceed observed dynamic holder use.

## Text-breaking attempts
1. Much without construction payment: K returns a 4097-bit document natural with L=3,C=0,paying 2W. Arbitrarily large document graphs cost zero V by explicit choice. No positive-cost formed value appears without positive C. One paid entry can reserve huge static room with W=1,C=0. L is not an input-size or total-memory bound.
2. Order: L-f fixes child order; L-b fixes jump release and rule priority fixes selection. Reordering children can change peak because earlier values survive later evaluation; room itself depends on position. One tuple child can form a large value, the other transiently form several large values before returning document literal: first order raises overlap. These are distinct written orders, not two runs of one text. No unspecified evaluation order found in supported priced tree subset. Exact order of nonpriced binding/selection records and terminal releases is not fully supplied; needs complete trace grammar.
3. Larger L cannot fail where smaller succeeds under fixed admitted document, W,C and schedule. Induct on smaller run's committed events: same decisions, holders, balances and names give same V,R,g; if A<=L then A<=L' for L'>=L. Ordinary stop/no-rule outcomes remain identical until a live refusal. Increasing L past a refusal can expose later W,C refusal or interruption, not contradict monotonic successful return. This proof is conditional on L-f and admissions independent of L. E3 admission/observer rules are unavailable; no actual runtime tests.

## Changes
SENTENCES.md gives ten candidate replacements. Highest priority: distinguish scope of standalone promise, exact record grammar and ownership transfers.

## Reproduction and bounds
Python standard library only, cloud Linux, sequential batches under shared lock loom-workshop-r5/build.lock. Lock waited at most60s; each Python invocation had20s wall limit and 1,048,576 KiB virtual address limit. Model bound 2,000 logged events per start; examples max40 repeated formations groups. No timeout, cap or memory failure observed. Exact commands from delivery:
    flock -w 60 ../../loom-workshop-r5/build.lock bash -c 'ulimit -v 1048576; timeout 20 python -B make_starts.py && timeout 20 python -B model.py starts.json > results.jsonl'
    flock -w 60 ../../loom-workshop-r5/build.lock bash -c 'ulimit -v 1048576; timeout 20 python -B extra_starts.py && timeout 20 python -B model.py extra_starts.json > extra_results.jsonl'
Both exited0. Raw results retained. No project build or other source inspected. No physical host guard or safety tests.
