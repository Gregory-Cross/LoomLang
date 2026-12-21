# DOT-0123 · Checker priority

**Verdict: PASS for this bounded author model check.** The two formulations agree with the advance expectations on all **48** direct records, including the first code, named facts, and location or admitted bindings. The five-bit cube gives **16 duplicate → 8 bad count → 4 reserved binder → 2 unknown head → 1 missing entry → 1 admit**. The count at the later declaration wins over a reserved earlier binder whether the entry exists or is missing. **The OCaml checker, Reader, driver, and evaluator were not run.**

## Premise and source

**SOURCE.** At LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`, `compiler/CHECKER.md:3–5,9–16` separates the already validated entry word and the supplied `Reader.program` carrier from the check that follows. `compiler/src/reader.mli:1–22` specifies the record fields used here. The synthetic records have their original ASCII/LF bytes, an EOF position, definition and expression spans, and all word spans. No Reader result is required or claimed.

| Stage | What advances left to right inside that stage | Operative source |
|---|---|---|
| 0. Globals | Declaration order. At each name, reserved before duplicate; a duplicate uses the original index in its facts and the later name as anchor. | `CHECKER.md:11`; `checker.ml:94–105,112–122` |
| 1. Parameter counts | Every declaration must have exactly one parameter before **any** binder spelling is checked. | `CHECKER.md:12`; `checker.ml:124–133` |
| 2. Binders | Declaration order; reserved before collision. The global table is already complete, so later names count. | `CHECKER.md:12`; `checker.ml:134–148` |
| 3. Bodies | Declaration order, then expression preorder: existence and role, then applicable arity, then children left to right. A bare known nonlocal is wrong-role, not unbound. | `CHECKER.md:13,16`; `checker.ml:170–222,231–234` |
| 4. Entry | After all bodies pass: a reserved selector is wrong-role, an ordinary absent selector is missing. | `CHECKER.md:14`; `checker.ml:224–244` |

**SOURCE.** `checker.ml:64–88` provides the public code and ordered fact names (the JSON uses named string-valued facts). `checker.ml:94–96,170–174` anchors a source refusal at the responsible word's start. `CHECKER.md:20–37` and `checker.mli:36–44` distinguish three locations: no expression path (`None`, JSON `null`); the body root (`Some []`, JSON `[]`); or the invocation argument (no source position, definition, or path). Offsets are zero-based bytes; lines and columns in these direct ASCII/LF records are one-based. `CHECKER.md:39–45` and `checker.mli:3–16,47–58` separate admission from evaluation. This work concerns the finite behavior of that first-order unary profile, not a new Loom sort or theory.

## Five-bit cube

**INFERENCE.** The baseline is the exact byte sequence `def main[x]=tuple[]\ndef spare[y]=y\n`. The edits are D=1 (second name `main`), C=2 (second parameter list empty), B=4 (first binder `tuple`), H=8 (first body `absent[x]`), and E=16 (entry word `missing`). The second body stays `y` when its parameter is removed. H does not rename its `x` when B is on. Neither of those hidden child/body questions is a reached refusal under the corresponding earlier failure. The renderer regenerates spans for each edited source.

In the table, `d:p@byte/line/column` is the responsible definition/path/word start; `-` means absent path and `[]` means the root. Booleans B and H in the offset expression are 0 or 1. All masks are decimal.

| Winner | Masks | Anchor and facts |
|---|---|---|
| `check.duplicate_global` | 1,3,5,7,9,11,13,15,17,19,21,23,25,27,29,31 (16) | `1:-@(24+4B+2H)/2/5`; `name=main, first_index=0, second_index=1` |
| `check.unsupported_definition_arity` | 2,6,10,14,18,22,26,30 (8) | `1:-@(24+4B+2H)/2/5`; `name=spare, actual=0` |
| `check.reserved_binder` | 4,12,20,28 (4) | `0:-@9/1/10`; `name=tuple, definition_index=0` |
| `resolve.unknown_call` | 8,24 (2) | `0:[]@12/1/13`; `name=absent` |
| `invoke.entry_missing` | 16 (1) | Entry argument only; `name=missing` |
| Admitted | 0 (1) | Entry index 0; d0 empty tuple; d1 local slot 0 |

**INFERENCE · smallest distinguishing pair in this cube.** In both masks 6 and 22, the source has `def main[tuple]=tuple[]` and `def spare[]=y`. The later count refusal is always at `1:-@28/2/5`; the earlier competing binder is at `0:-@9/1/10`. Only the entry changes from `main` (6) to `missing` (22). Removing just C exposes the binder in 4/20; removing just B leaves the count at `1:-@24/2/5` in 2/18. In another pair, 8/24 fixes the unknown body head while toggling entry. Compare 24 (`0:[]@12/1/13`) with 16 (`Entry_argument`) to see exactly which source location is lost if selection moves earlier.

A separate desk calculation cross-checked the class counts and the edited source in mask 31: the original definition-name anchor was 24, moving to byte 30 after the longer binder (+4) and body (+2). The second `main` wins at line 2, column 5, with original index 0 and duplicate index 1. It also reproduced the C09/C11 offsets and paths below. This is an author cross-check, not an independent acceptance review.

## Additional contrasts

**INFERENCE.** The 16 rows below are small direct records. The paired rows distinguish causes or positions, rather than merely changing fixture names. Full spellings, facts, spans and paths are serialized in `PRIORITY.json`; actual modeled outcomes are in `RESULTS.json`.

| Rows | Competing causes / control | First effect or binding |
|---|---|---|
| C01 | A binder equals a later global, before its use can be treated as local. | Binder collision `0:-@9/1/10`, global index 1. |
| C02 / C08 | Call a later global vs use that global bare. | C02 admits call target 1, argument local slot 0; C08 is wrong role (`definition` required `local`) at `0:[]@12/1/13`. |
| C03 | Self-call is admitted, not followed. | Call target 0, argument local slot 0; no call runs. |
| C04 / C05 | Unknown head with unbound child vs known variadic head with same child. | Unknown at `0:[]@12/1/13` vs unbound at `0:[0]@18/1/19`. |
| C06 / C07 | Forward named head takes two children, the first unbound; remove only the second. | Named arity (`later`, expected 1, actual 2) at `0:[]@12/1/13` vs unbound at `0:[0]@18/1/19`. |
| C09 / C10 / C11 | Two bad inner-tuple siblings; swap them, then repair the original left one instead. | Unbound then unknown at the same `0:[1,0]@26/1/27`; the repair exposes the right unknown head at `0:[1,1]@28/1/29`. |
| C12 | Original matching declaration is not index 0. | Duplicate at `2:-@33/3/5`, `first_index=1, second_index=2`. |
| C13 | An earlier duplicate, then a later reserved global. | Duplicate at `1:-@18/2/5`; declaring all reserved names higher priority across the pass would give the wrong answer. |
| C14 / C15 / C16 | Wrong-role entry alone; then a later bad body with missing or wrong-role entry. | C14 is entry-only wrong role (`tuple`, constructor). C15 and C16 give the same unknown head at `1:[]@27/2/14`. |

After resolution the modeled consumer uses only table indices and ordered paths. It fetches entry 0 in the three admitted rows and directly fetches target 1 in C02 and target 0 in C03. It performs no spelling-to-name lookup and does not run or recursively follow the calls. This is the bounded consequence of keeping the `Call` index in `checker.ml:161–165,186–192`; it makes no claim about the uninspected runtime.

## Two formulations and discriminator results

**INFERENCE.** The pass-ranked formulation assigns candidates a key `(pass, declaration index, path, local rule order)`. Lexicographic child-index paths put a prefix before its descendants and the lower unequal child index first. It collects sibling subtrees in reverse in the implementation and selects the minimum key, so a coincidentally left-first loop cannot supply its priority. Descendants collected below a bad head are hypothetical obligations of the rank model, not visited nodes of the operational checker. The operational formulation uses its own role tests and a first-insertion globals table, stages the passes, and visits a head before putting its children on a first-error stack. It stops at the first refusal and never collects alternatives. The two models share only the supplied records and result shape, not role tables, scheduling, resolver code, or diagnostic constructors. A byte-slice validator separately checks the explicit positions and LF edits without parsing the language.

| Counterfactual model only | Changed cube masks | Changed contrast rows | Result |
|---|---|---|---|
| Interleave each count with its binder check | 6, 14, 22, 30 | None | Later count becomes earlier reserved binder at `0:-@9/1/10` (4/48). |
| Select entry after headers but before bodies | 24 | C15, C16 | Unknown head becomes missing/wrong-role entry (3/48). |
| Select entry just after globals | 18, 20, 22, 24, 26, 28, 30 | C15, C16 | Four count, two binder, and one body winner in the cube are replaced by missing entry; the two additional body winners change as above (9/48). |

The counterfactuals move one phase boundary at a time, without changing roles or accepting new syntax. The measured results are 48 matches to the predictions in each model, 144 variant checks, 297 word-span validations, and 131 expression nodes in total. The largest input has 6 expressions and 8 nodes including its program and definition records. No case cap was reached.

## Public fixture coverage

**SOURCE.** The pinned JSONL has 82 rows. The data audit read 80 explicit source rows and two generated-metadata rows, with 14 expected admissions and 68 expected refusals. `PUBLIC_COVERAGE.json` indexes the saved winning anchors and maps 20 priority rows to specific masked or conditional causes. These are declarations in a fixture, not observations from a replay.

| Standing | Examples from `compiler/fixtures/checker/cases.jsonl` by line |
|---|---|
| Existing competition | #56 duplicate d2 vs reserved d3; #57 duplicate d1 vs unbound at earlier body; #58 later reserved global vs earlier bad count; #59 later bad count vs earlier reserved binder **and** missing entry; #64 later reserved binder vs earlier unknown head; #65 earlier reserved binder vs later collision. |
| Existing body priority | #51–52 known wrong-role heads before bad children; #55 earlier body before wrong-role entry; #66 earlier bad declaration body at `[1]` vs later bad root and missing entry; #67 left subtree `[0,1]` before right sibling head; #68 unknown head vs unbound child; #69 primitive arity vs unknown child; #70 named arity vs unknown first child and unbound second child. |
| Existing role and resolved-index controls | #10 bare global/root; #21 forward target 1; #22 self target 0; #62 future global binder collision, index 1; #73 forward wrong arity at root with valid children. |
| Novel exact controls in these rows, not new rules | Full controlled cube; masks 6/22 hold a **zero** count and reserved binder fixed while only entry changes (row #59 already has the priority with arity 2 and a missing entry); C04/C05 head replacement at root; C06/C07 forward arity vs first unbound child; C09–C11 reverse and repair direct siblings of an inner tuple; C12 a nonzero original duplicate index; C15/C16 the same later unknown head under both invalid entry classes. |
| Indeterminate or NOT RUN | #17 invocation fuel, #74 width beyond this node bound, #77–79 reader newline handling, #80 the planted label (its stored ordinary expectation alone does not establish a mutation run), #81–82 the generated deep executions. None of the 82 fixture records was replayed. |

**PROPOSED.** Keep 6/22 and C09/C10/C11 together if these records are carried forward: the paired controls isolate the priority boundary and re-anchor after the edit, rather than duplicating single-cause tests. Keep an explicitly separate admission check for an entry index and fixed call targets. No role-rule change is proposed.

## Limits and files

- The only technical inputs are the five sealed public blobs in `INPUT_BINDINGS.json`. The toolchain used, exact commands, and observed UTC times are in `RUNBOOK.md` and the logs. The prediction log predates the model run; the three pre-check hashes are repeated unchanged in the model log.
- Native OCaml, reader grammar and encoding, resource/host-fault behavior, evaluator termination, driver conformance, and public-suite execution: **NOT RUN**. The model corpus does not exhaust all role/arity combinations, other sorts or theories, all line endings, arbitrary source or arbitrary depth. It neither changes the checker nor establishes installation, owner acceptance, or closure.
- `PRIORITY.json` is the normalized test carrier plus predictions. `RESULTS.json` has both complete per-row modeled observations and all variant deltas; `PUBLIC_COVERAGE.json` has the separate fixture census. `OUTPUT_BINDINGS.json` binds the delivery's files.
