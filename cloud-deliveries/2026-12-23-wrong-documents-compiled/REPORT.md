# Every kind of wrong document, tried on compiled programs of all three editions

Commit under test: main f2d9b048. Run by an agent that built neither side, on Linux with gcc 13.3 and the stand-ins of `shim/`. It is evidence for a review and grants no acceptance.

## Verdict

- **With the three patches no gap is left that this method finds (SOURCE).** The evaluator refuses 14,626 of 15,107 documents for both observers, and the compiled way refuses each of them, too. A second set of 21,300 documents, made without any rule in mind, shows none either.
- **Main without the patches runs or reports 194 of the 15,107 (SOURCE).** All belong to edition 1 and to known kinds: D1, D2, D3, D4 and D6. No new kind was found. D5 is already repaired on main. In editions 2 and 3 nothing gets through.
- **In the other direction F1 and F2 are confirmed**, and three limits of the compiler have no line in `OPEN-ITEM.md` or a wrong one (N1 to N3 below).
- **The catalogue: PASS WITH NITS.** All its expectations hold. But its documents find none of the gaps, since they hardly touch editions 1 and 2. 134 more documents are in `patches/catalogue-additions.patch`.
- **The standing test finds all of this at once**: on main it fails and names D1 to D4, D6, F1 and F2; with the patches it passes. It takes about a minute.

## Still open

- **For the owner, N1.** In editions 1 and 2 the evaluator runs a start whose labels `canonical` and `hash` are not K0 and H0. The writer makes an offer for it, and then every image refuses it. Is this a limit of the compiler, or should the evaluator want the two labels in all editions? A start of edition 2 with K1 and H1 stands in `reference/ocaml/a3b-program-starts.json` (number 16), so the evaluator does this on purpose. `patches/N1-labels-and-limits.patch` takes the first way.
- **For the owner: the gate.** `integration/p2_receive_e3.py:25` still says that no image can do a scheduled stop, rules or a shared operand. Images on main do all three with records equal to the evaluator's. The gate withholds these right programs. No patch is made, since the gate may be meant to wait for a measurement.
- The patches need an independent review. Nothing ran on Windows or with the pinned compiler: NOT RUN. So the standing test's time there isn't known.
- NOT RUN for lack of the pinned toolchain or an argument: `a1_release.c`, `a1_offer.py`, `a1_shapes.py`, `a2_record.py`, the frozen rows of `a1_compare.py`, and the twins of `a1_rules.py` and `a1_analysis.py`.

## The gaps

Each has its smallest document and its right sister in `smallest/`. Paths are under `compiler/m2`, lines are those of main.

| | What happens on main | Documents | Cause | Repair, PROPOSED |
|---|---|---|---|---|
| D1 | Edition 1: a string with an escape is taken, also by the image | 81 | `machine/a1_emit.py:118`, `integration/child.c:120` | `E1-rest.patch` |
| D2 | Edition 1: `-0` is taken as 0 | 22 | `machine/a1_emit.py:118`. The image refuses it | the same |
| D3 | Edition 1: an unknown member in the program or in a definition | 87 | `machine/calls.py:148, 157`, and `read` in `a1_emit.py` | the same |
| D4 | Edition 1, one definition alone: `"parameters":"p"` is taken as a list | 3 of S23 | `machine/a1_emit.py:192` | the same |
| D6 | A reading in b2-pair, b3-pair or an unknown profile, with a definition that has not one parameter: a report, where the evaluator refuses | 3 | `machine/calls.py:430` | the same |
| F1 | Edition 3: an arm in a definition without parameters. The program doesn't start | 5 shapes | `runtime/a1_analysis.h:179` | `F1-arm-in-cell-0.patch` |
| F2 | Edition 3: a case of the pool with the number 2^64 - 1 stops the run | 3 | `runtime/a1_runtime.c:479` | `F2-largest-case-number.patch` |
| N1 | Editions 1 and 2: other labels than K0 and H0 are refused, by the image only | 2 for each start | `runtime/a1_runtime.c:1900` | `N1-labels-and-limits.patch`, after the owner's decision |
| N2 | b2-pair, b3-pair: a definition without parameters that nothing calls is refused. `OPEN-ITEM.md` says that the evaluator refuses it, too. It doesn't | 1 for each start | `machine/calls.py`, "Read zero arity" | the line in `OPEN-ITEM.md`, in the same patch |
| N3 | b2-pair, b3-pair: a tuple or a case site is refused. The evaluator gives a report | 2 for each start | `machine/calls.py`, "Read form" | a line, in the same patch |

`E1-rest.patch` is the older edition 1 patch, fitted to main, without its hunk in `a1_runtime.c`. That hunk refused two arguments under a reading. No offer can show such a fault, and the writer now refuses the program. INFERENCE: with the hunk the test `a1_release.c` would fail, since it fills the offer itself and has such a call.

The other limits that rare programs met are named ones: plain names in editions 1 and 2, non-empty declarations in edition 1, rules that may not match, case numbers from 2^64 on, 64 frames, and the longest record.

## Which station holds which rule

`RULES-HELD.md` has the table: 92 rules, each edition, each station. SOURCE, with the patches:

- **Everything that an offer can show is held by the image**, in all editions. An offer made by hand, past the writer and the gate, gets nothing through that the evaluator refuses. On main the one exception is D1: 63 offers with an escape. 380 faults of the offer's own frame and three last members are also refused as they should be, and the right ones run.
- **Faults of the program can't be shown by an offer**, since it has no program. In edition 1 the writer alone holds these rules (S21 to S27, G08, G22 to G35). In editions 2 and 3 the gate's resolver holds them, too.
- **Does it matter?** INFERENCE: not for offers. For edition 1 it means that a gap in the writer is a gap in the whole way, and all five kinds D1 to D4 and D6 were such.
- **The gate alone** refuses every wrong document of editions 2 and 3, or says how many grounds it has.
- The writer of edition 1 leaves most of the outer members to the image. That is safe, and the image is built for nothing.

**Reasons.** Where both refuse: 11,634 for the same reason; 21 for another one, all of them documents with two faults or with an ambiguous word; **2,971 times the writer breaks off with a Python error (KeyError, TypeError) instead of a refusal.** No program comes out, but the words help nobody. This is so in all editions. PROPOSED: a check of the outer members in `a1_emit.prepare`, not in `start`, for the reason in `HARNESSES.md`.

## What was run

| Part | Documents | With the patches | Main |
|---|---|---|---|
| Rules: 16 right starts, 8 profiles, a document for each way to break each rule | 15,107 | 14,626 both refuse, 436 answer alike, 45 only the compiler refuses (named limits, N1 to N3), **0 only the evaluator refuses** | **194** only the evaluator refuses |
| Every member of ten right starts, changed in many ways or left out | 21,300 | 19,128 both refuse, 2,015 answer alike, 157 limits, **0** | **116** |
| Right programs of rare shapes | 3,735 | 2,784 alike, 3 that both refuse, 948 at named limits and N1 to N3 | F1 and F2 more |
| The catalogue's named documents for these profiles | 275 | 274 alike, 1 limit | the same |
| Faults that only an offer can have | 380 runs | 0 bad | |

Each right start runs first, in both build modes and for both observers, with records equal to the evaluator's. If one didn't, the run would stop. So a rig that refuses everything can't look healthy. Four of the sixteen have a report and never run; they stand for the writer's other ways. In the third row, 28 documents first looked like gaps. The rig had given the evaluator a wrong key. They were run again and agree.

**The patches and the repository's tests (SOURCE, Linux).** Same results on main and with the patches: `runtime_finds.py`, `profile_names.py`, `e3_offer.py`, `a1_kinds.py`, `a1_form.py`, `call_shapes.py`, `arm_shapes.py`, `plan_runs.py`, the five tests of the gate and more (`HARNESSES.md`). All starts of `a1_rules.py` and `a1_analysis.py` pass with the patches. The writer takes the same 1,623 of 1,940 frozen starts as before.

## The standing test

`standing/document_rules.py`, with `wrong_documents.py` (the documents) and `document_rules.json` (the frozen answers, 78 kB). It has the form of the other tests in `compiler/m2/development` and belongs there.

- **What it does.** For each of the 15,107 documents it asks both parts of the writer, the gate, and the image with an unchecked offer. It compares each answer with the table. A document that everybody lets through is called a GAP.
- **How long.** 62 seconds with 4 cores on Linux: 15,940 offers, 216 further images, 25 planted faults. `--starts` takes a part, `--reference` asks the evaluator again (30 seconds).
- **A check taken out.** 23 checks were taken out, one at a time: 9 from the writer, 2 from the gate, 6 from the image's reader, 6 from its first checks. All 23 were noticed (`results/twins.json`). Two more that were tried first, the disconnected site in `calls.py` and the repeated member in `child.c`, change nothing, since another check in the same station repeats them.
- **A new rule that nobody added.** The table has all 155 texts of refusals and reports in the reader's source, with the number of places of each, and a digest of that source. A new text fails by name. A changed condition with an old text fails, too, until the evaluator has been asked again. 29 texts have no document, each with its reason (another profile, guard mode and the like).
- **Its limit.** It can't know a rule that only a page has and the evaluator lacks. The table is for main with the three patches. With `N1` it has to be renewed.

## The catalogue as a reviewer reads it

My own list (`RULES-OWN.md`) was committed before the catalogue was opened.

- **Right.** Every rule in it is a rule of the reader. All expectations hold on main's evaluator. It says itself that it is partial, and its doubled faults are marked.
- **Nit 1.** Editions 1 and 2: its named documents meet 16 and 5 of the reader's 128 refusals, in edition 3 it's 73.
- **Nit 2.** 18 refusals that a document can meet are met by none. Among them: a reading makes definitions unary, a missing reading, a local with two binders, the three limits of the walk, two choices with one name in edition 1.
- **Nit 3.** Nesting is tried with 64 and 66 containers, and not with 65, where the limit is.
- **Nit 4.** The right start `PAT` can't be compiled, since its rules may not match. So its three documents show nothing about compiled programs. `PAT2` in the patch can be.
- **Nit 5.** Its values of a wrong sort never look right. D4 needs a text in the place of a list of one letter.

The patch adds one file and one option of the runner. The patched runner gave 268 runs, all as expected.

## Run it again

`export LOOM_WORK=<scratch>`, then in `tools/`: `build_evaluator.py $LOOM_WORK/ev`; `compare.py OUT.jsonl`, `members.py`, `rare.py`, `offers.py`, `smallest.py FOLDER`; `gaps.py`, `stations.py`, `reasons.py OUT.jsonl` read the results. `on_linux.py ../standing/document_rules.py NEW_FOLDER` runs the standing test. `LOOM_M2` names a patched copy of `compiler/m2`. The patches apply to main in the order F1, F2, E1-rest, N1.

Lessons: my first documents missed D4 and D6, because no right start took the writer's second way (one definition alone, or a program that is only reported) and no wrong value looked like a right one; ask for each branch of the code under test whether a right start goes through it.

New ideas: PROPOSED: let the evaluator's refusals carry a short fixed name beside the words, so that tests and `a1_compare.py` can pair reasons by name; give edition 1 a gate, or the reader of the gate as a second look at the program, since there the writer stands alone; run the standing test on Linux for every push.
