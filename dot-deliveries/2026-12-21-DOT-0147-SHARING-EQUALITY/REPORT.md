# Loom 0147: sharing and structural equality

**Verdict: PASS for the bounded Python shadow.** Both insertion orders retained all 256 distinct eight-leaf contents, even though all roots had the same B-value-v1 local summary. All **131,072** direct ordered comparisons agreed with the independent word prediction on equality, first differing leaf and visit count. An additional reader checked every serialized row without using the shadow. This is author evidence about the pinned rules and the model, not native OCaml evidence, a timing result, or project acceptance.

## Premise and source

**SOURCE.** At public LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`:

| Source | Standing and use |
|---|---|
| `compiler/VALUES.md:3–15,26–29,34–52` | The Milestone B immutable-value theory distinguishes natural content, ordered tuple content and builtin none. The proposed interner keeps one representative per content; content comparison may use local summaries only as a rejection test. Physical reuse is not a Loom observation. |
| `compiler/VALUES.md:55–79`; `compiler/src/value.ml:23–51` | B-value-v1 is a private development convention, not the designated wire format or evaluator hash. The documented pair is A = **5737421554731**, B = **4399495151043**; both canonical natural frames have local summary **457519830**. The checker verified only this pair using the byte fold and its independently expanded sum. |
| `compiler/src/value.ml:58–86` | Identity continues pending work; next comes summary rejection. Content kinds determine equality; the tuple case tests width before a call-local **ordered** pair lookup, then schedules fields in increasing index order. A matching summary or node number is not a verdict. |
| `compiler/src/value.ml:88–114`; `compiler/src/value.mli:1–3,16–20,26–40` | Interning reuses the same content comparison; the temporary candidate receives the next unused number, consumed only if stored. Tuple fields are snapshotted. The store scope constrains tuple children, while the equality interface also permits cross-store comparisons. |
| `compiler/fixtures/boundaries/value_counts.ml:1–18,25–26,41–129` | Existing instrumented checks specify 16 observations (below). Only their public source was read. |

**INFERENCE.** In this model, the natural sort supplies two members of the carrier. A/B words are notation for carrier contents, not a Loom source form or an equality observer. In any fixed full binary shape a leaf may change from A to B without changing the summary fed to its parent. At each internal node the width-two header is fixed and the ordered streams of two four-byte child summaries are unchanged by induction. Thus all fillings of that shape have the same summary. A differing leaf still makes ordered contents unequal. Node identity is independent of the summary: it identifies the interned representative, not its lookup group.

**INFERENCE: why distinct but content-equal stored nodes do not arise.** Start with one none. Assume previously stored children are already represented canonically. A new request computes the same local summary as any content-equal representative. The equality walk compares structurally and uses physical sharing to skip, not to terminate, a subtree; the candidate lookup either returns that one representative or stores a genuinely new content. The model checked that each repeated word returned the old representative, each distinct word had a different stored node number, and all 256 roots survived. A transient candidate can be content-equal but physically distinct from a stored node. That is not a second stored node. Likewise another store is a different premise. The same-store conclusion does not assume a lookup-bucket traversal order.

## Measured results

**PROPOSED experiment, executed in Python.** F used ascending and R descending word order, with the initial two natural admissions in corresponding order. Bottom-up construction made the four, two, then one tuple requests per word. Only same-store identities and pairs were used. The following inventories and counts were identical in F and R.

| Content class | Stored | Requests | Reuse hits | Model local summary |
|---|---:|---:|---:|---:|
| Initial builtin none | 1 | 0 | 0 | 20,571 |
| Leaf | 2 | 2 | 0 | 457,519,830 |
| Two-leaf tuple | 4 | 1,024 | 1,020 | 860,551,231 |
| Four-leaf tuple | 16 | 512 | 496 | 285,206,872 |
| Eight-leaf tuple | 256 | 256 | 0 | 302,998,916 |
| **Per store** | **279** | **1,794** | **1,516** | |

**INFERENCE: visits by sibling interval.** For an unequal pair let `i` be its zero-based first differing leaf, found by comparing the words without using nodes. The direct comparator visits root, two inner tuples and that leaf. Each right step visits one whole, equal left sibling first; its canonical identity cuts that sibling to one visit. Each left step leaves its right sibling pending, then bypasses it on failure. Thus there are `4 + popcount(i)` visits. Equality has one physical-root visit. With first word fixed, the second word has `2^(7-i)` choices for any `i<8`: its first `i` bits are fixed equal, bit `i` is fixed unequal and its suffix is free.

| Common prefix | Pairs per store | First mismatch path | Visits per pair |
|---:|---:|---|---:|
| 0 | 32,768 | `000` | 4 |
| 1 | 16,384 | `001` | 5 |
| 2 | 8,192 | `010` | 5 |
| 3 | 4,096 | `011` | 6 |
| 4 | 2,048 | `100` | 5 |
| 5 | 1,024 | `101` | 6 |
| 6 | 512 | `110` | 6 |
| 7 | 256 | `111` | 7 |
| 8 | 256 | none (equal) | 1 |

Each store had 65,536 direct root calls, 65,280 unequal, 256 reflexive equal and **300,032 visits**. Per store the visit histogram was `{1:256, 4:32768, 5:26624, 6:5632, 7:256}`; 38,912 identity shortcuts and 195,840 ordered-pair insertions, with zero visited hits. Swapping sides agreed on all fields, and reversing build order made no difference. The direct counts exclude both lookup and the additional witness calls.

**Measured shadow lookup only.** One oldest-first scan of exact-summary candidates per request gave 39,533 comparison calls and 171,589 visits per store, at most seven visits per call. The per-class call/visit counts were natural 1/1, two-leaf 2,556/6,644, four-leaf 4,336/15,056 and eight-leaf 32,640/149,888. These are not the OCaml library's bucket order, arithmetic work, or lookup counts. No library bucket-order assumption was needed for the root-pair predictions.

## Minimal witnesses

**PROPOSED control mutations, executed in both shadow stores.** The numbers below are visits; paths read left-to-right with 0 = first field and 1 = second. The extra selections used **22 healthy and 20 mutated calls** total, not in the 131,072 direct-call count.

| Change | Witness | Healthy → mutated |
|---|---|---|
| Accept matching local summaries | A vs B | False → true, 1 visit both. |
| Immediately return on physical identity instead of resuming | AA vs AB | False at `1` in 3 → true in 2. |
| Drop pending outer frames when expanding a distinct tuple | AAAA vs ABAA | False at `01` in 4 both. One live outer sibling frame is lost, but the inner mismatch already prevents reaching it. Positive check on mutation placement; no observed answer or visit-trace difference. |
| Schedule only the first field | AA vs AB | False at `1` in 3 → true in 2. |
| Reverse field traversal | AA vs BB; AA vs AB | False stays false. The first witness changes path `0` → `1`, both 2 visits. The second keeps path `1`, visits 3 → 2. Trace-only differences. |
| Reuse a visited set between calls | AA vs AB, then AB vs AA, then AA vs AB | Fresh sets: false / false / false, 3 visits each. Shared set: false / false / true, 3 / 3 / 1. First failure leaves a pre-proof mark; the reversed ordered key does not match it. |

For the explicit last-leaf control, AAAAAAAA vs AAAAAAAB visits `ε, 0, 1, 10, 11, 110, 111` and stops on `111` in seven visits. The reversed arguments still have that path.

**INFERENCE.** Dropping outer continuations *on expanding a nonidentical tuple* is narrower than returning immediately on physical identity. In the canonical same-store carrier, a nonidentical nested tuple on the walk has unequal contents, so after that expansion the algorithm reaches a mismatch, not the outer frame it would have used on success. That makes this exact mutation inert for the specified observer under the premise, not an optimization proven for the whole interface. If the corresponding first children were physically distinct but content-equal tuples `[A,A]`, followed by A versus B in the outer second field, the dropped frame would conceal the outer mismatch. That premise is unavailable for stored nodes within the tested store; this separating case was **NOT RUN**. This result does not say that discarding frames at an identity shortcut is safe: AA vs AB directly refutes that broader change.

## Available source controls and exclusions

**SOURCE (expected, not run).** `value_counts.ml:41–45` has two physical self-comparisons at depths 1 and 32 (true, 1 visit); `:47–57` has three re-intern observations at each depth (six total: reuse true, 3 visits). `:59–70` gives two cross-store equal observations (true, 65 visits); `:72–84` gives two cross-store unequal same-summary observations (false, 33 visits); `:86–99` gives two same-store natural observations (false, 1 visit); `:101–118` gives two after-shared-child observations (false, 3 visits). The fixture resets its visit counter per observation at `:10–18` and expects 16 observations at `:129`. All 16 native/instrumented observations are **NOT RUN**. Shapes in the shadow are aligned and binary; the tuple width guard is modeled but a same-summary width rejection is **NOT RUN**. Distinct kinds, cross-store behavior, native identity and fixture counts were not inferred from the shadow.

**PROPOSED follow-up.** Keep the one-frame failure `AA` vs `AB` as the smallest continuation check; if the wider comparison interface is separately verified, use an equal first-field continuation with distinct representatives to distinguish outer-frame loss. Neither suggestion changes source, tariff, installation or standing.

**Reproduction.** [PREDICTIONS.md](PREDICTIONS.md) was sealed before either check; [PRECHECK.log](PRECHECK.log) and [CHECK.log](CHECK.log) record UTC commands and results, with exact reproduction in [COMMANDS.md](COMMANDS.md). [FIXTURES.json](FIXTURES.json) declares the choices. [SHARING.json](SHARING.json) includes measured summaries and witness traces. [PAIRS.tsv.gz](PAIRS.tsv.gz) contains the six-column row-major table documented in COMMANDS, checked by a separate XOR-based reader. Limits: serial CPython 3.12.16 with 1 GiB address space, 512 stored nodes, 4,096 construction requests per experiment, 32 visits per comparison; no cap was reached (max 279, 1,794, 7). No native run, installation, external review, or new natural pair search.
