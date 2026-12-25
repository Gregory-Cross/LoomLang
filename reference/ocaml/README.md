# OCaml reference evaluator

This page is for people who work on the evaluator. To build it on Linux and run a program, see [Run it](../../docs/start/RUN.md). The R2 baseline evaluates Loom’s resolved, unary natural-number programs. It runs top entry, local and literal reads, Add and truncated Sub under one serial root with separate work and construction grants. The production compiler is a separate implementation. The [program reader](PROGRAM-INPUT.md#tuple-inputs-and-tuple-operations) also accepts tuple inputs on `a2-tuple-pair` and get and length on `b11-pair`.

The installed evaluator specifications cover batches 1, 2, 9 and 10 as well as Add and Sub. The R2 receipt exercises entry and reads from batch 2 and the Add and Sub rules. Multiplication, wrong-kind handling, shifts and bitwise operations are outside that receipt. [Evaluator specification index](../../docs/spec/README.md) · [Add](../../docs/spec/evaluator/ADD.md) · [Sub](../../docs/spec/evaluator/SUB.md)

A resolved graph identifies operands and local bindings by position. A fixture fixes the graph or obtained operands, grant, schedule and observer. The ordinary observer sees the return or stop. The linked exact observer also sees the readings purchased for the selected occurrence. [Graph and fixture format](GRAPH-INPUT.md)

## Build and run

The probe build and source gate require at least Python 3.10 for `zip(strict=True)`. This static lower bound establishes no version compatibility for the regular runner or the full toolchain. Use the recorded Windows x64 OCaml 5.5.2 / MinGW-w64 GCC 16.2.0 distribution. Set `LOOM_OCAML_TOOLCHAIN` to the distribution directory containing `ocaml/bin` and `msys64/mingw64/bin`. From this directory, choose fresh output directories outside the checkout. On the shared Loom host, hold the build and run slots for native compilation and the run slot for fixture execution.

~~~powershell
$work = Join-Path ([System.IO.Path]::GetTempPath()) ('loom-ocaml-' + [guid]::NewGuid().ToString('N'))
$bin = Join-Path $work 'build'
$capture = Join-Path $work 'capture'
New-Item -ItemType Directory -Path $work | Out-Null
python -B run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out $bin
python -B run.py run --build $bin --out $capture
~~~

The default run writes both observers’ canonical records to `records.jsonl` in the capture directory. Use `--observer ordinary` or `--observer trial-exact` to select one observer. Use `--probe` at build time for the instrumented image. The runner records the probe-switch setting and links nat, json, json_in, probe_switch, core, resolved_graph, arithmetic, program, admission and driver in that order.

On a fixture timeout or a stream byte-limit refusal, the runner keeps a bounded prefix of each channel. The failing trial in `capture.json` records the reason and which buffers exceeded their caps. Its bytes are incomplete evidence, not canonical rows or a reference match.

## Suites

`run.py run` takes `--suite`. A suite is a fixed list of starts with its own bound capture identity in `run.py`.

| Suite | Starts | Runs | Driver mode | Observers |
|---|---:|---:|---|---|
| `baseline` (default) | 47 | 94 | graph and obtained | ordinary, trial-exact |
| `add-grid` | 18 | 36 | obtained | ordinary, trial-exact |
| `b2` | 18 | 36 | program | ordinary, linked-exact |
| `b3` | 28 | 56 | program | ordinary, linked-exact |
| `b4` | 41 | 82 | program | ordinary, linked-exact |
| `b6` | 38 | 76 | program | ordinary, linked-exact |
| `b8` | 51 | 102 | program | ordinary, linked-exact |
| `b14` | 43 | 86 | program | ordinary, linked-exact |
| `a3b` | 24 | 48 | program | ordinary, linked-exact |
| `b15` | 42 | 84 | program | ordinary, linked-exact |
| `b16` | 32 (33 mapping variants) | 132 | admission | report, record on each track |
| `b13` | 18 certificate starts and 22 program starts (27 reading variants) | 72 (18 + 27 x 2) | certificate and program | certificate once per start, ordinary and linked-exact per program variant |
| `b13-author` | 16 separate author controls outside the case pages | 32 | program | ordinary, linked-exact |

`--observer` selects within the baseline suite only. The probe image's diagnostics are bound for the baseline, supplemental Add, B16 admission and resolved-program suites. Program-mode diagnostics include supplied-data reads before entry and the content index's close transition. The `add-grid` rows are the rows of the [Add case grid](../../docs/spec/evaluator/CASES-ADD.md) that the baseline does not already hold. The program suites run resolved programs with top entry, local and literal reads, ordered arguments, ordinary call, let, and tuple and case formation; `b6` adds choice admission over the roots and case analysis, and `b14` definitions by rules with first complete match and paid unmatched failure. [Program start format](PROGRAM-INPUT.md)

The B15 suite runs membership and condition tests on the references of a complete argument vector. An implicit test pays before dispatch. The written call reaches its quote after the checks accept. A checked result uses its supplied record before the caller can use it. The probe records the reached reads and changes, including unsuccessful rule and result-map lookups. The suite follows the order in the cases page. [Guarded program inputs](PROGRAM-INPUT.md#guarded-programs)

The build verifies the full program source before selecting its diagnostic expressions. The probe compiles the complete source. For the regular profile, staging removes the marked probe-only regions and replaces the 28 B15 diagnostic expressions with unit while preserving positions within those expressions. The build receipt binds both the complete input and the staged program.

The B16 admission suite reads situated obligations on the paper and direct tracks. Its probe stream records binder reads, generated ordinals, candidate lookups by ordinal and rejection stages, evidence inspection, guard selection and the first stop. The fixture, start document and stream replay are described in the [admission input guide](ADMISSION-INPUT.md).

The probe stages selected binary decisions as calls to a single comparator. Its closed operand sorts cover integers, bytes, text, octet strings, booleans, naturals, optional text, optional integers and optional booleans. The comparator evaluates the operator and sends its captured operands and result to the active stream. The regular profile stages the corresponding bare comparison. The guard table binds selected compiler-resolved sites to the probe sources after the typed read wrappers. Admission compares compound JSON values one constructor, object key or scalar at a time, stopping at the first difference. Fixed-arity forms unpack the required list cells in sequence. Program source sites report scalars available at the expression. An opaque result records the reached site, and the evaluator's consumers supply the field observations. The first work comparison reports the work grant and invoice in their natural numeric order. The source gate tracks the consumer paths that still need verification. Candidate lookup and unvisited admission rows use the ordinal retained when the inquiry was generated.

The catalogue check compares the selected pool constructor. Rule matching observes arguments at their application and optional verdicts at each reached comparison. Trial selection reports its visit comparison and the occurrence ground chosen by the evaluator. The source gate can check a complete staged probe build or compare a changed build with a base edition. From I4 onward, new or changed evaluator code requires zero retained in-scope entries. The [I3b open item](OPEN-ITEM.md) records the inherited backlog, scope rules and closure order. [Staged source gate and commands](tools/source-gate/README.md)

## Receipt and standing

**PARTIAL.** Independent source and account review, native rebuild, trace comparison and witness decoding cover the named R2 edition, which is this directory before the text-first increment 1, and 47 starts under both observers. The 94 runs produced 150 witnesses, 92 projections and two pre-entry refusals. On the recorded toolchain, that edition's regular executable SHA-256 is `c6f7411dd411962cd7d46e43d32293518a5fe78a2eb84a887167cfb735255120` and the 188,182-byte full capture SHA-256 is `7134001b89cdfa34838427d224f06ea224096e6227d7d3bdb4d22a3c74360b50`. These identities support a byte-for-byte comparison on the recorded configuration.

The receipt is limited to these graphs, operations, observers and grants. Whole-slice conformance, production-compiler acceptance, resource qualification on real workloads, an official demonstration and stage advancement remain open.

**Text-first increment 1 · author evidence only.** This edition changes the sources, so the reviews above do not cover its bytes. Its executables have new identities, bound in `run.py`; the baseline suite's capture keeps the identity above byte for byte. The four further suites and the program mode carry the author's gate only: no independent review, no acceptance and no conformance claim.

**Text-first increment 2 · author evidence only.** This edition changes `src/program.ml`, `src/program.mli`, `src/json_in.ml`, `src/json_in.mli` and `src/driver.ml`, so no earlier review covers their bytes, and its executables have new identities, bound in `run.py`. The canonical records of the five earlier suites keep their identities byte for byte. The suites `b6` and `b14` and the program-mode probe stream carry the author's gate only. Its revision 1 answers the two reviews of the first edition: binders are identified by kind and parts, the admitted constants are fixed at admission, each branch map is prepared once, and the probe stream also carries the steps. Its revision 2 answers the two rechecks of revision 1: with `admission_mode` the content index holds both admitted constants from admission, so a paid formation of their content finds them; the tool errors for a value without a paid event and for a failure under a pending formation or analysis subject bind reached definitions only, and a call whose arguments the catalogue fixes is judged by the rule it selects; a recursion still open is a form the pass does not establish under `rule_mode` only; a formation queries the content index once; and the probe's step lines carry keys, stored headers and slots, and branch entries. Its revision 3 answers the source recheck of revision 2: the two limits on what an admitted start may run apply only to a start with no pre-entry ground; they and the argument-form pass bind only sites a run can reach, and the body of a rule written after an unconditional head is not one; and nothing is prepared for the probe's step lines unless its hook is installed. Its revision 4 answers the two rechecks of revision 3: the frozen B4/G28 report is given for that program offered an admitted natural, at its outer operation alone; the argument-form pass completes its traversal, and beside exactly one established ground a form it does not establish no longer withholds that ground's report, while an uncovered contribution still does and several grounds give the diagnostic of several grounds; and an analysis's site name is joined only when a step line is written. Its revision 5 answers the two rechecks of revision 4 by rebuilding the classification before entry as one procedure: the grounds are collected from the document alone, and a fault in one constructor no longer switches the classification of operands off; the result of a refused constructor and a root that admission refuses have no established form; `option.0` of a payload of no established form is a case, none or ordinary; nothing obtained below a call into a context still open on its call path is used elsewhere, and every operand is classified on every call path, so the order of a tuple's fields no longer decides between a record and a tool error; one table decides from the number of grounds and the kinds of operand present; the classification writes no constructor tag; and the driver makes the probe stream's key and counter for the probe image alone. Revision 6 marks a newly allocated admission tag on the case's existing probe value-write. It also clarifies the pre-entry table, its numerical reader limit and the sources for its reporting convention. Revision 7 keeps the pending insertion marker on the installed probe hook. Both images share the ordinary value writer.

## Text-first I4 candidate

The B8 program starts exercise zero and positive divisors, natural comparison and wrong-kind operands. The regular and probe images consume the same complete program documents. Run the 51 starts under both observers with `run.py run --suite b8 --build BUILD --out FRESH_OUTPUT`. The program input contract describes binary backing, operand positions and the two interruption boundaries. [Program start format](PROGRAM-INPUT.md)

## Text-first I5 candidate

**PARTIAL, author evidence only.** The B13 starts exercise the syntactic-totality certificate and bounded runs with calls, truncated subtraction, a stop before a quote and the two readings of the missing turn price. Run the 72 purchases with `run.py run --suite b13 --build BUILD --out FRESH_OUTPUT`. Each program that writes a counted loop runs once under reading A and once under reading B, as separate starts. Their records are not merged. [Program start format](PROGRAM-INPUT.md#b13-and-e1-fueled-runs)

The suite `b13-author` adds the author's own starts: subtractions of wider numbers (X01 to X08), and reading A where the pages define no conditional answer (X09 to X11) or the search for one is capped (X12). Four starts are about the selected definition, which the document check resolves to its place: the start of a review control (SELECTED-ENTRY), a site that is priced in one definition and not in the other (X14), the entry of a definition that is not the program's entry (X15), and an unknown definition (X16). Its identities bind the evaluator's own output. They show a change, not conformance to a page.

The least completion of a turn's price is searched for at most 4,004 events. The largest B13 search, G22, takes 1,001 events, and the limit is four times that. Memory does not set it: the search stays near 7 MB up to 32,003 events. The probe image does. It writes about 640 bytes for each event of a plain loop, and `run.py` reads at most 8,000,000 bytes of a run's error stream, which such a search would fill at about 12,000 events. Measure again if a larger case is added or the probe writes more for an event.

## Nested failures - 2026-12-19

**SOURCE - Replay scope.** A committed unmatched call keeps its failure inside a tuple field, a case payload or an analysis subject. The earlier refusal described in the increment 2 history belongs to that edition. The separate checks on argument form and the origin of `none` still apply. See [the program input rules](PROGRAM-INPUT.md).

**SOURCE - Verification.** The regular and probe builds reproduced the canonical records for all 12 suites. Nine probe diagnostic streams changed with the reads in the operand check. The [second A1 replay record](../../compiler/m2/frozen/A1/addenda/REPIN-2/REPIN.json) compares the two regular images on 180 input paths under both observers. For derived stops it covers the underlying input only. Earlier receipts retain their original image identities. Independent review of these bindings remains open.

## Starts on standard input and names of choices

**PARTIAL, author evidence only.** The selector `program-stdin` takes a start of up to 8,000,000 bytes from standard input. The limit is `input_bound` in `src/driver.ml`. The limit of 64 open containers is `depth_bound` in `src/json_in.ml` and applies to both ways in. A declared choice name with one of the marks `.`, `(`, `)`, `,`, `⟨` and `⟩` is a tool error, checked in `structure` of `src/program.ml` on every profile that takes declarations. [Program start format](PROGRAM-INPUT.md)

The sources, the site tables and both images have new identities in `run.py`. The bound records and probe diagnostics of the 12 suites are unchanged, and both new images reproduce them. No committed start declares a name with such a mark.

## Edition 4

The profile `a4-pair` adds seven operations: `mul`, `divmod`, `shl`, `shr`, `and`, `or` and `xor` ([edition 4](../../compiler/m2/editions/E4/EDITION.md)). Its tests are in [the edition's folder](../../compiler/m2/editions/E4/tests/README.md). They are no suite of `run.py`.

## Case analysis and rules on edition 3

**PARTIAL, author evidence only.** The profile `a3b-pair` runs case analysis and definitions by rules, and every start on it has `meaning_manifest`. `start_context` of the other profiles is unchanged. A matched head reads through the arguments that the parameters hold and gives each of its variables a holder of its own. [Program start format](PROGRAM-INPUT.md)

The evaluator goes back to a caller through a continuation and gives each call a fresh activation. It makes no claim about the frame that a compiled program uses again at a jump. `src/program.ml`, the two site tables and both images have new identities in `run.py`. The bound records and probe diagnostics of the 12 older suites are unchanged, and both new images reproduce them.

The suite `a3b` holds 23 starts of edition 3 and one of edition 2. A reviewer wrote the first eight, for this profile: they wrote the expected steps, balances and evidence from the edition's pages before running them. Seven of them have a none that an analysis returned for a subject of another choice: as a tuple field, as a case payload, as an earlier argument, and under a head. It has `origin` alone as a field, as a payload and in pending work, and `origin` with `paid_event` at the quote of a call. Three starts have a jump: `the-caller-waits` and `the-caller-reads-on` need the caller's own holders after it, and `an-argument-that-calls` has a self call that is no jump. What a jump releases, and in which order, no record shows.

Thirteen more starts each see a fault that the suites passed before. `compare21-F` compares 2 with 1. In `Back-to-an-earlier-rule` a self call has to try the rules from the first again. In `Two-rules-fit` both rules fit and the first one counts. `Analysis-below-length` is refused before entry, in a definition that a call reaches. `Another-canonical` and `Another-hash` are refused for a label other than `K0` and `H0`, and so are the two with `-a3a` for the other profile. `Other-labels-before-E3` has the same labels under `a2-pair` and runs. `run.py` binds exit 2 and the message of the five refused starts in `REFUSALS`. `03-loop` and `08-constants` form equal values several times. The k-th value formed is value k, equal to an earlier one or not, and no line of edition 3 has `interned`. In `Value-outlives-its-holder` a field, a payload and a value that stands twice in one tuple are still read after the value that held them has gone, a get outside its tuple takes no number, and a length equals a number of the document. In `Self-call-in-a-let-then-one-value-twice` a let has a self call as its initializer, which is no jump, and the jump after it passes one value as both arguments.

## The kept test

`python -I -B reference/ocaml/tests/kept.py EVALUATOR` ends with `PASS` in some 20 seconds, on Windows and on Linux. EVALUATOR is the regular image. It asks for what the sealed set of edition 3 and the 13 suites let pass: a slot far into a tuple, names that are nearly equal, letters that a record has to escape, numbers around the ends of a limb, and a loop that may not need more memory when it runs forty times as long. Each program there names its own answer. Run it after every change of the evaluator.
