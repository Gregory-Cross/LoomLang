# SEALED — Card 0164: the primitives probe converts fuel first and the argument last

**INFERENCE from bounded author evidence.** A malformed fuel field aborts before reading the source; a malformed argument is ignored if the checker refuses, but still aborts an admitted identity request at fuel zero. Only a valid argument reaches the entry payment. All 120 frozen predictions matched the separate source-order model. The 720 LF/CRLF-labelled runs yielded 252 normal summaries and 468 error exits; all ten changed rules were distinguished. No probe, OCaml runtime, or actual output fault was run.

## Source boundary and exact fields

**SOURCE.** Pinned LoomLang `554bea9417426cbcedfb2d0117e2b274058d5a66`; all ten admitted public input digests are listed in `INPUT_BINDINGS.json`. Source readings used only the listed blobs.

| Pinned source | What the text specifies |
|---|---|
| `compiler/src/eval_probe.ml:3–19,52–61`; `compiler/src/natural.ml:65–80` | `nat` converts a nonempty ASCII decimal or throws `Invalid_argument`. The errors are exactly `empty decimal natural` and `expected only ASCII decimal digits`. This input path allows leading zeros. It is not the source literal tokenizer (Reader 171–174). Stop detail is the event name; the invoice prints `A,R,T,W,total`; a location with missing path/offset displays hyphens. |
| `compiler/src/eval_probe.ml:138–176`; `compiler/src/reader.ml:41–45,145–167,194–208,221–234,254–269,276–287` | The probe converts fuel and creates an unused meter before reading source bytes or calling `read_bytes`. A source error becomes `Failure (Reader.error_code e)`, not an answer row. The three synthetic inputs have valid encodings and tokens; the incomplete body fails at EOF. |
| `compiler/src/checker.ml:79–88,94–96,193–203,224–246`; `compiler/src/eval_probe.ml:163–174` | Body lookup precedes entry selection. Unbound `missing` reports `resolve.unbound_variable` with `name=missing`, definition 0, empty path, byte 12. A missing entry reports `invoke.entry_missing:name=absent` at `entry`. Both are ordinary answer rows with `started=0`, untouched balance, blank-equivalent `-` invoice fields, and no argument conversion. |
| `compiler/src/eval_probe.ml:139–158,175–189`; `compiler/src/eval.ml:25–27,39–57,77–82,94–100,103–114`; `compiler/src/meter.ml:34–39,76–81,109–119,121–148`; `compiler/EVALUATOR.md:9–26` | After admission, the argument is converted before invoking the evaluator. Preparation uses `Store.natural` with zero used debit, so it bypasses the construction observer and precedes entry. The identity requests Entry(1), Variable(1), Return(0); an unaffordable event does not debit. These are provisional invoices. The probe writes `started=1` after a returned result or a Meter stop, even an unpaid entry. |
| `compiler/src/eval_probe.ml:33–48,178–189`; `compiler/src/value.ml:23–30`; `compiler/src/natural.ml:65–80`; `compiler/src/primitives.ml:6–19` | Natural local header `N0\n` formats as `N0` after stripping the header LF. `0` and `00` convert to the same natural. No arithmetic expression dispatch or tuple/literal construction is reached in the admitted identity cases; `-` is the construction observation field, separate from answer output. |
| `compiler/src/eval_probe.ml:191–219`; `compiler/src/probe_output.ml:3–13` | Request line loses one terminal CR if present, then splits on tabs. Exact match: `id, primitives, source, entry, argument, fuel, -`. It computes the result string before writing `id<TAB>result<LF>`, increments the count after writing, and resumes. Normal answer flush and close precede `PROCESSED n<LF>`. A throwing row exits the loop; output cleanup re-raises and the outer handler writes `ERROR <message><LF>` then exits 2. The count is not printed on that path. |

**INFERENCE (ordinary-I/O premise).** The named synthetic source paths have the exact ASCII bytes in `ADMISSION.json`; source and request endings are distinct. Incomplete source `def main[x]=\n` has EOF at byte 13, line 2, column 1, expected expression. The probe reports only `ERROR read.syntax\n`; neither reader position nor expected token is written to an answer. No facts are inferred about library failure modes. The request comparison takes one line through LF and preserves a possible terminal CR for the explicit strip; if a library removes CR first, the healthy dispatch still receives the same seven fields. Raw logical output is not a durability claim, even when the source calls normal flush and close.

## Exact single-row partition

**INFERENCE (frozen phase table, compared to source-order implementation).** Every class below is counted on the 120 original labels; input-decimal `00` is a separate label. Artifact rows include `fields` (status, detail, at, invoice, failed, balance, started, construction log), exact answer line, phase list, causes/facts, and any exception. Internal balance after meter creation is recorded separately and does not imply a public balance on exception.

| First difference or completed outcome | Labels | Result |
|---|---:|---|
| Empty fuel / non-digit fuel | 24 / 24 | No file access or answer; `Invalid_argument` and the corresponding exact decimal stderr. |
| Source reader syntax | 24 | No checker, no answer; `Failure read.syntax` and exact stderr. |
| Body refusal / entry refusal | 24 / 12 | One formatted refusal, untouched budget, no argument conversion. On the unbound source with entry `absent`, body still wins. |
| Empty argument / non-digit argument | 3 / 3 | After checker success, no evaluator entry or answer; untouched modeled meter not published. Includes bad arguments at zero fuel. |
| Unpaid entry / unpaid variable | 2 / 2 | One formatted meter stop; prior used 0 / 1; remaining 0; failed debit 0; started 1. |
| Identity return | 2 | One formatted result with `N0`; used 2, remaining 0, started 1. |

**SOURCE (executed desk counts).** Fuel conversion was reached in 120 rows; source read and reader 72 each; checker 48; argument conversion 12; evaluator run and entry 6 each; variable 4; return 2. There are 42 completed answer lines in the 120 singles; syntactic or decimal failures alone have no line. At most nine modeled row phases of the 64 allowed.

**INFERENCE (smallest controls).** Compare the virtual identity sources at fuel 0: `argument=q` ends with `ERROR expected only ASCII decimal digits\n`, empty stdout, exit 2, no answer. Change only the argument to `0`: the answer fields are `fuel.insufficient|entry|0:-@-|0,0,0,1,1|0|0,0|1|-`, stdout `PROCESSED 1\n`, no stderr and exit 0. At fuel 1 instead the answer detail and site change to `variable` and `0:[]@12`, accounting to `1,0`. At fuel 2 return is allowed at zero balance, giving `returned|N0|-|-|-|2,0|1|-`. In the unbound source, replacing `argument=0` by `q` changes none of the displayed refusal fields, because the argument is never tried. With malformed fuel and incomplete source, the decimal error wins; changing fuel to `0` exposes the reader error.

## Batch-order and line-endings results

**SOURCE (executed author models).** A source-order implementation built a request byte stream and used a first-exception processing loop. The independent batch prediction used the frozen per-request rows and the index of the first exception, with no input-device simulation. All 720 comparisons matched: 120 singles + 120 test-first + 120 control-first per ending. IDs are distinct within every pair; paired IDs and request data are held fixed between endings to isolate the byte change. The always-good control is `identity.loom,main,0,2`.

| Per ending | Healthy (writes, summary) | First error (writes, summary) |
|---|---|---|
| Single | 42 × (1, `PROCESSED 1`) | 78 × (0, none) |
| Test first | 42 × (2, `PROCESSED 2`) | 78 × (0, none) |
| Control first | 42 × (2, `PROCESSED 2`) | 78 × (1 control line, none) |

**INFERENCE.** Failing checked admission is not equivalent to an abort. A written checker refusal or fuel stop participates in the completed line count and may have a later row. A thrown row neither writes nor increments; if it comes second, it does not retract the first *logical* answer write. The 252 summaries pair with exit 0, and the 468 exceptions pair with error stderr and exit 2. There were 576 logical completed writes; zero observations differ between LF and CRLF. Only one common per-batch projection is stored after exact equality.

## Altered rules and scope

**SOURCE (executed model controls).** The final replay counts **737** labelled checks including 720 baseline and 17 targeted altered checks. All 10 distinct changes are detected; `delete-cr-strip` also has an inert LF control. Witnesses below are complete synthetic request cells in `ADMISSION.json`.

| Altered rule | Witness and discriminant |
|---|---|
| Parse argument too early | `r031` (identity, entry absent, empty arg, fuel 0) prints decimal stderr instead of a checker refusal; `r001` already differs in internal order. |
| Convert fuel after reading | `r084` (incomplete body, empty fuel) changes decimal error to `read.syntax`; `r001` changes order even when all inputs are valid. |
| Check after syntax error | `r081` records a discriminator only in the internal reached-phase list. The source supplies no AST and the same outward syntax error in this altered phase-observation control. |
| Accept empty decimal | `r004` (empty fuel) and `r012` (empty argument) write an answer instead of throwing. |
| Skip argument at zero | `r011` returns an entry stop rather than throwing on the empty argument. `r001` loses the argument-attempt phase without changing the answer. |
| Continue after error | `r004/test-first` writes the control after a failed first row, contrary to the observed prefix length. |
| Select entry before resolving | `r061` changes the body refusal to an entry refusal. |
| Charge Return | `r003` changes exact-funded return into a stop at Return; the budget was spent on entry and variable. |
| Drop the request CR strip | `r001/single` leaves `2d0d` as the final field on the CR-retaining view, taking the generic lane rather than the exact primitives branch; LF unchanged. This test stops at dispatch, without executing that other lane. |
| Print a summary on abort | `r004/single` gains a `PROCESSED 0\n` despite unchanged failure. |

**PROPOSED.** For future probe tests, retain a matched case pair that changes only the argument after admission succeeds, and a second pair with checker failure that masks the same invalid argument. In multi-row tests, compare answer prefix, stderr, stdout marker and exit together; exit 2 cannot establish which phase failed. No native invocation, installation, policy change, price adoption, or generic caller behavior follows from this probe-only experiment.

**SOURCE (run chronology).** The frozen row table predates all model checks. `RUN_LOG.txt` preserves the first development replay, which swept alternate rule projections over the baseline labels, and the final replay with targeted controls. The cap applies to the 737 labelled checks in the delivered replay; the initial broader control sweep is not part of that final count. No primary labels were added or excluded between replays.
