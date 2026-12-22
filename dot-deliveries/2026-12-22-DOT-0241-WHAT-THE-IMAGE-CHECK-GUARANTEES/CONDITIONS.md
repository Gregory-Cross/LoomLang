# Condition ledger: source and standing

**SOURCE (all locations at INPUT_BINDINGS pin).** CI = compiler/m2/machine/check_image.py, C = compiler/m2/machine/calls.py, A = compiler/m2/machine/arms.py, AE = compiler/m2/machine/a1_emit.py, R = compiler/m2/machine/record_units.py, F = compiler/m2/development/a1_frames.py, H = compiler/m2/runtime/a1.h, AN = compiler/m2/runtime/a1_analysis.h, CA = compiler/m2/runtime/a1_case.h, E = compiler/m2/editions/E3/EDITION.md. Conditions are grouped by function/check family; no execution of these programs. REF denotes a proof premise, not an additional file.

## Object, imported authority, data

| SOURCE | Condition or data | Use in proof (INFERENCE) |
|---|---|---|
| CI 1, 13–19 | G2 is a static comparison entry; production assembly reader explicitly required; imports for plan reading, decoding, comparison and edition | The selection of image, correct interpretation of reader result, checked-byte bindings and equality predicates need their own evidence. These imported implementations are **unsealed** here. |
| CI 319–337 | Arguments are plan path, plan SHA, fresh working directory, receipt; read plan, obtain edition, decode, compare labels, frames, bound, then A1 assembly from checked build output and source-derived sites | Scope is the offered artifact and plan, not a general source compiler proof. The plan and input assembly are not in the selected bundle. The assembly-to-image correspondence is an explicit premise of CI's source comment (96–106), not derived here. |
| CI 340–349 | stack/source-set attached; GateError result retained, other Exception → INCOMPLETE, status MATCH only gives 0 | Successful comparison has completed its applicable local checks. No inference from a mere file existence, a diagnostic, or a content hash. |
| CI 310–316 | Content hash deliberately excludes content and decoder_invocation; canonical digest over kept object | Receipt identity, distinct from independent theorem/evidence of semantic correspondence. |
| R 1–5,80–113 | Provider backs a unit, outer presence checked, caller interprets values; fields/layout/kinds in static table | Do not infer targets or correctness from count-completeness. R 31–68 lists backed limits (including assembler/decoder lines and frame-associated metadata); no proof here that imported traversal has exactly the intended read contract. |
| C 1328–1381,1415–1424 | Emitter checks source/profile, lower, verify_order, form, storage, print_check, generates wrapper conditionally, export and source digests | Source-to-lowered-to-printed-C obligations are separate from G2. Need checked successful invocation on the same program and edition; function presence alone is insufficient. |
| E 3,9,11–15,75 | Draft proposals, fixed edition/profile descriptor plus complete document check and no entry on grounds | Applicable source-plan domain is narrower than all E3. Rule-selection/unmatched in E 69 not established by G2's helper inventory; distinct admission and execution standing. |

## Label, frame and interfunction inventory

| SOURCE | Condition | Proof part / limit (INFERENCE) |
|---|---|---|
| CI 24–33 | owned inventory nonempty dict; named nonfunction labels planned; every planned name present | Reconcile symbol inventories at object ownership boundary; needs decoder's complete function/data classification and plan correctness. |
| CI 36,44–70 | per-owned decoded frame below imported PROBE_BOUNDARY; A1 named program frames agree and generated frame inventory in manifest; development fill checked, production fill absent and zero | Per-function decoded size, not peak stack. Imported probe constant not supplied; no numerical proof of it. |
| CI 76–93 | generated-name spans, start labels and call edge membership; call list per caller in address order; imported stack_bound agrees with manifest B | Interfunction ordinary-call inventory and conditional bound; code/address order is not dynamic execution order. Spans/relative addresses and target identity must already be valid. |
| CI 299–307 | unique compared reserve row; B + S_fill + imported STACK_MARGIN ≤ R; A1 only | Logical arithmetic reserve check, not stack commitment measurement. Margin and depth require independent evidence. |
| AE 23–24; C 739–749,751–796; F 7–17,118–126,463–479 | provisional generated-depth limit 64; C computes logical local-capacity chains at most DEPTH frames; F paper/development harness describes stack and reserve cases | Distinct logical ownership tables vs physical stack calculation (different weights). F has intended positive comparisons; not a run by this assessor. CI imports actual stack_bound from unsealed module; its algorithm and runtime depth enforcement remain premises. |

## Function graph and assessed role/site projection

| SOURCE | Condition | Proof part / limit (INFERENCE) |
|---|---|---|
| CI 96–109,267–292 | Body after successful entry, call-site plan derived from source; sections identified by known function labels and end-procedure delimiter; generated function has text; manifest jump membership agrees | Match named assembly unit and abstract plan. Require supported compiler output shape, exact function spans and matching source/site map; independent selection external. |
| CI 289–292 | Static call target names in assembly compared with reader control-edge targets in code order, then checked_sites | Links call inventory to decoded artifact under reader premise, not a dynamic trace nor all arguments. |
| CI 112–125 | Convert relevant instructions and labels to indexed body; every interpreted jump target exists within function body | Defined local graph for ordinary normalized input; unique labels and faithful instruction normalization are imported/external premises. |
| CI 127–143 | Normalize harmless landing transitions; recognize stipulated helper-answer convention and distinguish yes/no successors | Appropriate normal compiler output/calling convention; return value semantics of helper itself separate. |
| CI 145–160,175–179 | Locate body head after expected successful entry sequence; optional initial frame clearing; permitted first body helper | Establish entry vs body boundary for a jumping function, not proof that every instruction's basic effect is correct. |
| CI 163–170 | Abstract site component follows supported known-value conventions; forget an unestablished value | Assume faithful calling convention and semantics on normalized generated instruction forms. This is not an independent general instruction interpreter. |
| CI 180–193,215–221 | worklist visits finite states, treats both conditional continuations, refuses reaching end without return; head permission checked | Conservative graph traversal and local head condition. Conditional edges may represent infeasible execution choices; no exact feasibility claim. |
| CI 195–215 | frame-clearing position, tracked transfer payment, planned site, target/landing relation, and recorded call pair; recognized step ordering checked relative to pending tail transfer | Local constraints on traversed abstract states, not complete plan path relation. Every recognized ordinary generated call contributes its pair. Transfer and payment inventories concern sites, not occurrence multiplicities. Entry bookkeeping is the check's actual state, not a separate proof of runtime per-path frame lifetime. |
| CI 222–224 | Equal sorted call-pair and paid/transfer site inventories | Global union equality; does not establish sequence language equality or every site executed on every path. |
| CI 225–246 | Build restricted graph for cycle check, treating expected body reentry, normal pre-entry clearing and cleanup separately | Necessary structural control-flow check for ordinary generated code. Not proof of runtime loop progress or complete termination. |
| CI 247–264 | Reverse/reachable summaries of cleanup section; cyclic cleanup cannot have other calls; a path to an ending required | Cleanup structural envelope. Existence of graph end is neither inevitability of end nor complete ownership/physical count proof. |

## Conditional semantic layers required in addition to G2

| SOURCE | Local rule / requirement | Role in desired theorem |
|---|---|---|
| C 434–444,446–454; A 137–176; E 15,71 | Positive matching call arity; self tail only through whole-result carriers; binder path leaving order | Classify paid ordinary call vs self-tail. Exact source-to-graph correspondence must already hold. |
| C 465–509,517–575,583–610,617–675 | Lower opens, evaluates children, sends, releases; abstract live cells and open call/subject stack; closing and body state; lexical releases; step/destination conditions; fully completed scope | Source-level inductive invariant of cells, argument sets and result. This verification is not repeated by image-site comparison in CI. |
| A 191–210,213–251,256–269,284–317; C 678–731 | Analysis branches restore parted state with one result; binders scoped; all nonjump branches join with the same result slot; tail branch releases binders and formals, no normal branch join | Branch relation and symbolic ownership shape, independent of physical identity. |
| C 921–988,1030–1063,1066–1124,1127–1177 | Reparse printed C roles and instruction sequence, exact transfer positions, ordinary invoke, distinct wrapper entry, fixed cleanup | Strong source/C format check; still need justified semantics of actual compiled C and linkage. |
| H 26–48,50–82,131–171,193–248,270–301 | Declarations of block and owning tickets, activation (creator and call independent of replacement), image node/site tables, run state, helper signatures | Interface parameters are not proved correct values by declaration or G2 alone. Runtime core implementations unsealed. |
| AN 106–165; CA 1–19,37–47 | Enter/select structural line timing and ordered ownership; let extension before move; valid branch selection and preserved owner on line failure | Sample of actual helper semantics within bound headers, conditional on upstream validator/owners/runtime/backing. Full runtime semantics not established. |
| E 25–26,29,38–43,49–55,65–71,75,116–126 | Argument/payment rules, case/analysis/result/failure and host stops, observer and line contracts | Semantic correctness and records require these rules over the actual helper execution; agreement in role/site names cannot discharge them. |
