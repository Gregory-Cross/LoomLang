# Predictions recorded before the shadow run

**SOURCE.** This is the Milestone B immutable-value carrier. Natural content is a nonnegative integer; tuple content includes width and ordered field contents; builtin none is a distinct carrier member (`VALUES.md:11–15`). The two admitted naturals, and only these two for this experiment, are A = 5737421554731 and B = 4399495151043. Their distinct headers have the documented local summary 457519830 (`VALUES.md:66–79`; `value_counts.ml:25–26,86–99`). This is a development interner summary, not a protection or a wire or evaluator-hash contract.

**INFERENCE.** At any one leaf of a fixed full binary tuple shape, replacing A by B preserves the summary given to the parent. For each internal node the fixed width-two header and two ordered, four-byte child summaries determine its summary. Induction makes the root summary independent of the fillings of that shape. Content is different whenever any leaf differs; physical identity is a property of interned representatives, not of matching summaries.

**PROPOSED finite experiment.** Start each store with builtin none. Admit each leaf once; use A,B in F and B,A in R. In increasing eight-bit word order F, and decreasing order R, issue the four, two and one bottom-up tuple requests per word. Predict inventory by distinct subtree words:

| Content class | Distinct stored | Requests (per store) | Repeat hits |
|---|---:|---:|---:|
| Initial builtin none | 1 | 0 (initial insertion) | 0 |
| Leaf | 2 | 2 | 0 |
| Two leaves | 4 | 1,024 | 1,020 |
| Four leaves | 16 | 512 | 496 |
| Eight leaves | 256 | 256 | 0 |
| Total | 279 | 1,794 | 1,516 |

In the shadow only, scan exact-summary candidates oldest first. Its per-level lookup equality call count is one for leaves, and `f * (1+…+m) - m` for a tuple width class with `m` distinct subtree words each requested `f` times: 2,556, 4,336 and 32,640; total 39,533 per store. This is not a prediction about the library's table traversal. These four known summary classes and the initial none will be read from the fixed fixtures, not determined by looking for more leaf pairs.

Compare each ordered root pair in each store, independently of insertion order. Identical words: true, no mismatch path, one visit. Otherwise let `i` be zero-based first differing leaf index, equal to their common-prefix length. Its three-bit index gives the left/right path. The path has four visits including root and leaf. At every right turn the complete earlier left-sibling interval agrees and is represented by a single shared node, hence one additional identity visit; a left turn does not visit its right sibling before failure. So `visits = 4 + popcount(i)`. In a canonical same-store comparison, a genuinely distinct tuple always contains a mismatch, so a fresh visited set produces no hits here even though entries are made.

| Common prefix | Comparisons per store | Result | Mismatch path | Visits per pair |
|---:|---:|---|---|---:|
| 0 | 32,768 | unequal | 000 | 4 |
| 1 | 16,384 | unequal | 001 | 5 |
| 2 | 8,192 | unequal | 010 | 5 |
| 3 | 4,096 | unequal | 011 | 6 |
| 4 | 2,048 | unequal | 100 | 5 |
| 5 | 1,024 | unequal | 101 | 6 |
| 6 | 512 | unequal | 110 | 6 |
| 7 | 256 | unequal | 111 | 7 |
| 8 | 256 | equal | none | 1 |

For any fixed first word and prefix length `i < 8`, choose the suffix of the second word freely after forcing bit `i` different; gives `256 * 2^(7-i)`. Expect 65,536 comparisons and 300,032 visits in each store; 131,072 and 600,064 across both. Swapping sides or store build order preserves all three observed fields. The last-leaf witness has visit paths epsilon, 0, 1, 10, 11, 110, 111.

**PROPOSED fault controls.** The scripts test only canonical nodes built by the main experiments; control calls are reported separately.
- Accept equal local summaries as complete: A vs B flips false to true in one visit.
- On identity, return true instead of resuming: AA vs AB flips false/3/1 to true/2/no mismatch.
- When expanding a distinct tuple, discard pending *outer* frames: AAAA vs ABAA must still fail at 01 in four visits, but loses an outer sibling continuation internally. With canonical same-store content, such a descent cannot return true, so that outer work is unreachable. A separate, hypothetical content-equal but physically distinct inner pair would separate the rules; it is not constructed or tested.
- On tuples, schedule only the first field: AA vs AB flips false/3/1 to true/2/no mismatch.
- Schedule fields in reverse: AA vs BB remains false but its first mismatch becomes 1 instead of 0 (two visits each); AA vs AB remains false at 1 but visits drop from 3 to 2.
- Reuse the same visited set across calls: the initial AA vs AB fails in three visits and leaves the root pair marked before the failure. AB vs AA still fails in three (ordered key), then AA vs AB becomes incorrectly true in one. Under a fresh set all three calls fail in three visits.

The source's 16 selected native/instrumented test observations are source expectations, not results of this experiment. Limits: each fresh model store 512 stored nodes and 4,096 construction requests; each equality call 32 visits; fixed two-store and fixed mutation selections; serial Python under a 1 GiB virtual-memory ceiling. No new leaf pair is sought.
