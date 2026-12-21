**SEALED for bounded desk author evidence.** Lexical refusal leaves the modeled store empty of naturals; syntax refusal can leave earlier literal insertions. On a subsequent valid read, reuse changes insertion counts, not the returned literal contents or source spans. All 1,080 labelled experiments agreed across two derivations, and all six deliberately changed rules were detected. No OCaml reader was executed and no real host fault was injected.

## Source boundary and premise

**SOURCE.** The seven listed public inputs are bound to LoomLang commit `554bea9417426cbcedfb2d0117e2b274058d5a66` in [INPUT_BINDINGS.json](INPUT_BINDINGS.json). `compiler/READER.md:11–19,23–46` orders the grammar, half-open spans and the limit/decode/tokenize/parse passes. Offsets are zero-based bytes; all fixtures are one line, so column is offset + 1. `compiler/src/reader.ml:71,272–288` gives the default 1,048,576-byte ceiling and brackets the three passes in `read_bytes`; this panel reaches no limit refusal. The full encoding scan at 122–134 runs before lexical validation at 145–187. The latter emits words, maximal digit runs, four punctuation tokens and EOF; it makes no Store call. `compiler/src/reader.mli:5–21,44–55` exposes the success record and the supplied natural constructor.

**SOURCE.** In `compiler/src/reader.ml:194–208`, `take` fetches the next token before returning the previous token. The literal branch at 221–225 takes the current digit token first and only then converts and forwards the current token. The delimiter branch at 235–243 can reject the already-fetched next token without consuming it as an expression. Lines 254–270 do not return a successful program before parsing all definitions to EOF. `compiler/src/reader.ml:66–69` calls decimal conversion, and `compiler/src/natural.ml:65–80` validates and folds digits. All forwarded digits here are one ASCII decimal digit; the result is its natural. The parser's application node for the spelling `tuple` holds syntax children, not an interned tuple.

**SOURCE.** `compiler/src/reader.ml:39–64` translates a host `Out_of_memory` caught by `phase "parse"` into `Tool_error (Host_memory "parse")`, then returns an error. That constructor contains no public position. `compiler/src/value.ml:58–69,88–114` uses content equality and returns an existing natural if present, otherwise retaining a new one in the store. A fresh store includes builtin none; numbers in this packet exclude it. `compiler/src/value.mli:16–17,26–39` exposes content comparison, construction and a host inventory hook. `compiler/VALUES.md:26–51` distinguishes content, occurrences, host inventory and interner identity.

**INFERENCE (model premise).** Start each first read with the supplied natural constructor backed by a new otherwise empty `Value.Make ()` store. Only the pre-forward wrapper cut may raise; decimal conversion, the underlying store, parser and reporting operations otherwise succeed unless refused by the grammar. When a scheduled call is reached, its wrapper attempt is recorded, but nothing is forwarded or inserted for that call. The previous successful store operations are unchanged by the modeled reader's error path. This is not a specification promise about rollback in all stores, fault atomicity inside `Store.natural`, allocation frequency, or physical identity. No linked or unlisted source was opened.

## The hand table and the separating cases

**INFERENCE.** At zero cutoff, the parser-prefix/terminal table below does not depend on whether A, B and C repeat. Their offsets are 15, 17 and 19. “Fetched” means in the parser's lookahead variable; validation has its own earlier cursor. Error facts and full offsets are in [RESIDUE.json](RESIDUE.json).

| Suffix bytes (escaped) | First terminal boundary | Offset | Calls forwarded in the baseline |
|---|---|---:|---|
| `]` | successful EOF | 21 | A, B, C |
| empty | syntax: expected comma or close, actual EOF | 20 | A, B, C |
| `,]` | syntax: expected expression, actual close | 21 | A, B, C |
| ` 9]` | syntax: expected comma or close, actual token 9 | 21 | A, B, C |
| `] @` | character, U+0040 | 22 | none |
| `] 01` | noncanonical natural, written `01` | 22 | none |
| `] \xff` | invalid encoding | 22 | none |
| `] def g[y]=tuple[9,]` | syntax: expected expression, actual close | 39 | A, B, C, 9 at byte 37 |

**INFERENCE.** For `def f[x]=tuple[0,0,0 9]`, the third forwarding step is for the `0` at byte 19. Its lookahead is already `9` at byte 21. At that point a fourth cut cannot fire, and the following syntax refusal does not intern the `9`. In `def f[x]=tuple[0,0,0] def g[y]=tuple[9,]`, by contrast, the `9` is consumed as the first argument expression of the second body. The trailing comma then reaches a close token where a second expression is required. The program is refused as a whole, yet the retained natural contents are `{0,9}`; arming cut 4 stops before forwarding `9` and retains just `{0}`.

**INFERENCE.** The shortest syntax-residue witness in the frozen panel is `def f[x]=tuple[0,0,0` (20 bytes). With no cut the three calls add one new natural. With cut 2 the first `0` is inserted, the second `0` is only attempted, and the public error is a parse host-memory fault with no byte position. With cut 4 the three calls complete and the EOF syntax refusal still wins, because the scheduled location is never reached. In the successful `def f[x]=tuple[0,0,0]`, all three occurrences have different spans, even though only one natural is newly interned. These are minima within the frozen panel, ordered by source byte length, lexicographic bytes and cutoff label.

**INFERENCE.** In `def h[z]=tuple[9,8,7,0]`, the four natural contents and spans [15,16), [17,18), [19,20), [21,22) agree in the two rereads. Let S be the retained natural set just before rereading. A same-store reread inserts exactly `|{9,8,7,0} \ S|` new nodes; a fresh one inserts four. In the shortest EOF witness above those are three and four; in the trailing-second-definition witness they are two and four. A reread's returned text/AST or a syntax diagnostic is not enough to distinguish rollback from retention. The exact number of attempted or forwarded calls, lookup/reuse/insertion, the byte position of the wrapper attempt, and the interner's contents require instrumented host observations or a model. The public result includes spans on success, source-refusal position/facts on grammar failure, and the phase on the modeled host fault.

## Executed finite cross-check

**SOURCE (new author evidence only).** The bounded Python interpreter scans bytes in a complete validation pass, then replays tokenization with an explicit lookahead and an independent parser cursor. It tracks each wrapper attempt, successful forwarding, insertion and returned program/refusal. A separate suffix/prefix table fixes byte intervals, parser consumption, termination conditions and scheduled-cut reachability without scanning source or calling the interpreter. Each cell compares exact phase, lexed token prefix, ordered callback and lookahead records, retained store, parser cursor and full returned projection. A dedicated reread formula is checked against both reruns per cell. [audit_residue.py](audit_residue.py) reads the exported evidence independently of the model code, checks source labels and byte locations, reconstructs retained sets from the traces and verifies the reread and mutation totals. Commands and actual UTC stamps are in [RUN_LOG.txt](RUN_LOG.txt).

| Measurement | Result |
|---|---:|
| Distinct first sources / labelled experiments | 216 / 1,080 |
| Baselines / scheduled cut cells | 216 / 864 |
| Scheduled cuts reached / not reached | 432 / 432 |
| First results: success / syntax / host memory | 54 / 189 / 432 |
| First results: encoding / character / noncanonical natural | 135 / 135 / 135 |
| First natural attempts / forwarded / added | 1,674 / 1,242 / 957 |
| Same-store vs fresh read results with equal projected AST and positions | 1,080 / 1,080 |
| Same-store vs fresh natural attempts | 4,320 / 4,320 |
| Same-store vs fresh insertions | 3,363 / 4,320 |
| Max length / emitted tokens including EOF / attempts per baseline-model read | 40 / 26 / 4 |
| Largest altered-model call count; frozen limits | 8; 128 bytes, 48 tokens and 8 calls |

**INFERENCE.** Rereads are stored by starting natural set in the packet for compact evidence, with distinct references for the two alternatives in each product row. There are 15 reachable sets: all eight subsets of `{0,7,8}` can occur without 9; retaining 9 requires the three earlier calls and hence a nonempty such subset. A redundant initial post-check incorrectly expected 16 sets; the failure is recorded. Correcting that assertion did not change any frozen case, prediction or per-cell trace.

## Recognition controls

**SOURCE (new author evidence only).** Each single altered rule is tested across all 1,080 cells (6,480 comparisons). “API/schedule” counts a change in at least one modeled Reader result—including returned AST and error facts—or its absence when a rerun is skipped. “Host-only” compares the rest of the trace if those results agree. They are disjoint, not estimates of native fault frequency.

| Changed rule | API/schedule | Host-only | Unchanged |
|---|---:|---:|---:|
| Call the constructor during token validation | 702 | 378 | 0 |
| Roll back earlier insertions on syntax refusal | 0 | 189 | 891 |
| Call only once per distinct literal content | 120 | 240 | 720 |
| Intern the numeric delimiter lookahead | 27 | 27 | 1,026 |
| Skip reruns after a tool fault | 432 | 0 | 648 |
| Mistakenly rearm the same wrapper on same-store reread | 864 | 0 | 216 |

**INFERENCE.** The rollback change leaves every modeled API result unchanged; it is found through insertion counts and retained inventory. Premature interning and duplicate suppression can also shift which injected cut is reached, but that public difference is conditional on this diagnostic wrapper. These controls establish that the evidence distinguishes the specified alternative rules in this panel; they do not assert any of them occurs in LoomLang.

**PROPOSED.** In a later authorized host-side check, record a compact triple of token-consumption, constructor-attempt and successful store-return counts, plus the same-store versus fresh insertion difference. Compare two sources differing only in a tokenized numeric lookahead versus a consumed numeric expression. Preserve the untouched encoding/lexical-failure control to guard phase order. No compiler, checker, evaluator, adopted rule, native build, installation or production statement follows from this packet.
