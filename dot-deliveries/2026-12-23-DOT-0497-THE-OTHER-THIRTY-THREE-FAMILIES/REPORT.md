# 0497 — PARTIAL
**Verdict: PARTIAL.** First gate resolved; all 868 sealed observations pass with the sealed runner's correct input transport. 18 of 40 threshold families completed, and 9 of 30 independent hypotheses implemented and run. The remainder are NOT RUN, no complete denominator or qualification claimed. Scope/edge census and selection remain bounded, not the complete dynamic coverage of every dimension asked for.

## Input and run
SOURCE: INPUT_BINDINGS.json lists the 862 hash- and byte-length-verified public files, materialised from named public commits, and STAGED.json verifies 18 staged regular evaluator source bindings. OCaml 4.14.1, Linux by Dot, workshop 0302's sealed Compat staging and opt build; no Windows/installed compiler, no accepted run. Shared heavy lock, 1 GiB build, 4 GiB batch virtual memory, 20s per supplemental purchase; 45s maximum per frozen mutant sweep, 480s family aggregate, 300s blind aggregate. Workshop build timeout 300s. Partial runs are not passes.

## First gate: all four resolved
SOURCE: bound suite run.py compare at line 637 strips the stored terminal LF before asking the evaluator. 0492's frozen-baseline.py instead sent the complete sealed raw bytes. The two documents are reader-a-name-ends-before-its-colon and reader-the-document-ends-too-soon. Stored lengths are respectively 325 and 523. Both observer exits are 2, stdout empty. The normalised error message differed only in the byte-offset numeral: sealed 324 -> full raw 325, sealed 522 -> full raw 523. All four exact diagnostic messages were privately compared; the GATE tables give exact digests, lengths and exit, not full output bodies. Direct subprocess and suite transport agreed on each answer; removing just the last LF restored the four exact sealed normalised diagnostic digests. SOURCE: json_in.ml scan.skip increments over LF before expecting punctuation; driver.ml standard_input reads exactly the specified bytes. No evidence of a changed parser or compiler version required to explain this. INFERENCE: this is a transport length error, not an evaluator semantic difference. Corrected FROZEN-BASELINE.json is 868/868 sealed-judge matches, and no mutation counting preceded this gate.

## Static and measured edges
SOURCE: EDGES.json scans the 434 frozen documents plus all 13 bound examples/*/program.json (more than the ten requested), keeping syntax counts and witness paths, not admissions. Maxima: tuple slots 10, definition count 53, definition name 17 bytes, parameter count 16, sites 657, site name 8 bytes, declarations 5, choice arms 3, rules per definition 5, constructor pattern depth 29, nonnegative JSON integer width 129 (not necessarily natural operand). The selected visit maximum 18446744073709551617 is syntax, not a reached event. Malformed JSON omitted explicitly. Counts are not scope liveness or completeness of names-in-scope. MEASURED-EDGES and STRUCTURE-EDGES aggregate sealed ordinary records: max reached visit 99, pending argument depth 2, pending construction depth 6, quoted and formed tuple arity 6, natural operand width 66, add/sub operand width 65, simultaneous analysis count proxy 3. The latter is an enter/select/cut counter rather than a proved stack invariant. Exact liveness across all names, nested pattern admission and example dynamic samples remain NOT RUN.

## Independent edge-selected second set
SOURCE: SECOND-FREEZE, selection.json, generate.py and capture.json. 28 documents / 56 actual successful purchases, max answer 63,491 bytes; none exceeds 200,000. Picked adjacent tuple, natural-width, parameter and name-size boundaries only. Freeze preceded any mutant replay; reader was supplied the E3 edition alone after freeze. The source table informed selection, not fault results. Expected answers are exact byte digest, length and exit from unchanged Linux evaluator. This is reproducible comparison evidence, not a second independent oracle. Other dimensions not extended. 30-line README and single command in second-set.

## Forty family results
SOURCE: actual semantic source replacements and individual image digests in MUTATIONS.json and MUTATION-RESULTS.jsonl. Seven are replays of the 0492 families; others are new bounded variants. Faults detected by a changed answer including crash, not merely changed text in a log. Where a fault family's trigger was not exercised, surviving does not establish equivalence. F14 changes measured construction and can cause an invariant fault; it is not a lawful alternative result. F30 had an ambiguous anchor and was not built. Each completed sweep compares both observers; exact baseline judge on frozen, exact digest/exit on second.
| Family | Frozen differences / asked | Second differences / asked | Status |
|---|---:|---:|---|
| F01 | 0/868 | 6/56 | noticed |
| F02 | 0/868 | 12/56 | noticed |
| F03 | 0/868 | 6/56 | noticed |
| F04 | 0/868 | 0/56 | survives both measured sets |
| F05 | 0/868 | 6/56 | noticed |
| F06 | 0/868 | 0/56 | survives both measured sets |
| F07 | 0/868 | 0/56 | survives both measured sets |
| F08 | 0/868 | 0/56 | survives both measured sets |
| F09 | 0/868 | 6/56 | noticed |
| F10 | 0/868 | 0/56 | survives both measured sets |
| F11 | 0/868 | 0/56 | survives both measured sets |
| F12 | 0/868 | 0/56 | survives both measured sets |
| F13 | — | — | NOT RUN |
| F14 | 0/868 | 6/56 | noticed |
| F15 | 0/868 | 0/56 | survives both measured sets |
| F16 | 0/868 | 6/56 | noticed |
| F17 | — | — | NOT RUN |
| F18 | 0/868 | 6/56 | noticed |
| F19 | — | — | NOT RUN |
| F20 | 0/868 | 0/56 | survives both measured sets |
| F21 | — | — | NOT RUN |
| F22 | 0/868 | 0/56 | survives both measured sets |
| F23 | — | — | NOT RUN |
| F24 | — | — | NOT RUN |
| F25 | — | — | NOT RUN |
| F26 | — | — | NOT RUN |
| F27 | — | — | NOT RUN |
| F28 | — | — | NOT RUN |
| F29 | — | — | NOT RUN |
| F30 | — | — | NOT RUN |
| F31 | — | — | NOT RUN |
| F32 | — | — | NOT RUN |
| F33 | — | — | NOT RUN |
| F34 | — | — | NOT RUN |
| F35 | — | — | NOT RUN |
| F36 | — | — | NOT RUN |
| F37 | — | — | NOT RUN |
| F38 | — | — | NOT RUN |
| F39 | — | — | NOT RUN |
| F40 | — | — | NOT RUN |

## Independent reader
SOURCE: INDEPENDENT-READER.md, supplied by a reader who read only the edition document, after selection freeze. BLIND-MUTATIONS.json describes actual source changes; BLIND-RESULTS.jsonl if present gives independent-family runs. Predictions remaining paper-only are not counted.
| Family | Frozen differences / asked | Second differences / asked | Status |
|---|---:|---:|---|
| I01 | 22/868 | 0/56 | noticed |
| I02 | — | — | NOT RUN |
| I03 | 24/868 | 6/56 | noticed |
| I04 | 14/868 | 6/56 | noticed |
| I05 | 22/868 | 0/56 | noticed |
| I06 | 20/868 | 0/56 | noticed |
| I07 | — | — | NOT RUN |
| I08 | 8/868 | 6/56 | noticed |
| I09 | — | — | NOT RUN |
| I10 | — | — | NOT RUN |
| I11 | — | — | NOT RUN |
| I12 | — | — | NOT RUN |
| I13 | — | — | NOT RUN |
| I14 | — | — | NOT RUN |
| I15 | — | — | NOT RUN |
| I16 | — | — | NOT RUN |
| I17 | — | — | NOT RUN |
| I18 | — | — | NOT RUN |
| I19 | — | — | NOT RUN |
| I20 | — | — | NOT RUN |
| I21 | — | — | NOT RUN |
| I22 | 26/868 | 0/56 | noticed |
| I23 | 12/868 | 0/56 | noticed |
| I24 | 4/868 | 0/56 | noticed |
| I25 | — | — | NOT RUN |
| I26 | — | — | NOT RUN |
| I27 | — | — | NOT RUN |
| I28 | — | — | NOT RUN |
| I29 | — | — | NOT RUN |
| I30 | — | — | NOT RUN |

## Limits
INFERENCE: threshold-sensitive supplementation can discriminate measured survivors, but the second set does not close the larger question. No claims for the missing families, no independent complete semantic oracle, no full dynamic scope census, no external/native compiler. No private record bodies included. All findings are author evidence.
