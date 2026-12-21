# DOT-0106: A-1 projection ticket and cleanup

**PARTIAL, abstract author evidence.** The successful move transfers the same ticket to the projection cell and sets its activation to zero. An ordinary or stop-path result release retires that ticket and advances its generation. A9 releases too early; A11 omits the release, leaving a ticket for the outer backstop without a generation advance. The two statements about what follows projection are **conditional**: the four allowed files declare and call `a1_project` but do not define it. No projector verdict, native run, captured line, production-input reachability for a direct-helper state, installation, acceptance or item closure is established here.

## Premises and exact source rules

**SOURCE.** All four allowlisted files matched their public pin and supplied SHA-256s. Source locations below are relative to `compiler/m2/`. Only the one-definition, no-call, no-let emitted tail, unplanted/A9/A11, is in scope. Other runtime plant macros are off. No inference about key reservation, argument sets, call lowering, sizing, or unlisted files is used. The similarly named `a1_close` at `runtime/a1_runtime.c:184–196` is not the run close and is outside this slice.

**SOURCE.** A cell has block identity, slot and generation; the ticket contains block, holder, activation, ordinal, visit, generation, assigned and producer site (`runtime/a1.h:13–24`). Pool holds start at one (`runtime/a1_runtime.c:63–79`). Entry takes the first activation number, and a paid commit installs a cell/ticket and retains one block reference (`319–324,331–339`). Local explicitly obtains the block from the binder's checked owner (`519–523`), so two live tickets for the same block do not require two equal-valued blocks. These are implementation identities, not an equality rule for carrier elements of Loom's natural sort or for any theory/model of it.

| Boundary | Exact effect in the source slice |
|---|---|
| Validate owner | In order: cell nonempty at C:99, ticket index in range at C:100, ticket live at C:102, generation at C:103, holder and then activation at C:107, block identity at C:108. On a mismatch the runtime records the named fault and stops checking. Holder mismatch short-circuits activation inside the pair. |
| Move into projection | C:150–157: validate the source first. With `A1_DEVELOPMENT=1` check that the destination is empty; with `=0` there is **no such evaluation** (`a1.h:7–11`). Copy the cell, retain its slot/generation, make the ticket name the result cell with activation zero, and clear the source. No reference increment, decrement, or retirement. |
| Ordinary root and result releases | Emitter:320 releases frame position 0 **after** a successful move; a move or root-release failure returns `M1_INVALID` before projection. Emitter:324 selects the projection cell using `SIZE_MAX`. C:134–148 rejects an empty ordinary release; otherwise it validates ownership, zeroes the cell, resets the ticket except for incremented generation, and drops one block reference. |
| False projection with a stop signal | At Emitter:322 a false result enters `stop` only if `transport_stop` or `resource` is set. A preexisting runtime fault makes `stop` return invalid at Emitter:325. Otherwise Emitter:326 attempts frame cells in descending index order; Emitter:328 then uses result **cleanup** and returns incomplete on success. C:134 makes empty cleanup a successful no-op without looking up a ticket. Cleanup of a nonempty cell still checks ownership and can return invalid. |
| False projection without a stop signal | Emitter:322 returns invalid directly. No generated cleanup loop is taken on that edge. C:719–734 still performs the wrapper and run close; the return does not by itself supply a diagnostic. Emitter:329's bare-stop projection is a separate arm, not selected here. |
| Wrapper and close | C:721–727: an existing runtime fault wins over resource/transport, otherwise transport/resource can turn the outcome into incomplete and set why. Other injection macros are not active in this model. C:83–93: count live `ticket.box` entries, call `live_walk(n)`, then drop each remaining ticket block in slot order and clear only its box. No owner check, holder or cell clear, or generation advance on this pass. Then drop pool holds. The holder labels at this boundary are shadows, not live frame objects. |

The result's zero is selected by **cell identity** in the owner check, not by value or slot number: `c==r->result?0:f->number` (C:107). On the ordinary root path the activation number is already 1. A result ticket still tagged 1 could point at the correct cell and block and nevertheless fail ownership, as M16 shows at release. A generation change is a retirement effect; the move does not refresh a stale generation.

**Boundary premise.** Emitter:322/329 give the control branches, and `a1.h:124` gives a declaration. There is no projector definition in the four files. A test supplies a true/false projector response and flags and assumes this opaque call leaves the modeled ownership, prior runtime fault, current site and paid prefix unchanged. Statements below about release after projection and why are under that premise. In particular a false/quiet A9 response is a test input, not a measured or derived empty-result diagnostic. A true A11 response alone would not establish that the unknown projector preserves the result.

## Smallest separating states

**INFERENCE.** Just before the final move, the minimum state has two occupied frame cells and an empty result. Below, a cell is `(block,slot,gen)`; a ticket is shown as `slot: holder/activation/gen -> block`. Entry ticket 0 and the final-expression ticket 1 both have visit 1, ordinals 1 and 2, with producer sites `d0.entry` and `d0.n0` respectively. Slots are fixture names, not a capacity claim. The projection preserves ordinals/visits as well as generations. See P01 and P02 for each before/after predicate.

| Point (successful projection assumed) | Frame and result cells | Live tickets; retired generations where relevant | Distinct pooled blocks P01 | Shared pooled block P02 |
|---|---|---|---|---|
| Start | root `R,0,0`; source `B,1,0` or `R,1,0`; result empty | 0: root/1/0; 1: source/1/0 | R=2, B=2 | R=3 |
| Move returns true | root unchanged; source empty; result `B,1,0` or `R,1,0` | 0: root/1/0; 1: result/0/0 | R=2, B=2 | R=3 |
| Ordinary root release | both frame cells empty; result unchanged | slot 0 retired, gen 1; 1: result/0/0 | R=1, B=2 | R=2 |
| Supplied true projection | unchanged in this model | unchanged | R=1, B=2 | R=2 |
| Ordinary result release | all cells empty | both retired, gen 1 | R=1, B=1 | R=1 |
| Outer close | no live tickets for walk/backstop | generations stay 1 and 1 | R=0, B=0 after pool close | R=0 after pool close |

P03/P04 replace the true response by a false transport/resource response. At `stop`, both frame cells are already empty; their cleanup is inert. The **still-live** result is retired at Emitter:328, not by the outer backstop. Contrast P05: an earlier paid-step transport stop reaches the frame loop before transfer, so it releases source then root; the empty result cleanup is now inert. Equal final counts do not show which of these occurred.

### A9 and A11

**SOURCE.** Emitter:21–23,45–53 names the two U7 hooks at paid prefix 4; Emitter:257 only admits these named plants in development (production admits `OB1p`, outside scope). The actual source emission is at 321–324. U7's fields and its Boolean payload are from `a1.h:78–84`; its source site is the current resolved site, normally set at C:499–501. Mode-0 A9/A11 rows below are expressly counterfactual helper interpretations, not builds the emitter admits.

- **A9 (M12).** After the move and root release, the added ordinary result release succeeds: with the prefix-four fixture, moved slot 3 goes from generation 0 to 1 and its distinct, nonpool block goes from one reference to zero. `drop-result` is true **before** projection; it observes successful early retirement, not a refusal. The next call now sees an empty result under the premise. If it returns false without stop flags, the tail returns `M1_INVALID`; the diagnostic is unknown in general and null in this supplied quiet-decline fixture. The earliest source change is the added release at 321, and the modeled refusal is at the call boundary at 322.
- **A11 (M11).** After the supplied true projection with the result preserved, `keep-result` is true and no ordinary result release follows. At root return, slot 3 still has holder/result, activation 0, generation 0, and one reference. Root returns `M1_DONE` in this fixture. Outer close calls `live_walk(1)` and drops slot 3, clearing its box but not advancing generation or clearing the cell. The observation is at 323; the omission is at 324. The expected healthy terminal condition (no backstop owners) is violated, not a guard inside the plant. No external cleanup verdict or output bytes are inferred from that Boolean.
- P06 is the prefix-four unplanted comparison. It retires slot 3 through the ordinary result release after projection; the walk is zero. A11 versus P06 therefore separates result-release evidence from the nominal returned status.

## Executed transition matrix

**INFERENCE, checked as author evidence.** One finite data-model run per row per selector. Statuses below are function return labels, not exit codes or captured lines. D = done, I = invalid, X = incomplete. A walk value is the argument to the modeled C:87 call *before* the backstop; shell, recorder and consumer interpretations are not tested. Values in pairs are mode 0 / mode 1. The first edge is the source predicate unless marked supplied. `TICKETS.json` records all ordered predicates, named source locations and before/after states, including cases where a later release fails after a supplied projector response.

| Fixture | First unsuccessful edge, or distinguishing observation | Status | Walk |
|---|---|---|---|
| P01 distinct return | Move then ordinary root and result retirement | D / D | 0 / 0 |
| P02 shared return | Two holders (different slots) for the exact same block; R: 3→3→2→1→0 | D / D | 0 / 0 |
| P03 transport stop | Supplied false transport; frame no-ops, ordinary root already released, result cleanup | X / X | 0 / 0 |
| P04 resource stop | Supplied false resource; same release path with shared block | X / X | 0 / 0 |
| P05 before move stop | Supplied earlier transport stop; release source then root, empty result no-op | X / X | 0 / 0 |
| P06 prefix-four control | Ordinary result release drops the fresh block's last reference | D / D | 0 / 0 |
| M01 empty source | Move owner, C:99; empty read source | I / I | 2 / 2 |
| M02 index outside ticket table | Move owner, C:100; slot out of range | I / I | 2 / 2 |
| M03 retired slot | Move owner, C:102; same generation is insufficient | I / I | 1 / 1 |
| M04 stale generation | Move owner, C:103 | I / I | 2 / 2 |
| M05 wrong holder | Move owner, C:107; holder predicate false | I / I | 2 / 2 |
| M06 wrong activation | Move owner, C:107; holder matches, activation false | I / I | 2 / 2 |
| M07 unequal block | Move owner, C:108, after matching slot/gen/holder pair | I / I | 2 / 2 |
| M08 source left live | No source guard fails on this ordinary continuation; desk ownership predicate fails at move | D / D | 0 / 0 |
| M09 source left live, stop | Supplied false transport first; then source cleanup at C:107 fails and wins in wrapper | I / I | 1 / 1 |
| M10 duplicate ordinary result release | First release succeeds; repeat on empty result fails C:134 | I / I | 0 / 0 |
| M11 A11 omission | No source fault; skipped normal release is visible as the remaining slot 3 at close | D / D | 1 / 1 |
| M12 A9 early drop | True hook; supplied false with no flags at Emitter:322 | I / I | 0 / 0 |
| M13 filled result, direct-helper | Mode 0: no move guard or late ordinary failure; backstop slot 2. Mode 1: move C:154 fails, backstop slots 0,1,2 | D / I | 1 / 3 |
| M14 filled result + stale generation | C:103 is first in both; move destination guard not reached in mode 1 | I / I | 3 / 3 |
| M15 bad root activation | Move succeeds, **root** ordinary release fails C:107; project not reached | I / I | 2 / 2 |
| M16 bad result activation | Move succeeds, supplied projection true, **result** ordinary release fails C:107 | I / I | 1 / 1 |
| M17 shared block + wrong holder | Move owner fails C:107 despite equal block | I / I | 2 / 2 |
| M18 stale generation + wrong holder | C:103 before C:107 in both; no holder/activation test then | I / I | 2 / 2 |
| M19 wrong result gen on stop | Supplied false transport; live result cleanup fails C:103 and wins in wrapper | I / I | 1 / 1 |
| M20 quiet false projection | Supplied false without flags, no generated stop; backstop slot 1 | I / I | 1 / 1 |

**INFERENCE.** M13 is not a production-input claim. The source generates a zero-initialized projection cell (Emitter:280–281) and has one move in the selected, fresh single-definition tail. The direct-helper control instead supplies a valid preexisting third ticket in that cell. With the guard off, transferring slot 1 makes it possible to validate and release the *new* result, yet leaves the displaced slot 2 with no corresponding cell. With the guard on, no transfer takes place and ordinary root release is short-circuited. M16 is a separate late-release fault, not a downstream effect attributed to M13. M14 shows source validity takes precedence even when the destination condition would also fail in development.

**INFERENCE.** P01 and M05 can have identical total references, live-ticket count and generation vector before the move while only one has a valid ownership map. More strongly, P01 and M08 have the same modeled final status, why, walked count, releases and final reference totals. They differ in the source cell after the move and before root return. A final projection line, even if supplied or captured unchanged, does not reconstruct that private history. The U7 plant predicates are not that history either.

## Standing, replay and what would improve the evidence

**SOURCE.** `OPEN-ITEM.md:42–54` describes the earlier lack of E2 recordings and cites historical probes. Its A-1b section reports E2 closed by two frozen rows and GROW_PROJECTION_1 at 128–136, qualifies release-order evidence at 169–176, and says the diagnostic recorded images do not earn agreement or cleanup credit. Those are historical statements in the allowed summary; the cited recordings, controls, helper implementations and comparator are opaque, **NOT RUN** here. This packet does not reopen or close any item, qualify an installation, or run a binary.

**Executed.** Predictions and their input were sealed at 19:10:48 UTC. Final logged run: **52/52** preregistered rows and **30/30** cross-comparisons, 6 positive and 20 mutation definitions across the two settings, 527 steps, maximum 15 of 16. The separate data audit passed 39 pinned-source anchors and all 527 adjacent state pairs; it checked 29 holder-only transfers, 48 retirements, 58 backstop drops, 92 pool drops and 52 walk arguments. These are abstract event tallies, not native measurements. No search cap reached. Exact commands, versions, memory/time bounds and UTC are in `COMMANDS.md`, `CHECK.log`, `AUDIT.log` and `PREDICTIONS-SEALED.txt`.

**PROPOSED.** Independent review should derive the shared-block path and M13/M16 by hand from the pinned assignments, then read the returned ledger snapshots without running the author scripts. For the next authorized observation, bind the projection result/flags and a pre-close owner census to the same sealed run. The smallest counterexample to the proposed evidence sufficiency is P01/M08: equal totals plus an unchanged public result cannot rule out a surviving source handle. Require separate evidence for the move's consumption and for result release, rather than an extra conclusion from the final count alone. No source, fixture, or external access change is proposed for this card.
