# DOT-0105 — Read, Name, and exact body instruction order

**Verdict: bounded author checks passed.** The pinned tree route derives ordered operand positions in Name, checks operand liveness in `verify_order`, and fixes the exact acquisition/release list separately in Form. A release swap preserves valid lifetimes but fails Form's instruction equality. All three public input digests matched. The independent desk model matched its pre-run predictions on 29 fixtures (at most five sites) and all 120 three-site schedules. No repository code, compiler, native image, or reference evaluator was run. No open item is closed by this packet.

## Boundary and source reading

**SOURCE.** Public pin: `928720a550f0a51cc93b88a417163b16562f5a94`. Abbreviations below: **E** = `compiler/m2/machine/a1_emit.py`; **O** = `compiler/m2/OPEN-ITEM.md`; **A** = `compiler/m2/frozen/A1/batch-A/starts/AG01.json`. The raw bindings and commands are in `INPUT_BINDINGS.json` and `COMMANDS.md`.

**Premises.** Start at `read` after valid input decoding and the profile gate, with the ordinary single-definition tree route already selected (E 250–266). We assume these earlier gates for the anchor; for synthetic changes we supply the program to the modeled boundary and do not assert that an altered enclosing start would pass those gates. We did not open imports or test dispatch. All fixtures are JSON-shaped objects, not a survey of arbitrary schema/type errors. No lookup of captures, operation tariff, runtime ownership cleanup, or sizing analysis is needed. The emitter's Name resolution is not O 18–22's run-time “name” reservation/publication.

| Boundary | SOURCE at the pin | Result or first obligation |
|---|---|---|
| `identifier`, `check_names` | E 99–107 | Identifier strings match `[A-Za-z_][A-Za-z_0-9-]*`. `entry` is barred as a written site or formal. A formal cannot also be a site; these checks don't reserve the same spelling as the definition name (P05). |
| `read` | E 109–136 | Validate entry and the one-definition/one-formal shape; check names, nonempty/count condition, and all written site identifiers and shallow forms. Then use LIFO `pending`, append written children in operand order, and therefore inspect the **right** child first. Check reached membership/uniqueness, primitive arity/op, leaf shape, and connectivity; only then validate the formal identifier and return the qualified binder. |
| `resolve` (Name) | E 138–160 | For each entered node push its return frame, and for a primitive push children in reverse written order; LIFO therefore visits the **left** first. Check the local against the qualified binder; for a literal call `identifier`. Allocate the next 1-based site number on return, keeping original `(left,right)` in the numbered row. Name's return is `(entry, binder, ordered rows)`. |
| `price` | E 162–174, 267–271, 358–360 | Check primitive or leaf arity, every cited operand is earlier and used once, and exactly `len(order)-1` are used. The return value is the list of 1-based row numbers whose operations are absent from the supplied row set, including `[]` when none. That return is **not** a refusal and does not stop lower/verify/Form in this call sequence; `missing` is later returned in the metadata. Nothing here computes amounts or asserts that a missing row can run. |
| `lower` | E 176–181 | Iterate the numbered rows; acquire each result, then release the row's operands in reverse operand order. Leaves have no releases. |
| `verify_order` | E 183–195 | Check all row roles (arity, distinct lower indices) first. From an empty live set, reject any release of a nonlive site or acquisition with any nonlive operand; then require the final set to be the singleton root number. It is a liveness check, not an instruction-list comparison. |
| `form` | E 197–208 | First require ordinary `count == len(order)+1` and its stated positive bound. Then require **`code == lower(order)`** exactly. Independently consume the last two numbered rows from an operand stack for a primitive, in their given order; check leaf tags/payload presence; finish with the singleton root row on that stack. Form's operand stack is over rows, not a LIFO simulation of release instructions on the live set. |

**SOURCE.** E 266–275 calls `resolve(read(d))`, selects row availability, calls `price`, calls `lower`, calls `verify_order`, sets `n=len(order)+1`, and calls `form(order,code,n)`, in that order. With `a1-add-pair` at A, the set contains `local,literal,sub,add`. The local row selection is `local,literal` for `b2-pair`, `b3-pair`, `b4-pair`, `b8-pair`, plus `sub` for `b13-pair`, plus `add` for `a1-add-pair`; other labels clear the set at E 270. This is a description of local row selection, not verification of admission for any alternative profile. H01 shows `[3]` from `price` with only leaf rows supplied directly. H04 shows a real predicate refusal at `Price child` on bad direct numbered roles.

## Positive controls: order and identity

**INFERENCE / checked author model.** `Read visits` below are after the written-site prepass. Name numbers at exit, not on first visit. `args` give operand positions, not an unordered pair of live cells. P00's literal row names `v1`; its local points to resolved `d0.p0`; the root is `add(1,2)`. P03's numbered rows are `L=local`, `M=literal v0`, `I=sub(1,2)`, `R=literal v1`, `S=sub(3,4)`. Full rows, stack snapshots before/after each pop and push, and all liveness sets are in `ORDER.json`.

| Case | Written site insertion order | Read visits | Name first visits | Postorder, i.e. site-to-number map | Ordered primitive args | Count |
|---|---|---|---|---|---|---:|
| P00 AG01 | `n0,n1,n2` | `n0,n2,n1` | `n0,n1,n2` | `n1→1 n2→2 n0→3` | root `(1,2)` | 4 |
| P01 reorder declarations | `n2,n1,n0` | `n0,n2,n1` | `n0,n1,n2` | `n1→1 n2→2 n0→3` | root `(1,2)` | 4 |
| P02 site rename | `n0,x-left,n2` | `n0,n2,x-left` | `n0,x-left,n2` | `x-left→1 n2→2 n0→3` | root `(1,2)` | 4 |
| P03 nested Sub | `R,S,M,I,L` | `S,R,I,M,L` | `S,I,L,M,R` | `L→1 M→2 I→3 R→4 S→5` | `I(1,2) S(3,4)` | 6 |
| P04 swap inner operands | `R,S,M,I,L` | `S,R,I,L,M` | `S,I,M,L,R` | `M→1 L→2 I→3 R→4 S→5` | `I(1,2) S(3,4)` | 6 |
| P05 definition named `entry` | `n0,n1,n2` | `n0,n2,n1` | `n0,n1,n2` | `n1→1 n2→2 n0→3` | root `(1,2)` | 4 |

For P00, stack notation is bottom to top, `+` = Name enter frame, `^` = Name return frame. The entries below are states **after** that pop and any consequent push; both start from the listed root alone. `Read` pushes `[n1,n2]`; Name pushes `[n0^,n2+,n1+]`. Neither reverses the operand vector in the numbered result.

| Step | Read stack from `[n0]` | Name stack from `[n0+]` | Assigned |
|---:|---|---|---|
| 1 | `[n1,n2]` | `[n0^,n2+,n1+]` | |
| 2 | `[n1]` | `[n0^,n2+,n1^]` | |
| 3 | `[]` | `[n0^,n2+]` | `n1→1` |
| 4 | complete | `[n0^,n2^]` | |
| 5 | complete | `[n0^]` | `n2→2` |
| 6 | complete | `[]` | `n0→3` |

Here `Aᵢ` is “acquire row i,” `Rᵢ` is “release row i.” From the empty set, the full numbered body live set immediately **after** each step is:

| Step | P00/P01/P02/P05 action → live set | P03/P04 action → live set |
|---:|---|---|
| 0 | `{}` | `{}` |
| 1 | `A1 → {1}` | `A1 → {1}` |
| 2 | `A2 → {1,2}` | `A2 → {1,2}` |
| 3 | `A3 → {1,2,3}` | `A3 → {1,2,3}` |
| 4 | `R2 → {1,3}` | `R2 → {1,3}` |
| 5 | `R1 → {3}` | `R1 → {3}` |
| 6 | complete | `A4 → {3,4}` |
| 7 | complete | `A5 → {3,4,5}` |
| 8 | complete | `R4 → {3,5}` |
| 9 | complete | `R3 → {5}` |

Form's row stack is `[1]`, `[1,2]`, `[3]` on the three-site controls; the nested controls append `[3,4]`, `[5]`. The live trace covers body instructions only, not any entry cell, projection, or unwind. The count is exactly the ordinary boundary argument above.

P01 has the same named numbered rows and code as P00, despite prepass insertion order differing. This is a valid-graph control, not a statement about diagnostic priority on malformed declaration lists. P02 matches after the bijection `n1↦x-left` (all else fixed) is applied to P00's written names: raw labels differ. P05 independently confirms that `entry` as definition name gives `entry.p0` as binder. P03 and P04 deliberately have no identity rename: they exchange two **positions**, keeping all site labels and payloads fixed. Their numbered live **sets**, not just counts, agree, yet in the illustrative natural-sort model with natural carrier and truncated Sub, P03 yields `(7⊖2)⊖3=2`, P04 `(2⊖7)⊖3=0`. This gives a separating ordered result in that small arithmetic model of the operations; it is not a reference run, a claim about meter outcomes, or a theory/equivalence result for Loom. AG01's analogous illustrative carrier calculation is `2+3=5`.

## First refusals

**INFERENCE / checked author model.** Positions here are annotations derived from the fixtures; the source predicates use the quoted diagnostic strings, not these added site fields. Each first block below is a single fixture edit at the stated boundary. For a rename the declaration and its references are transported together; R05/R06 can also leave a site unreachable as a consequence of the one edge edit, but the repeated-edge test is first.

| ID | Isolated change | First predicate (phase, place, E line) | Earlier structural precondition that matters |
|---|---|---|---|
| R01 | Rename `n1` consistently to `entry` | `Read reserved site` (Read, `entry`, 104) | Valid entry, one definition and formal; no traversal yet. |
| R02 | Rename formal to `entry` | `Read reserved formal` (Read, `entry`, 106) | No reserved site; formal-vector count is one. |
| R03 | Rename formal to site `n1` | `Read formal equals site` (Read, `n1`, 107) | Formal and site pass reserved-spelling checks. |
| R04 | Right edge names `absent` | `Read child` (Read, `absent`, 126) | Prepass and root arity pass; right edge is popped first. |
| R05 | Both edges name `n1` | `Read child` (Read, `n1`, 126) | Root has two operand positions; first occurrence of `n1` passes. |
| R06 | Right edge back to `n0` | `Read child` (Read, `n0`, 126) | Root is already reached before either child is processed. |
| R07 | Add valid but disconnected `n3` | `Read disconnected` (Read, root `n0`, 135) | All three reached nodes pass membership, uniqueness and shape; spare passes site prepass. |
| R08 | Left local names `d0.zz` | `Name leaf` (Name, `n1`, 154) | Read has already accepted the two-field string leaf and entire tree. |
| R09 | Replace right leaf with a zero-operand primitive | `Read arity` (Read, `n2`, 130–131) | The `prim` tag and list pass shallow form; the root has two slots. |
| R10 | Right literal names `1bad` | `Read identifier` (Name, `n2`, 100 via 154) | Read checks only that the payload is a string; the left Name leaf passes first. |
| R11 | Rename site `n2` to `9bad` | `Read identifier` (Read, `9bad`, 100 via 119) | Name-collision and count guards pass; fail while scanning site declarations. |
| R12 | Rename formal to `1bad` | `Read identifier` (Read, `1bad`, 100 via 136) | The graph has already passed reach/shape/connectivity; earlier checks only reservedness and collision. |
| R13 | Make left local payload a number | `Read leaf` (Read, `n1`, 134) | Shallow form passes because the payload type is checked on reaching the leaf; the right leaf has already passed. |
| R14 | Replace right tag by `other` | `Read form` (Read, `n2`, 120) | Valid declaration identifier; rejects in prepass before any root traversal. |
| R15 | Empty formal vector | `Read parameter` (Read, `d0`, 114) | The sole definition matches the valid entry. |

**Two simultaneous faults, with each component covered by a single-fault control:**

| ID | Both faults | Pinned traversal's first refusal | First refusal if just that traversal is reversed |
|---|---|---|---|
| D01 | R13 left non-string local and R09 right bad arity | Read right first: `Read arity` at `n2` | Read left first: `Read leaf` at `n1` |
| D02 | R08 left wrong local and R10 right bad literal identifier | Whole Read passes; Name left first: `Name leaf` at `n1` | Still passes Read; Name right first: `Read identifier` at `n2` |

**Direct helper controls** (not a fresh path through Read; model constructs the helper's argument). E 144/147 are delimited redundancy for this source route: the R04/R05 versions are refused at E 126 before Name receives them. Do not infer that every helper ground has a reachable source witness.

| ID | Argument and earlier preconditions | First verdict |
|---|---|---|
| H01 | Valid ordered rows from the anchor; only `local,literal` declared available | Returns `[3]`; no refusal, E 171–174. |
| H02 | Pass R04's graph directly to `resolve`, with a supplied qualified binder and valid left leaf | `Name child` at `absent`, E 144. |
| H03 | Pass R05's graph directly to `resolve`, with the first `n1` already accepted | `Name repeated or cyclic occurrence` on the second `n1`, E 147. |
| H04 | Supply valid leaves, root operands `(1,1)` directly; first operand number is earlier and used | `Price child` at `n0` on the second operand, E 169. |
| H05 | Keep row order and swap root's numbers to `(2,1)`; `price`/`verify_order` pass and code is canonical for those supplied rows; ordinary count 4 | `Form operands` at `n0`, E 203: row stack tail `(1,2)` is not `(2,1)`. |
| H06 | Valid rows and canonical code; count 3 instead of 4 | `Form cells`, E 198; instruction equality has not been reached. |

## All 120 schedules of the fixed three-site order

**INFERENCE / checked author model.** Enumerate every permutation of **distinct** `A1,A2,A3,R1,R2` once. Here site 3 is the sole result, both leaves come before it in the fixed resolved row list, and site roles are valid. The candidate action schedule, not the source or fixed row order, is what is permuted. The ordinary count stays 4. These are direct sequence comparisons; only the canonical schedule is produced by `lower(order)` for the fixed rows.

| Predicate | Pass | Refusal or failure |
|---|---:|---|
| Operand-live only (weak): `1,2` live at `A3`; releases are set discards, including no-op if too early | 16 | 104 miss an operand. This weak condition deliberately doesn't validate releases. |
| Full lifetime: acquisitions find all operands, releases are live, final live `{3}` | 4 | 116 fail. |
| `verify_order`, with initial row roles fixed valid | 4 | 64 first at `Lower misplaced release` (32 each `R1`,`R2`); 52 first at `Lower last use` (`A3`); none first at `Lower result`. |
| `form` exact instruction condition (E 199) | 1 | 119 at `Form instructions`; the one survivor also passes the remaining Form stack checks with ordinary count. |

Desk derivation independent of the simulator: with valid lifetimes, both acquisitions precede `A3`, and each release must be after `A3`. The two independent swaps yield `2!×2!=4` live schedules, which are precisely the four `verify_order` survivors on this domain. If releases of not-yet-acquired sites are ignored, zero, one, or two releases can occur before their own acquisitions: respectively 4, 6, and 6 placements. The position oracle finds the earliest time a release precedes its acquire or `A3` lacks either operand; the serial checker matched that oracle and the complete trace on all 120. Firm bounds do not turn this into a correctness proof for arbitrary action lists or trees.

| `A3` position (24 schedules each) | Weak pass | Verify pass | First `A3` last use | First `R1` misplaced | First `R2` misplaced |
|---:|---:|---:|---:|---:|---:|
| 1 | 0 | 0 | 24 | 0 | 0 |
| 2 | 0 | 0 | 12 | 6 | 6 |
| 3 | 4 | 4 | 4 | 8 | 8 |
| 4 | 6 | 0 | 6 | 9 | 9 |
| 5 | 6 | 0 | 6 | 9 | 9 |

| Witness | Candidate list | First liveness outcome | First exact instruction divergence |
|---|---|---|---|
| Canonical | `A1 A2 A3 R2 R1` | Pass, final `{3}` | None; Form stack also passes. |
| Swapped releases | `A1 A2 A3 R1 R2` | Pass, final `{3}` | Step 4, expected `R2`, actual `R1`. |
| Swapped leaf acquisitions | `A2 A1 A3 R2 R1` | Pass, final `{3}` | Step 1, expected `A1`, actual `A2`. |
| Premature release before last use | `A1 R1 A2 A3 R2` | Step 4, `Lower last use`; `1` was legitimately released at step 2 but is absent at `A3`. | Step 2, expected `A2`, actual `R1`. |
| Release before acquisition | `R1 A1 A2 A3 R2` | Step 1, `Lower misplaced release`; weak operand-only check nevertheless passes. | Step 1, expected `A1`, actual `R1`. |

The two failure columns are measured independently for the census, even if the staged route would stop before Form. The swapped-release case is minimal in this unary-definition fragment: at least two child releases are needed, and one binary primitive with two leaves supplies them. Identical final holdings, identical live counts, and even valid per-operand lifetimes do not suffice to recover a unique exact schedule.

## Evidence standing and next discriminator

**SOURCE.** O 14–16 and 98–100 record PARTIAL exits. O 62–64 distinguishes earlier thin printed-release evidence from the later check; O 128–136 says a later Print check caught changed text and reports its limits, and O 172–176 distinguishes printed order, recorded order, and credit. O 152–154 keeps named limits including spelling/parameter cases and profile bounds. O 51–54 and 128–136 describe historical F5/cleanup disposition; O 51–52, 134 and 157–158 keep the still-narrow label/discarded-name evidence explicit. Those are documentary statements, not reruns here. This packet compares the pre-Print list, not the emitted lines, runtime actions, recordings, or any historical measurement.

**NOT RUN.** Admission of mutated outer starts; imports/dispatch; independent release check on returned bytes; native/code generation, author/reviewer runtime replay, and historical selections/captures. The opposite traversals are analysis controls only; neither is proposed as current code. No resource cap reached. One extra conclusion is deliberately **not** drawn: a local refusal string says nothing about whether a caller-facing claim with different observer or meter conditions agrees.

**PROPOSED.** If revisiting the source check, first retain just the live-but-swapped release and the two-fault Read/Name controls in a future independent verifier. Keep operand-role validation, lifetime validation, exact instruction validation, and printed-line validation as separate outcomes. Ask an independent reviewer to derive the 120 verdicts and inspect the returned bytes without this checker. A second permitted `code` list for the same fixed rows/count, or an earlier source predicate that shadows either simultaneous-fault probe, would change this reading. Reviewer assignment, routing, and installation remain separate decisions.
