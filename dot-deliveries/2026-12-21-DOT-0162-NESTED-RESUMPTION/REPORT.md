# SEALED: nested Reader and Checker resumption, bounded author evidence

**INFERENCE from executed desk checks.** All **2,478** labelled sources passed the modeled Reader phase. The 24 unedited sources agreed at every written node, span, child position and resolved form; the 2,454 single-edit sources agreed on the first refusal and its exact location. Both models had the same application-frame counts on all 24 admissions. All nine planted transition changes were distinguished. The finite experiment is sealed; no Loom code, evaluator, native stack or capacity claim was tested.

## Source and scope

**SOURCE.** The six input blobs in `INPUT_BINDINGS.json` are the exact bytes at LoomLang pin `554bea9417426cbcedfb2d0117e2b274058d5a66`. The links below use that pin.

| Public lines | What they support |
|---|---|
| [READER.md:13–33](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/READER.md#L13-L33) and [reader.mli:1–22](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/src/reader.mli#L1-L22) | Ordered written application children, raw heads and half-open spans, zero-based byte offsets, one-based line and column; original bytes and EOF are retained. |
| [reader.ml:136–217](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/src/reader.ml#L136-L217) | Maximal word/digit scans, completed lexical pass, replay lookahead, and application span taken through the consumed closing bracket's **end** position. |
| [reader.ml:219–279](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/src/reader.ml#L219-L279) | A nonempty list pushes a frame containing its head and completed reverse prefix. `finish` either selects another child or closes and reverses once. Empty lists close with no frame. Definition span ends at the body end. |
| [CHECKER.md:9–14,20–43](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/CHECKER.md#L9-L43), [checker.mli:1–15,28–44](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/src/checker.mli#L1-L44) | Binding, preorder and source diagnostic contract: one local slot, variadic tuple, binary arithmetic, and refusals with definition index, path and an original source position. Entry follows body resolution. |
| [checker.ml:65–110,144–168](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/src/checker.ml#L65-L168) | Stable cause names and facts, word-start anchor, reserved/parameter lookup, and reverse-to-written assembly including `[right; left]` for arithmetic. |
| [checker.ml:170–246](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/src/checker.ml#L170-L246) | Resolve operation and arity before children; resume a sibling from the **frame's parent path** plus its stored next index. Whole checked application keeps the Reader span. Entry selection follows all body checks. |

**INFERENCE.** This is one admitted ASCII declaration, with byte prefix `def main[x]=`, selected entry `main`, exactly one final LF and no host resource faults. All expression coordinates are on line 1, column offset plus one; the EOF is line 2, column 1. The models distinguish the span of a head word from the whole application and compare literal `1` by decimal contents, not by store identity. Header validation is the exact one-definition header, not a model of arbitrary declarations or the byte-limit faults. Unlisted documents mentioned by the pinned text were not opened. Neither check executes a selected Loom body.

## Construction and independent desk replay

**INFERENCE.** Let the seed be `x`. At layer j put the preceding expression in slot `p_j=(j+s) mod 3`, and put `add[x,1]` and `tuple[]` in the other slots in order. Explicit interval arithmetic starts at byte 12: a wrapper's first child starts six bytes past its head; later child starts advance by the preceding child's length plus one comma. In a side add, the local starts four bytes after the head and the literal starts six bytes after it. These are obtained from the construction's fixed atom lengths, without scanning or searching the edited bytes. Construct the source separately bottom-up. Flatten both trees in preorder with each node's arity: that uniquely determines ordered parent-child relationships.

**INFERENCE.** The construction gives `B_0=1, B_{j+1}=B_j+24` for the body length and `N_0=1, N_{j+1}=N_j+5` for its nodes. Each layer contributes the wrapper, an add and its two leaves, and an empty tuple. So the source length is (14+24d), the application count is (3d), the reference count (1+d), and the literal count (d). For each negative check only the designated word changes. The changed word starts at the same byte; node spans that cross that word's end and later positions grow by its length change. The direct interval walk predicts that first fault; the Reader desk machine then independently scans, replays and builds all of the raw tree. The Checker desk machine uses visit/finish/assemble and a reversed linked path, as opposed to the oracle's written tree and arithmetic intervals.

**INFERENCE.** Definition index is 0. For the seed refusal, the path descends through `[p_{d-1}, ..., p_0]`. For the lost head of an add at level j, the path is `[p_{d-1}, ..., p_{j+1}, a_j]`, with (a_j=1) if (p_j=0), otherwise 0. The cause is `resolve.unbound_variable` with name `missing` at the seed and `resolve.unknown_call` with name `lost` at an edited head. Their minimal examples are:

| Edited word | Smallest label | Start (line, column) | Path | Checker outcome |
|---|---|---:|---|---|
| seed | d=0, s=0 | 12 (1,13) | `[]` | `resolve.unbound_variable` |
| side add | d=1, s=0, j=0 | 20 (1,21) | `[1]` | `resolve.unknown_call` |

The latter stops *before* its two written operands. The former is at the root and has an empty path, not an absent path. Both Reader parses succeed. Neither reaches entry selection. No earlier independent failure exists in these edits: `missing` and `lost` are ordinary lexically valid words, every other name/role is unchanged and there is one replaced site per input.

## Pending applications, siblings and resumes

**INFERENCE.** Count a frame as pending while one of its children is current. Count an outstanding sibling only when not yet selected; do not count the current child. For the Reader, a separate lexical bracket annotation measures the unselected arity but is never a branch condition or a source of accepted tree nodes. Its parser still uses only lookahead to finish or resume. The Checker measures the actual remaining child list. Count one resumption on every child completion that returns to a pending frame, including final completion; also report selecting another sibling separately.

- A wrapper receives 3 resumptions, selects 2 next siblings and pops once. Its add receives 2, selects 1 and pops once. Its empty tuple does not push a frame. Thus successes have (5d) resume deliveries, (3d) next-sibling selections and (2d) pushes/pops per machine; Checker does (3d) assemblies including the empty tuples. Every nonempty parent's resume count was checked by its source start, not only in aggregate.
- The prior subtree adds a wrapper frame; the side add needs two frames (wrapper plus add). Hence `P_0=0, P_{j+1}=max(1+P_j,2)`, or `P_d=d+1` for `d>=1`.
- Let `M_j` be peak total outstanding siblings after j layers. The nested child contributes `2-p_j+M_j`. The add has one unselected operand at its first child, giving `2-a_j+1`; an empty tuple contributes at most one and does not increase the max. Hence `M_0=0, M_{j+1}=max(2-p_j+M_j,3-a_j)`. Updating the total on each push and each sibling selection suffices, since the final child leaves zero outstanding in its own frame.
- Source-order expression/visit and finish transitions on a success each count (N_d). At a rejection at preorder index k (zero-based), the Checker has visited k+1 nodes. It has finished k minus the number of still-pending ancestors; no frame has received a result from the rejected node. This explains why an early head fault reduces visits and assemblies even though the Reader retains every raw node.

**SOURCE (executed data; logical counters).** The two machines and the recurrence agreed on every baseline:

| Depth | Pending peak | Outstanding peaks s=0,1,2 | Reader/Checker resumes per admission |
|---:|---:|---|---:|
| 0 | 0 | 0, 0, 0 | 0 |
| 1 | 2 | 2, 3, 3 | 5 |
| 2 | 3 | 3, 3, 5 | 10 |
| 7 | 8 | 8, 9, 9 | 35 |
| 31 | 32 | 32, 33, 33 | 155 |
| 128 | 129 | 129, 129, 131 | 640 |
| 129 | 130 | 129, 131, 132 | 645 |
| 512 | 513 | 513, 513, 515 | 2560 |

At d=129, s=0, aggregate unselected siblings were fewer than pending frames at their respective peaks. At d=512, s=2 the unselected-sibling peak was greater. The two measurements are different; neither is a bound on stack or physical storage.

## Panel, limits and differing transitions

**SOURCE (executed author evidence).** Over the three shifts the total depth sum was (3(0+1+2+7+31+128+129+512)=2430). Each of 24 labels supplies a baseline and a seed edit, plus d lost edits. Depth 0 has coincident bytes across all three shifts and was not deduplicated. Six public blobs matched SHA-256; every Reader raw tree was compared (4,469,538 node rows over the panel). All baselines compared every checked node; for invalid rows the result was compared to the first predicted diagnostic, not to a completed checked tree that cannot exist.

| Phase | Measured result |
|---|---:|
| Reader syntax pass | 2478/2478 |
| Checker admitted, entry index 0 | 24 |
| Checker seed / lost refusals | 24 / 2430 |
| Checker visits / finishes / assemblies | 2,241,273 / 1,790,898 / 895,842 |
| Reader / Checker child-completion resumes | 4,467,060 / 1,790,874 |
| Maximum nodes / longest source | 2561 / 12308 bytes |
| Maximum source-style model counters | Reader 19478; Checker 6663 |
| Labels, nodes, transitions or memory CAPPED | none |

**INFERENCE.** Model-counter units are lexical tokens for the validation and replay scans plus the expression/finish control steps and four fixed boundary units for Reader; Checker counts visits, finishes, assemblies and five fixed boundary units. These are instrumentation units, not instruction counts. The interval oracle visits at most 2561 positions in a view; each exact position/path comparison uses its own explicit mathematical data. Cap checks are 3000 labels, 4096 nodes, 50000 logical transitions per input per machine, serial at a 1 GiB address-space ceiling. No source or native bound is inferred from these caps.

**SOURCE (executed controls).** At each smallest tested witness, all other rules stayed fixed. Full traces are kept only for the smallest two unaltered-rule refusal examples and the smallest distinguishing controls for which a trace is available. The empty-application altered parser refuses at its right bracket; its record has the exact refusal byte rather than a surviving tree.

| Altered transition | First panel witness | Difference |
|---|---|---|
| Reader double-reverses argument recovery | d=1,s=0 baseline | First child changes from `x` at 18 to empty `tuple[]` at 29. |
| Reader uses closing bracket start as end | d=1,s=0 baseline | Root span ends at 36 instead of 37; declaration end shifts with it. |
| Reader discards prefix on resume | d=1,s=0 baseline | Root has one child instead of three. |
| Reader demands an expression in the empty list | d=1,s=0 baseline | Syntax refusal at byte 35. |
| Checker loses restored parent path on sibling visit | d=2,s=0, lost j=0 | At byte 35 path becomes `[1]` instead of `[1,1]`; cause unchanged. |
| Checker uses one for every resumed sibling index | d=1,s=2, seed | At byte 35 path becomes `[1]` instead of `[2]`; cause unchanged. |
| Checker double-reverses tuple assembly | d=1,s=0 baseline | First checked child becomes empty Tuple instead of slot 0. |
| Checker swaps `Add` operands | d=1,s=0 baseline | At preorder row 3, Literal at byte 26 replaces slot read at byte 24. |
| Checker changes the local slot to one | d=0,s=0 baseline | Same span and raw token, wrong resolved binding. |

**INFERENCE.** A count-only check cannot detect the wrong-parent-path and stuck-index variants: the exact same written byte/cause can land on a different path. A shape-only check also cannot detect the incorrect close span. These are sensitivities of independent desk models, not observed defects or requests to modify production.

**SOURCE (replay).** `RESUME.json` contains the per-depth phase totals, all 24 metric rows, smallest witnesses, and exact ordered digests over all streamed source/diagnostic records. `check_resume.py` reproduces it. `audit_resume.py` derives the offsets by transporting older sites through affine prefix insertions; it derives Checker visit/finish/assemble counts from sorted start locations and pending ancestor counts, and independently reconstructs every depth digest and the combined digest. Neither script reads or executes compiler code. `RUN_LOG.txt` retains the actual commands and clocks. The JSON is replayable by `ulimit -v 1048576; python -B check_resume.py --verify RESUME.json`, followed **serially** by `python -B audit_resume.py RESUME.json` in the delivery folder.

**PROPOSED.** Keep a paired child-index diagnostic and a half-open close-span witness whenever resumption machinery changes. Measure logical progression separately from host stack capacity; if native evidence is wanted, require an independently handled native card. No change, acceptance, installation or closure is proposed here.
