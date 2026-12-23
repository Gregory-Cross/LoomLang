# Review of 0242, calls that match no rule

**Verdict: PASS WITH NITS** for the semantics and every count. **It is not a build plan.** I would build this, with the changes in part 5.

SOURCE is read from a file, INFERENCE is concluded, PROPOSED is advice. S3 key n is `contract["n"]` in `compiler/m2/editions/E3/descriptor.json`.
Evidence: EXPECTED.md (written first), cells.py (own evaluator with shares, cells and a terminal vector), cases.py, check.py, check-output.txt,
build_reference.py, build-output.txt. The delivery's scripts were read, never run.

The reference evaluator builds by hand with OCaml 4.14.1 and a two-function shim. Its captures of the suites b3, b4 and b14 equal the
identities bound in `run.py` byte for byte, so it could serve as the second judge.

## 1. What an implementer must do on an unmatched call

1. Evaluate the arguments left to right, each into its own cell. A stop or failure in one ends the list: no later argument, no quote (ARGS; S3 76).
2. At the quote check each position in order: full cell, live ticket, holder, activation, block, unmarked, its own earlier payment. Then check the
   tickets are distinct, then mark all. This holds at a refused quote too (CALL; S3 78).
3. Quote (1,0). With W = 0: stop line, then `rule-selection` with `unreached`, then one cut line for each open subject, then the projection.
   No head is tried (UNMATCHED 9; S3 78; order confirmed with the reference).
4. Otherwise hold, prepare the stop line, depth test, Commit, send, move the arguments into the callee. A stop at the depth limit or a scheduled
   stop gives no matcher line (S3 94, 114).
5. Try whole heads from rule 0 on every activation, positions from 1, payload depth from 0. Test kind and whole tag before the slot. No
   subpattern demands the empty tuple. A mismatch throws that head's bindings away. Nothing is owned while trying (MATCH; S3 80).
6. After the last head fails, check the whole vector and all empty destinations. Then send the `unmatched` line. Only then move positions 1 to k
   into k terminal cells outside all frames, holder activation 0, with nothing between that can fail (S3 70, 72, 88).
7. The failure is (f, all k arguments in order, duplicates kept), held empty. It has no event, fragment or debit (UNMATCHED 7, 9; S3 86).
8. Leave each frame from the inside out. In a frame drop temporaries, then binders, then parameters, each group last acquired first (S3 88).
9. Skip everything that waits: let binding and body, later fields and operands, enclosing quotes, selection. No cut line on a failure (S3 90).
10. Project from the terminal cells: `failure` with `held: []` and `payload`, no result and no stop. Each access carries `failure_argument`,
    counted from 1. Linked-exact adds the sample as usual (EDITION 116).
11. Release the vector k to 1, then the zero check. If the projection cannot be stored or sent, release the vector k to 1 as cleanup: incomplete.
12. If the `unmatched` line cannot be stored or sent, no owner moves. The sweep releases the parameters and nothing more is printed (S3 72).
13. After a self tail call the vector and the evidence are those of the newest call. The frame's creator is kept for a return only (S3 88, 106).
14. Every line's `meaning_manifest` names the coverage of each ruled definition, and `unmatched-call` if one is not covered (EDITION 126).

## 2. Counts

| Statement of the report | Mine | |
|---|---|---|
| 21 base runs, 18 failures, 3 returns | 21, 18, 3 | OK |
| 95 one work short, 3 one construction short, 92 steps ask no construction | 95, 3, 92 | OK |
| 119 runs | 119, each paired with one record | OK |
| 378 attempts, 280 committed, 98 refused | 378, 280, 98 | OK |
| Grants, paid events, failing definition and vector of each base run | equal for all 21 | OK |
| Paid prefix, spent and left pair, end, sample, order of events and structural lines in all 119 records | equal | OK |
| Largest number of owners 6, largest depth 3; tail-2 and rule cases | 6, 3; equal for each start | OK |
| 40 observations, of which 3 are source only | 40 rows, 38 to 40 are source only | OK |
| 26 inputs match | 25 match in this commit; the report of 0225 matches its SHA-256 on its own dot branch | OK |
| 0225: 80 base cases (79 returns, 1 failure), 217 variants | that report's lines 2, 12 and 16 say so; its cases were not recounted | OK as a citation |

Against the reference (profile b4-pair with rules): 86 of the 119 runs agree in end, vector, paid count, sample and order of lines. The other 33 have
no counterpart there: 11 contain a sum, and 22 (argument and tuple) meet that profile's refusal of a call result as a field. None disagrees.
Page cases of CASES-MATCH: my evaluator agrees with the reference on all 36 that run. Eight fail: G12 G14 G16 G18 G19 G20 G23 G25.

## 3. Faults

**N1. The governing text was not read** (REPORT.md, PROPOSED paragraph and "Logical vs physical"; PROOFS.md section 3; INPUT_BINDINGS.json).
SOURCE: S3 86 and 88 already decide strategy A, with its order of check, line, move, sweep, projection and release. S3 70 and 72 decide the failed
line, S3 106 the jump, S3 126 the discriminating test. `descriptor.json` is not among the inputs. The report offers as its own proposal what is
decided, and leaves open "clear ordering" that is fixed. Repair: bind descriptor.json and replace section 3 by S3 88.

**N2. The order of releases in a frame is not S3's** (PROOFS.md section 2, "Discharge only earlier acquired tokens owned by that collector"; desk.py
`collect` and the `let` case of `ev`). The proof discharges by nesting. Smallest case: `g(w, let m = t in f(m))` where f fails. By nesting m goes first,
then w. S3 88 and the runtime's sweep drop temporaries before binders: w, then m. Both balance, so the claim stands, but a cleanup recording made
from the proof would be wrong. No delivered start shows the difference. Repair: state S3's order.

**N3. The panel cannot test the ownership claim.** Every argument in all 18 failing vectors is a value of the pool, which outlives the run. I planted
the fault "keep no owner, only look at the old parameters": 0 of 21 starts see it, and 0 of the 36 page cases. My starts with a block that the
run made see it. S3 126 (`let w = a.0(p) in f(w,w)`, grant (10,2)) is the start to add.

**N4. "Tests complete heads in written order" is not tested.** Every delivered definition has one rule. Trying the last rule first passes all 21
starts; 8 page cases see it. OBSERVATIONS.md admits this, but the headline does not. CASES-MATCH.md and the reference's b14 starts, which cover
it and hold eight paid failures, are neither used nor named.

**N5.** REPORT.md says no executable ruled-call path was found. That is true of the compiler. The reference evaluator has one, for b4-pair.

No false statement of semantics was found.

### Planted faults seen

| Fault | own 15 | page 36 | delivered 21 |
|---|---:|---:|---:|
| heads before payment | 14 | 10 | 18 |
| a fee for the failure | 13 | 8 | 18 |
| equal arguments kept once | 4 | 0 | 8 |
| the first vector instead of the newest after a jump | 3 | 0 | 2 |
| caller named instead of callee | 13 | 8 | 18 |
| vector borrowed, not owned | 5 | 0 | **0** |
| vector moved before its line is sent | 13 | 8 | 18 |
| subject released before its payload is owned | 1 | 0 | **0** |
| cut line on a failure | 1 | 0 | 2 |
| last rule first | 1 | 8 | **0** |

## 4. The ownership argument, by smallest cases

All were run in cells.py with every single line failing to be sent in turn; the shares balance each time. The reference agrees on every end.

- *Tail call, then failure* (`peel`, `peel-fresh`, `jump-under-binders`). The vector is that of the newest call. The jump takes the new arguments
  into their own cells first, releases inner binders, then rule binders, then the old parameters k to 1, and moves last. So the old
  parameters are gone before the first head is tried, and the failing frame owns only the new vector. In `peel-fresh` the old parameter was
  the only holder of the wrapper; its payload survives through the read that made the new argument. The argument holds.
- *Duplicates* (`same-twice`, `fresh-twice`). Two reads give two tickets on one block. The vector needs both.
- *A field of a subject* (`field-of-subject`). The arm's variable takes its own share before the subject is released. Then the argument no longer
  needs the subject. With the two steps exchanged the payload is dead. If the call is inside the subject, no binder exists yet.
- *Failure in argument 2 while argument 1 is held* (`second-argument`). Argument 1 is never in the vector. The caller's sweep releases it.
- *Nested binders* (`nested-binders`). Released by the sweep, binders before parameters. The moved cells are empty, so nothing is dropped twice.
- *The report cannot be sent.* The failed `unmatched` line leaves the parameters where they are. The failed projection leaves k terminal cells.
  Half of a move cannot occur, since every check comes before the line.
- *Empty parameter list.* It cannot fail. With no position every head matches, an empty rule list is refused at admission, and E3 has no call
  without arguments.
- *Missing premise, harmless here:* the single vector suffices because no handler exists, so a run has at most one failure.

## 5. Would I build after this plan? Yes, with these changes

Read S3 58 to 132 as the plan and this delivery as a check of the semantics. What it leaves out, from the code at this commit:

1. **Rules come first.** `calls.read_e3` and `choices.waiting` refuse every ruled definition. No unmatched call exists before rules are lowered.
2. **A trap in the stop path** (INFERENCE from `a1_project`, NOT RUN). After a paid call `r->stop` is `PAID`. If the vector is moved into
   `r->result` and the code goes to `stop:`, the top prints argument 1 as the program's **result**. If it is not moved, it is the internal fault
   "missing projection owner". `outcome` needs a value FAILED, and `a1_project` a third branch.
3. **The jump forgets the call** (SOURCE a1.h 72, `a1_jump`; reference output). The `unmatched` line names the newest call: its site, its visit, its
   commit, and the activation that made it. After a jump that is the *old* number of the same frame, which `a1_jump` overwrites. `f->call`
   and `f->origin` still name the creator. So `activation` needs an `incoming` producer and the calling activation's number, set at entry and at a jump.
4. **The check against the incoming call has nothing left to compare with.** S3 88 asks for the witnesses of that call, but `a1_close` and
   `a1_jump` drop the argument set before the heads. PROPOSED: drop it after the selection in ruled bodies. No call lies between, so the
   storage bound stays. The author of S3 should confirm.
5. **Where the vector lives.** `loom_a1_projection` is one cell. Make it max(1, largest arity of a ruled definition) cells. `owner` compares with
   `r->result` alone, `a1_release` knows one index `SIZE_MAX`, and `a1_empty`/`a1_full` have one name for it: all need a range.
6. **Limits.** The move takes no new ticket. S3 110 still wants the terminal cells counted, so `nonframe` in `storage` becomes that same number. The
   variables of all rules are cells. `storage`, `subjects`, `tail_calls`, `gone` and `screened` start from one root and need all rule bodies.
   A failing call needs a frame, so at depth 64 the image stops where the reference fails: incomplete, never agreement.
7. **After the projection.** Today `stopped_project` ends the function at once. The failure needs the releases k to 1 after it, in both outcomes.
   One runtime function `a1_end` can do both and keep the printed text short.
8. **Open subjects.** `a1_cut` is called only from `event_step`, so a failure rightly prints none. Its count `r->open` stays above 0 and must not be
   taken for a fault at close.
9. **The `unreached` line** must be sent between the stop line and `a1_cut`, and only for a refused quote.
10. **The manifest** in `context` is a constant for programs without rules and must come from the image.
11. **Evidence size.** `rejected` holds the accesses and discarded bindings of every head. PROPOSED: decide in a first walk that stores nothing, then walk
    again to print. The heads are borrowed and cannot change between.
12. **What the image check must learn.** One new helper: `a1_match` in `STEPS`, and as a first helper at a jump head (now `a1_step`, `a1_open`, `a1_enter`).
    The calls of a body now come from several rule bodies. `calls.verify_body`, `arms.Text`, `a2_export` and `plan_runs.py` need the ruled form.
13. **No judge yet.** The reference has a3a-pair but not a3b-pair. b4-pair gives the lines, but its spelling differs (Hold for FullHold, no
    `argument_origin`, and its refusals).

### Build order

Each step ends in a measured image; "short" means one unit less.

1. *Reference.* Give it a3b-pair with rules, or freeze hand-checked streams before the code. First: mixed/Fail, mixed/CallShort.
2. *Tables and tree.* Rules in `Definition` and `Node`; all analyses of a body take several roots. No image yet. Test: reading the source back,
   with a planted exchange of two rules and of two variables.
3. *Matched only.* A ruled body prints as an analysis without a subject: `b=a1_match(...)`, then one path for each rule and one join cell. Admit only
   definitions with an all-variable head. Tests: G01 to G09, the exchange of two binders (S3 128).
4. *The refused call.* The `unreached` line. Tests: CallShort, G29, and one inside two open subjects.
5. *The terminal cells alone.* Widen to an array with nothing else changed; all earlier images must give equal records.
6. *Failure, ordinary calls.* FAILED, check, line, move, sweep, project, release. Tests in this order: Fail; `same-twice`; S3 126; `two-rules-fail`; G16;
   `second-argument`; one failure each in a field, an operand, an initializer, a subject, an arm.
7. *Output faults.* Storage and send of the `unmatched` line and of the projection (S3 127), with the plant "moved too early".
8. *Jumps in rule bodies.* The `incoming` field. Tests: `peel`, `peel-fresh`, `jump-under-binders`, with the plant "names the creator".
9. *Limits.* Exact and one less ticket, set and position; depth 64; a loop of many turns that ends in a failure.

## 6. Quotes and references

| Report | Page | |
|---|---|---|
| E3 L69, four quotes; L71; L116; L49, L51-55, L65-69, L120-128 | as said | OK |
| UNMATCHED L9, L11, L17-21 | as said | OK |
| MATCH L17, L32-38; ARGS L3-13; LET L5-13; TUPLE L9-15; ANALYSIS L9-27 | on the subject | OK |
| CALL L23; OWNERSHIP L63-70; OUTCOME L9, L34-55; OBSERVATION L29-49 | on the subject | OK |
| calls.py 104-107; choices.py 251-263, 329-355, 382-383; arms.py 138-176, 284-317 | as said | OK |
| a1_records.c 521-522 | the comment is one line, 521 | OK |
| a1.h 27-63, 72-96; a1_runtime.c 982-990; a1_analysis.h 58-64, 118-121 | as said | OK |
| REFERENCE L15, L19-21; QUESTIONS L3, L9-11 | on the subject | OK |
| 0225 REPORT | on branch dot/0225, as said | OK |

## 7. What can be used, and by whom

- The author of the runtime patch can use the 21 starts as cheap semantic tests, after step 6, together with cases.py and the page cases.
- Its hedges are honest, and the delivered part is worth having: an independent count of prices and ends that is right in all 119 runs.
- Do not take the unwinding order from it, and do not quote it as evidence that the vector must own its arguments.

NOT RUN: any image or the runtime (it needs Windows), E3 record bytes, scheduled stops, the depth limit, the primitive operand in a reference.

**Ideas (PROPOSED).** Lower rules as an analysis without a subject: the marks for arms and joins and most of their checks then serve both. Ask of
every panel on ownership whether one value in it dies with its last owner. Build the reference on Linux as here: seconds, and it answers questions.

**Lesson.** A test whose values all live in the pool cannot see a missing owner. Plant "borrow instead of own" first.
