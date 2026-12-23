# Page-only independent reader — 0434

Read only STATE.md and FREEZE.md. No evaluator source, fixtures, or author trial outcomes. This is a hand derivation on the specified example, not independent execution or a review of implementation.

## Hand resume

Let E1 be entry, E2 local, E3 literal, E4 tuple, all activation 1; L and T are the local and tuple sites, Y the literal site. Those are symbolic identities, not claims about the exact wire encoding. Let r2 be the input reference for 2; r3 the sealed literal reference for 3. The page names the following save after E2 before delivering its result to the parent: available=(8,3), last=(1,0), paid ordinal=2, activation ordinal=1, formation ordinal=0. Entry and L visit counters are 1. Current triple=(r2,E2,E2). Parent T is open with position=1 and no completed child entries; its continuation must first deliver that triple, NOT evaluate L again. T's already-reached visit is 1 if reach is established on opening the frame; if it is assigned at the priced event, it is still zero at this cut. The page does not select one convention.

| Remaining step | Control and records | Available | Last debit | Paid ordinal | Formation |
|---|---|---:|---:|---:|---:|
| restore | no new entry, no new local, resume pending operand return | (8,3) | (1,0) | 2 | 0 |
| deliver child 1 | complete first slot with (r2,E2,E2); next evaluate Y | (8,3) | (1,0) | 2 | 0 |
| literal | Y visit 1, E3 paid (1,0), result r3 with literal provenance and supplying E3 | (7,3) | (1,0) | 3 | 0 |
| deliver child 2 | second slot completed; ordered operands [2,3], properly attributed origins | (7,3) | (1,0) | 3 | 0 |
| finish frame / tuple quote | both widths 2, arity 2; quote (2+2+2+1,2+1)=(7,3); root T visit 1 | (7,3) before hold | (1,0) before debit | 3 | 0 |
| hold / sizing / Commit | settle exactly (7,3), ordinal E4, fresh formation 1 with ordered refs [r2,r3]; T paid result supplied by E4 | (0,0) | (7,3) | 4 | 1 |
| return | empty pending stack; ordinary projection ⟨2,3⟩; no extra paid event | (0,0) | (7,3) | 4 | 1 |

Opening/delivering/popping frames are structural transitions and emit any structural records the schema requires, not additional paid events. Prior spent=(2,0); suffix spent=(8,3); total spent=(10,3); initial=(10,3)=spent+available. Activation count remains one; entry, L, Y and T each visit one at termination. Exact control uses selected T visit 1, debit=(7,3), available=(0,0) at Commit; ordinary result has no purchased exact sample. No refusal/host stop, no open frame after return. STATE lists quote/hold/sizing/Commit separately but defines whole event boundaries for snapshot, so these substeps need no independent memento in this hand example. The pages do not give the exact serialized field names, byte line counts, literal origin representation or full event record schema, so exact bytes cannot be hand-derived; the table gives semantic quantities determined by the example.

## Separating cases and ambiguities

1. (Essential, explicitly covered.) Compare cut A immediately after E2 before delivering child 1, and cut B immediately after that delivery before evaluating Y. Both have equal value/balance, same paid/activation/form ordinals, and same paid prefix. A owes child-return, B owes evaluation of Y. A restore that retains only balance, result, event ordinal and visited counts cannot know whether to append child 1 or evaluate Y. It may double-append or skip first child. The page's continuation jobs + completed-child records are essential; need a decoder invariant that position/slot entries agree with pending action, not merely exact schema and reference resolution. Structurally valid alteration of A's next job to Y while its completed=[] must fail closed or be rejected by authenticated endpoint validation, not silently skip child 1.

2. (Missing boundary detail.) Is T visit assigned when its frame opens or when the priced event is reached? The cut after E2 has T visit 1 under the former, absent/0 under the latter. Both eventually select root visit 1 and the same final output in this example. They yield different canonical snapshots, and a decoder can either reserve the visit or advance it at tuple event; mixing conventions can advance it to 2 and omit the selected root sample. The page should explicitly say when a pending frame obtains its visit and whether completion reuses the reserved visit; include the reserved visit in the job/frame where applicable. Without this detail the hand example determines final visit, not full checkpoint bytes. This is an underdetermination in the page-only description, not evidence the source or implementation is wrong.

3. (Authentication, not a missing logical value.) Output line count is not in itself a commitment to emitted content: replace the external byte sequence for E2 by another equal-length line while retaining the same current snapshot and line count. Resume emits identical suffix, but the combined stream differs from the intended stream. The page covers this only conditionally through independently authenticated predecessor state and ordered stretch digests. A mere state match cannot authorize an arbitrary prior stream. Bind the trusted prefix digest or authenticated stretch/index to the saved boundary; verification should test same-count wrong prior record, or scope claims to suffix alone. FREEZE explicitly does not promise crash-transactional record delivery.

Page result: hand numeric ledger closes; continuation and fresh-id requirements are justified. Exact concrete bytes and complete schema are NOT specified on these pages. No fault of evaluator established; clarify visit allocation and authenticated-prefix binding before treating the page as a standalone exact restart protocol.
