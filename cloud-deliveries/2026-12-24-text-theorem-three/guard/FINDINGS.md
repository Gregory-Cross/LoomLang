# Does the stack guard end with exit 3 in edition 4?

**No. In edition 4, as in the series, it ends with EXIT 0 and an empty standard error (RUN).** The page allows that by name. `stack-guard.patch` makes it exit 3 with `m1 child: stack guard`, in edition 4 only.
Tree: base 8ba9ad83 with the eight patches of `last-lines-four`. GCC and OCaml 4.14.1 on Linux, not the pinned Windows build. Limit 64 (`DEPTH = 64`, compiler/m2/machine/a1_emit.py:28). A real E3 or E4 build computes a larger one from its frames (`deepest`, a1_bundle.py:226).

## 1. What the pages say (SOURCE)
- E4 page, compiler/m2/editions/E4/EDITION.md:227, for limits in general: "Its exit isn't 0. A build that can still choose it takes neither 0 nor 2."
- The same line: "There is one exception. Two limits of a compiled program can be told in the record itself: its bound on open calls (E3-g), and a lack of storage for the line of an event." And: "Such a run is incomplete too, whatever its exit". And: "The cause alone never identifies a limit of the build."
- EDITION.md:233: "Exit 0 claims a whole answer except for those two stops." And: "A limit that prevents an answer on any line takes neither 0 nor 2 when the program can choose, except for the two compiled stops of E4-e."
- EDITION.md:49: "Only a `stack guard` stop, which makes a run incomplete (E3-g), can come later or not at all."
- E4 tests/README.md:29 counts it as *incomplete*: "a failed run and never a match".
- E3 page, EDITION.md:178: "The reference has no limit on frames. A compiled program has one (contract 114). [...] It never counts as agreement." It names no exit.
- compiler/m2/CONFORMANCE.md:1-15 ("Controlled stack stops") names no exit. docs/start/ENDINGS.md says nothing of the depth limit; its nearest line is "`No answer:` | The run was broken off from outside".
- INFERENCE: no page fixes the number 3. The pages say "neither 0 nor 2"; 3 comes from the code.

## 2. What the code does (SOURCE, compiler/m2/runtime/a1_runtime.c with the series)
- `controlled` is set in four places: 1311 (planned stop at `hold`), 1410 (only in a planted control), 1664 (planned stop before the quote), 1684 (the limit: `if (deep) { e.state=HOST; r->controlled=true; }`).
- 1684 has no edition switch, so E1 to E4 do the same. The series changed nothing there.
- 2155: at the end of `m1_program_run`, `M1_DONE` with a HOST stop and without `controlled` becomes `M1_INCOMPLETE`, "memory guard". With `controlled` it stays `M1_DONE`.
- integration/child.c, `finish`: `M1_DONE` gives 0, `M1_INCOMPLETE` gives 3 and "m1 child: WHY". So the memory guard already ends with 3 and only the stack guard with 0.

## 3. Runs (RUN; log.txt, deep.py; both observers alike)
| Program | E3 image | E4 image, series | E4 image, patched | Evaluator |
|---|---|---|---|---|
| forever: f(x) = f(x)+1, W=C=1000 | exit 0, guard at f.c visit 63 | exit 0, the same | **exit 3** | goes on: over 8 MB of record, cut off by my script |
| chain-65: 65 frames open | exit 0, guard at d64.c | exit 0, the same | **exit 3** | exit 0, result 70 |
| chain-64 | exit 0, result 69 | exit 0, result 69 | unchanged | exit 0, result 69 |
| plan `hold`, "stack guard", f.c visit 3 | exit 0 | exit 0 | exit 0 | exit 0, same bytes |
| the same plan at visit 63, where the limit is too | exit 0 | exit 0 | exit 0 | exit 0, same bytes |
- Smallest depth: 65 open frames, `main` counted. Smallest allowance for *forever*: W=129, C=0. At W=128 the run ends with `{"axis":"work"}`.
- INFERENCE: chain-65 is the plainest harm: exit 0 and a whole-looking record where the right answer is 70.

## 4. Can the line tell a limit from a plan? (RUN)
- **The last line can't.** `"stop":{"cause":"stack guard"}` of the limit and of a plan at the same visit are equal byte for byte, in E3 and E4, for both observers.
- **The event line before it can.** Exactly one member differs: `start_context.schedule` is `"no-external-interruption"` for the limit and `{"after":"hold","cause":"stack guard","selection":["f","c",63]}` for the plan.
- A start may also have a plan that doesn't act: visit 64, or visit 63 with `commit`. The limit still comes first. So the stop is the plan's only if definition, occurrence, visit, `after` and `cause` all agree with the schedule. With the patch the exit says it at once.

## 5. The patch (PROPOSED): stack-guard.patch, 4 files, +10 −4
- a1_runtime.c, under `LOOM_A4` only: the limit no longer sets `controlled`, and the reason is "stack guard". Where a plan orders the stop at that very call, `controlled` is set already, so exit 0 stays.
- E4 EDITION.md: E4-e gets "A build that can still choose its exit takes neither 0 nor 2 here too."; in E4-f "except for" becomes "also at" the two stops. The judges stay as mild as before ("whatever its exit"). **New page text: needs the owner's yes.**
- reference/lean/E4/checks/pins.json: the page's new SHA-256.
- development/a1_hand.py: the twin "the 64th frame hands over, but asks for a frame" expected exit 0; now 3 and "stack guard". It fails with the old runtime and passes with the patch, so it is the kept test of this rule.
- **E3 unchanged:** its object file of the runtime is byte-identical before and after. E4's standard output is the same bytes too; only exit and stderr change.

## 6. Tests with the patch (RUN on Linux, log.txt)
- Pass: broken_off_test (has a row "one open call too many, exit 3"), E4 run_test (62) and run.py --check, stream_compare_test, a4_page, a4_descriptor, a4_set (843 documents, same counts as in the series), a4_ends, a4_storage, a4_compared, a1_deep, e3_gaps (evaluator and images), e3_stops, plan_runs trees and kept, lean pins and quotes.
- a1_hand and a1_jumps: starts and runtime twins pass. Their last part reads Windows assembly (`.seh_endproc`): NOT RUN.
- All three judges say "incomplete" for the guard at exit 0 and at exit 3.
- Tables that expect exit 0 and must stay, since they are edition 3: e3_gaps.json (`levels-65`, "own" exit 0), a1_deep.py, a1_jumps.py, E3 tests/run.py:290-294. No frozen record of E4 holds a stop of the limit: the one start with that cause (`64-open-and-a-stop-before-one-more`) is a plan before the quote, exit 0.

## 7. Open
- To install: the tables in INSTALL.md must name the new trees (`editions` 78c3a0d, `runtime` 795f65a after the patch), and every place that binds the page's SHA-256 must be made anew.
- PROPOSED, not in the patch: `RESOURCE_ERRORS` in a1_compare.py doesn't list "stack guard". The verdict is right (incomplete), but the text isn't recognised.
- PROPOSED: WORDS.md:29 may stay ("outside the record if it can, except for the two stops"), but is now narrower than the code.
- check_pins.py stops here with "unexpected scanner tool entry for gcc.exe", with and without the patch.
- NOT RUN: Windows, the pinned compiler, an image at its computed limit, the launcher and gate, the Lean build.
