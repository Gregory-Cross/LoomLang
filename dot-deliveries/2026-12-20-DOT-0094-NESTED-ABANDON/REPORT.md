# Card 0094: two argument sets in one activation

**Verdict: SEALED for the portable witness only.** The source model agrees with an independent suffix oracle in **170/170** cases, separates all four planted mistakes, and passes **4/4** capacity controls. **INFERENCE:** W=5 is a conditional NC1 witness, not a measured or frozen two-set stop. **NOT RUN:** NC1 (both grants), a compiler/recorder, or a generated-image review. The open item stays open.

## Inputs and scope

**SOURCE.** The public inputs are at LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`. The card and authorization seals were checked read-only on acer1 before work. All four public files matched both the pinned local blobs and the raw blobs from the isolated public clone. See the separate bindings and `REPLAY.log`. No private evidence or other compiler files were used. All model results below are author evidence.

**SOURCE.** `compiler/m2/OPEN-ITEM.md:126,160,176` lists NC1 in K2, describes the two-open-set stop as unrecorded and unfrozen, and points to W=5 as a possible way to see it. It does not give the normal generated caller or a W=5 recording. Historical diagnostic recordings are not compiled agreement or cleanup credit.

## Exact fixture and conditional site trace

**SOURCE.** The one-line public `compiler/m2/frozen/A1/addenda/POP4/starts/NC1.json` has `grant={C:0,W:6}`, profile `b3-pair`, descriptors `K0/H0`, no external interruption, admitted `h0 -> v0=2`, entry `d0`, and selection `["d2","n0",2]`. `d0.n0` is the call to `d1` with ordered argument sites `d0.n1,d0.n2`; each is a call to `d2` on its own `d0.p0` local (`d0.n3,d0.n4` respectively). `d2.n0` is the local `d2.p0`; `d1.n0` is the local `d1.p0`.

**SOURCE.** The original is byte-identical to the pinned file (`cmp`); the delivery-only candidate is the same 746 bytes except ASCII 6 → 5 at zero-based byte 294. Both retain the final LF. The structural diff is the single replacement `/grant/W: 6 -> 5`. C, selection, descriptors, sites and all other fields are unchanged.

| File | SHA-256 |
| --- | --- |
| `NC1.original.json` | `8625f6fb148b30af3d59d5203ffc36fb36b30baaf316cbc725d1c8f9b0160eca` |
| `NC1.W5.candidate.json` | `c023d270208daea7fe0becbd16663769da1fa137b759f0a0b2e0421fff8aac07` |

**SOURCE.** In `compiler/m2/runtime/a1_runtime.c`, `a1_step` increments a site visit, sets request to `{1,0}`, checks CALL arguments, and tests `spent.w+1` for nonprimitive events (487–527). The CALL check sets the argument tickets' assigned flags before the funds check (227–249); that is not call payment or callee entry. The root ENTRY sets the frame number, a paid CALL increments the activation counter, and commit increments the prefix and debits the request (317–324, 370–376, 561–590). `a1_receive` and `a1_return` themselves do not debit (251–278); there is only one ENTRY node in a valid image (616–626). An ordinary WORK result does not commit, sets `r->stop`, can publish a stop record, and returns false (561–599, 610–615). Commit prefix and count of published records need not be equal after the stop.

**INFERENCE, conditional prediction.** Assume the admitted, unplanted NC1 image has sufficient table and position capacity, normal record transport, and generated code that opens each caller set before visiting that call's written arguments in order, steps each of these events once, normally closes the checked set on the successful call path before the callee body's events, and abandons the stopping caller on the false edge without first closing the unpaid call. The supplied C establishes the per-step price and effect, not that particular generated call sequence. In this prediction all paid steps cost (1,0):

| Step | Site (visit) and frame | W=5 predicted | W=6 predicted |
| --- | --- | --- | --- |
| 1 | root ENTRY, assigns `d0` activation 1 | pays; spent 1 | same |
| 2 | `d0.n3` (1), caller 1, after opening `n0` and `n1` | pays; spent 2 | same |
| 3 | `d0.n1` (1), CALL in caller 1 | pays; spent 3; activation 2 becomes available | same |
| 4 | `d2.n0` (1), entered callee 2 | pays; spent 4; returns into outer position 1 | same |
| 5 | `d0.n4` (1), caller 1, after opening `n2` | pays; spent 5 | same |
| 6 | `d0.n2` (1), CALL in caller 1 | WORK, deficit 1; no paid CALL, no activation 3 or second `d2` visit | pays; spent 6; activation 3 becomes available |
| 7 | `d2.n0` (2), entered callee 3 | not reached | WORK, deficit 1, with no local commit |
| later | `d0.n0` CALL and `d1.n0` | not reached as paid call or entered body | same |

**INFERENCE.** Opening `d0.n0` does not pay it. At the W=5 refusal, the pending sets would belong to **one caller** (1), not to a caller plus a new callee. W=6 may also pass through the two-open shape while filling the right argument, but the predicted stop is later; the successful right set would by then be closed. The unchanged selection has no paid second `d2.n0` event under either trace. Do not infer any historical sample bytes.

**NOT RUN.** We did not bind an emitted NC1 image, inspect the generated `a1_root`/definition call or cleanup branches, run either start, change recorder selections, or obtain observations from either observer. Needed to elevate the prediction: verify the actual admitted image and generated open/step/close/abandon edges, and record the two states below without installing or overwriting the original row. A different order, earlier refusal or pre-abandon close would invalidate the W=5 stack prediction without disproving the local loop result.

## Independent local argument and model

**SOURCE.** `compiler/m2/runtime/a1.h:20–26,31–52,94–97` distinguishes a producer `(site,visit,ordinal)` from a set descriptor `(number,site,offset)`. Arity comes from the node at the site, not from the descriptor itself. `a1_runtime.c:159–199`: open checks position space first and table space second, reserves exactly the node's arity, and zeros the new producer slots. Pop removes the last descriptor, restores used to its saved offset and clears all three descriptor fields; it **does not** write the producer array. Normal close ignores its activation argument and pops once under its caller contract; the `A1_PLANT_A432` arm is excluded. Abandon keeps popping only while the last descriptor belongs to the target activation. Its cleanup flag does not change this pop's writes.

**INFERENCE, local proof.** In a consistent state the live descriptors occupy indices `0..depth-1`; each saved offset is the sum of preceding arities, and used is the sum of all live arities. Let `cut = 1 + last index with a non-target activation`, or 0 if none. While depth exceeds cut, the last descriptor matches, so one pop restores exactly the arity sum of the shorter prefix and clears the vacated descriptor. At cut, the stack is empty or topped by a foreign activation, so no further pop is legal. All earlier descriptors and all producer slots stay as they were. This is a suffix argument, not a filter over all equal activation numbers. Distinct descriptor slots and position slots are checked separately.

**SOURCE, model run.** `check_0094.py` translates only the four unplanted routines (open, pop, normal close, abandon), then compares its final state to a nonmutating last-foreign-index oracle, including all descriptor and producer slots; intermediate pops are checked too. The model assumes in-bounds, initially consistent state and the stated caller contract. In `MODEL-WITNESS.json` numeric site tags are synthetic; the right-stop trace feeds producer triples by hand and does **not** derive them by running an evaluator. Notation below is `activation:site/arity@offset`; stacks are bottom to top. A reported `slot <- 0` means the descriptor triple alone becomes `(0,0,0)`.

| Step | Acting activation, site, arity | Depth / used | Active sets | Descriptor vacated |
| --- | --- | --- | --- | --- |
| open outer | 1, n0, 2 | 1 / 2 | 1:n0/2@0 | none |
| open left | 1, n1, 1 | 2 / 3 | 1:n0/2@0; 1:n1/1@2 | none |
| supply left input producer | 1, n1, 1 | 2 / 3 | same | none |
| supply left CALL producer to outer | 1, n1, 1 | 2 / 3 | same | none |
| normal close left | 2 in illustrative callee prologue, n1, 1 | 1 / 2 | 1:n0/2@0 | descriptor 1, previously 1:n1/1@2 |
| open right after the left return | 1, n2, 1 | 2 / 3 | 1:n0/2@0; 1:n2/1@2 | none |
| pre-abandon after conditional refusal | 1, n2, 1 | 2 / 3 | same | none |
| abandon pop right | 1, n2, 1 | 1 / 2 | 1:n0/2@0 | descriptor 1, previously 1:n2/1@2 |
| abandon pop outer | 1, n0, 2 | 0 / 0 | empty | descriptor 0, previously 1:n0/2@0 |
| post-abandon | 1, n2, 1 | 0 / 0 | empty | no further pop |

**SOURCE, model controls.** In the illustrative close, descriptor 1 is cleared and position 2 still holds the left operand producer until the next open reuses and zeros that position. Position 1 of the outer set is still unset at the conditional cut; the call that would fill it was not paid. Each cleanup pop leaves the full physical producer array unchanged. Exact numeric tag lists and before/after slots are in `MODEL-WITNESS.json`.

| Older-foreign run (synthetic, not NC1) | Acting activation, site, arity | Depth / used | Active sets | Descriptor vacated |
| --- | --- | --- | --- | --- |
| retain older set as base | 1, foreign, 1 | 1 / 1 | 1:foreign/1@0 | none |
| open outer | 2, n0, 2 | 2 / 3 | 1:foreign/1@0; 2:n0/2@1 | none |
| open left, then supply two producers | 2, n1, 1 | 3 / 4 | 1:foreign/1@0; 2:n0/2@1; 2:n1/1@3 | none |
| normal close left | 3 in illustrative callee prologue, n1, 1 | 2 / 3 | 1:foreign/1@0; 2:n0/2@1 | descriptor 2, previously 2:n1/1@3 |
| open right and reach cut shape | 2, n2, 1 | 3 / 4 | 1:foreign/1@0; 2:n0/2@1; 2:n2/1@3 | none |
| abandon pop right | 2, n2, 1 | 2 / 3 | 1:foreign/1@0; 2:n0/2@1 | descriptor 2, previously 2:n2/1@3 |
| abandon pop outer; stop | 2, n0, 2 | 1 / 1 | 1:foreign/1@0 | descriptor 1, previously 2:n0/2@1 |

**INFERENCE.** The older set is preserved by **this** abandon; the model does not assume that it could never be popped by its own activation's later cleanup. No inference about cells, ticket releases or actual native memory is made by clearing a descriptor.

## Bounded checks, predictions and actual results

**INFERENCE, prior derivation.** Sizes should be `2*(1+4+16+64)=170`; for each of two target numbers and each depth 0–3, use all words over `(1,1),(1,2),(2,1),(2,2)` for (activation, arity). Construct cumulative offsets without calling the implementation under test. These are abstract states, not a generated history population: e.g. the target can be buried below a foreign top, and arbitrary owner sequences are permitted. A fresh target with no descriptors is included. Expect mutation counts 40, 72, 84 and 54 below: respectively the predicates “matching suffix ≥2,” “a target deeper than a foreign frame,” “nonempty matching suffix,” and “a popped set has arity 2.” The maximum table has 3 descriptors and 6 positions; the total number of model arm runs in the census is 850 (170 healthy plus 680 planted). No search was cut short.

**SOURCE, observed portable run.** `STACK-PAIRS.jsonl` lists all 170 rows; replay verifies all machine-readable fixtures exactly. Each row is keyed by its ordered history and target. `MODEL-WITNESS.json` retains both versions of each first separator. The first under depth/lexicographic/target order is shown; these are minima **inside the stated domain**.

| Model variant | Cases separated / 170 | Smallest separator, target 1 | Correct vs planted |
| --- | ---: | --- | --- |
| single pop | 40 | `[(1,1),(1,1)]` | (depth,used) (0,0) vs (1,1); first descriptor incorrectly stays live |
| pop through foreign to deeper target | 72 | `[(1,1),(2,1)]` | (2,2) vs (0,0); foreign top and deeper target incorrectly cleared |
| leave descriptor uncleared | 84 | `[(1,1)]` | both (0,0); descriptor 0 must be zero, not (1,1,0) |
| restore used by decrementing 1 | 54 | `[(1,2)]` | (0,0) vs (0,1); clearing the descriptor alone is not enough |

| Open control | Before | New arity | Required and observed |
| --- | --- | ---: | --- |
| exact remaining | depth=1 of 2, used=1 of 3 | 2 | accepts; depth=2 used=3, exact new slice zeroed |
| width alone | depth=1 of 2, used=1 of 2 | 2 | `argument set width`, arrays and counters unchanged |
| full table alone | depth=1 of 1, used=1 of 3 | 2 | `argument set table`, arrays and counters unchanged |
| both | depth=1 of 1, used=1 of 2 | 2 | width refusal wins, arrays and counters unchanged |

**SOURCE, internal author cross-check.** The coordinating Dot independently recalculated the census and each predicted mutation count using the last-foreign boundary, and independently performed the single-byte splice and digest on the pinned NC1. Both agree. This is separate from independent project review. No live code, installed checker, exhaustive real call schedules or native suite ran.

## Two future observations (proposal, not a measurement)

**PROPOSED.** Bind both observations to the *same* W=5 candidate bytes, image, run and observer; anchor the cause/site/visit and commit prefix to the failed `d0.n2` CALL, not to a later cleanup callback.

1. **Immediately after the WORK stop, before caller cleanup or a close:** expect stopping activation 1, call `d0.n2` visit 1, spent (5,0), deficit (1,0), prefix 5, depth 2 and used 3; set descriptors in order (1,n0,0), (1,n2,2), arities (2,1). Record live producer positions separately; under this trace they identify the first returned call, the as-yet-unfilled second outer argument, and the right input local. Confirm the second `d2.n0` body has not been entered by this stop. Do not treat ticket assignment or the number of published stop records as proof of a callee entering.
2. **Immediately after `a1_abandon` for that same frame, before unrelated cleanup or state reuse:** expect depth 0, used 0, both vacated descriptor triples all zero, and the same three producer slots as before in **physical** storage, now inactive. If a synthetic foreign frame is separately tested, its descriptor and old used prefix remain instead. Observing only active depth could miss descriptor 0 not clearing; observing stale producer bytes is not a failure.

**PROPOSED.** A reviewer can reconstruct the expected pair from the pinned input and constants without running the author's scripts, then check produced records when such a recording is authorized. No selector, frozen row, manifest contract, compiler file, or verdict on M2 changes here.
