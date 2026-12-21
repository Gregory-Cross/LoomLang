# SEALED — an agreeing prefix is not a completed meter batch

**INFERENCE (bounded author evidence).** An early generator exception can leave the same ordered IDs in its request and expected streams. A separately invoked probe has no planned-roster check and, under ordinary processing assumptions, can report a positive processed count and exit zero on that short stream. Two models agreed on all **848** labelled cases and a separate export audit. In **750** cases, the expected/request ID prefixes agree and a future probe would exit zero, but the generator never returned success. No real probe, I/O fault, or comparison harness was run.

## Pinned evidence and scope

**SOURCE.** All five paths in `INPUT_BINDINGS.json` were read as text at LoomLang `0f6015e48b41d4b4fd397a8b2576f6c147934bb1`. `compiler/fixtures/meter/cases.jsonl:1–84` supplies 84 distinct case IDs and their order. An independent fixture inventory records 154 requested steps, the funding prefix and budget calculated from symbolic operand parts, and each input line's SHA-256 excluding its terminator. For example, `2^65536` contributes its width 65,537; no giant operand, result or decimal output was generated. The ten table rows in `compiler/src/meter.ml:34–45` match the arithmetic transcription from `compiler/METER.md:7–26`. These prices are provisional, not adopted.

| Pinned source | What the text says |
|---|---|
| `compiler/meter_oracle.py:14–28,169–178` | Read and validate the price table before opening outputs; open requests then expected, both exclusive `x`; read and split the entire cases text within the two open scopes. |
| `compiler/meter_oracle.py:179–185` | Decode a line, check its ID against completed traces, obtain the modeled row, call request write, call expected write, then insert the trace. This is not an atomic pair write. |
| `compiler/meter_oracle.py:74–100,110–128,133–166` | Model prepares all step descriptors before testing `through`, then chooses funding. The invoice sum covers the chosen prefix's available quotes; bad funding raises after the prefix check. Successful modeled output encodes all requested steps, not just `through`. Fuel stops, handled callback faults and unavailable bounds are ordinary row observations here. |
| `compiler/meter_oracle.py:186–193` | After both output scopes exit, write the derivation JSON, then print `EXPECTED n`. Return zero for a nonempty trace map, two otherwise. There is no exception handler that prints a completion marker on a failed generation. |
| `compiler/src/meter_probe.ml:90–127,129–157` | For each physical request line, strip a terminal CR, read the five fields, compute the result, write it, increment count, repeat. After both channel wrappers return, print `PROCESSED n`; zero gives exit 2, a positive count gives exit 0. The listed exceptions are reported as errors and select 2. This function reads neither the expected answers, the derivation nor the original case roster. |
| `compiler/src/meter.ml:121–148`; `compiler/METER.md:28–40` | Failed payments and callback entry are per-meter effects, not generator publication. A fixture deliberately producing a stop can still yield one complete answer row. |

**INFERENCE (specified abstraction).** Separate paths, readable inputs, correct prefix rows and successful ordinary opens/writes/cleanup/reporting except at the selected synthetic boundary. A successful logical write may not imply durability. The consumer runs only hypothetically and only under those assumptions, including availability of its output and successful return from the uninspected channel helper. It would echo each complete request ID. Byte-for-byte result equality with this independent consumer would additionally require agreement on each row's payload; it is not asserted here. No comparison harness, consumer output helper internals or generated result files were inspected. The original model can prepare actual values even when `through` is about to fail; the desk model validates the preparation's shape and price parts, not its resource use. Rows later in the cases text may already be in the input snapshot, but their JSON objects/model invocations and output writes are not reached after the first failure.

## Boundaries and counted experiments

**INFERENCE.** In a chosen roster order, let position (i) start at one and let (p=i-1), the number of legitimate earlier rows. A malformed JSON input cannot reach its ID guard; a preceding-ID replacement fails that guard before the model; `through=0` cannot reach funding choice; invalid funding cannot reach transaction replay or either writer. All four therefore leave (p,p,p) logical requests, expected answers and trace members. An exception immediately before request write has the same counts after completing the current row model. An exception immediately before expected write leaves (p+1,p,p). The model assumes the stipulated failed write adds no content and cleanup preserves previous logical calls, not any particular physical flush result.

**INFERENCE.** A derivation-only failure after all pair writes leaves all 84 IDs on each side, and 84 in memory, but no returned `EXPECTED 84` or generator status 0. The chosen derivation content failure is after an ordinary `w` open and before any content. Thus it leaves a new empty (or newly truncated) derivation in the abstraction. Failure at the open, or earlier in the row loop, does not truncate an unrelated prior derivation. A real `write_text` failure could occur somewhere else, leave partial bytes, or raise on close; those are not given a no-content guarantee. The pinned call to `Path.write_text` is visible; ordinary create/truncate and context cleanup are library-contract assumptions. The exceptional generator path is recorded as **no normal return**, not a fabricated return code; an ordinary Python CLI with an uncaught exception normally exits nonzero. No exact stderr or host exit status was measured.

| Panel | Cases | Verified outcome |
|---|---:|---|
| Three row edits at every position, one prior-ID edit after the first, separately forward/reverse | 670 | 168 JSON, 168 funding-selection, 168 funding-prefix and 166 duplicate refusals; matching earlier IDs, no derivation write or generator marker |
| Before request write / before expected write in forward order | 168 | 84 equal prefixes; 84 request prefixes one row ahead |
| Derivation content interruption after completed rows, previously absent file | 1 | Full pair; opened empty derivation; no generator marker |
| Both healthy orders, empty | 3 | Two `EXPECTED 84` and exit 0; one fresh empty derivation, `EXPECTED 0` and exit 2 |
| Preexisting request/expected separately; stale derivation under four outcomes | 6 | See below |
| **Primary cases** | **848** | **3 normal exit 0, 1 normal exit 2, 844 exceptional paths** |
| Proposed evidence-check controls | 9 | One positive, eight distinct negatives, including matched reorder and duplicate streams |
| Maximum over primary traces | 431 actions | Limits: 900 labelled scenarios including controls, 84 rows, 512 abstract actions; no cap reached |

**SOURCE (executed author output).** 847 scenarios leave both path names present, but only 762 have equal known counts and matching ordered IDs. The hypothetical probe knows a new complete-row request prefix in 847 scenarios, gives exit zero in 837 and exit two in 10; one preexisting request has unknown contents. These are conditional projections, not probe invocations. Six cases have all 84 intended paired IDs; just three of those are normal generator successes. Eight derivation paths are present, only four fresh (the empty control is one). 759 matching ID pairs did not complete generation with exit zero; 750 of them have a positive hypothetical probe outcome. See `PREFIXES.json` for every scenario. The three modes for preexisting input are never actual file operations:

- **Preexisting request:** first exclusive open fails. Its unknown old contents are untouched; expected was never opened.
- **Preexisting expected:** a new empty request is opened and then closed when the second exclusive open fails. The existing expected file remains unknown and unmodified.
- **Preexisting derivation:** early malformed first row leaves old contents untouched; completed successful generation replaces them. A derivation-open interruption before truncation leaves old contents even with all 84 pairs. A before-content interruption after the `w` open leaves zero bytes in the model, not the old derivation. None of these failure variants has a generator marker.

## Separating witnesses

**SOURCE (executed author output for these finite models).** The first forward malformed row leaves two new empty paths, absent derivation and no `EXPECTED`. On forward row 2 invalid funding, both new files hold the sole earlier ID `structural.entry.exact`; a future probe would report `PROCESSED 1` and return 0. On the forward row-84 `through=0` failure, both files hold the first 83 IDs, ending at `all-table-rows`: the failure of the would-be `control.planted-wrong-price` row is not represented in the prefix. On reverse row 84 preceded by matching ID `structural.entry.one-less`, duplicate rejection likewise retains the first 83 reverse IDs, not 84. On before-expected-write at original position 84, the full request's hypothetical `PROCESSED 84` agrees with the planned count but expected is one row short. On a derivation-only failure, even full paired IDs and an existing derivation path are insufficient.

| Check that is too weak | Witness that passes it without complete evidence |
|---|---|
| Both output paths exist | Malformed first row leaves two new empty files. |
| Request and expected counts match | Invalid funding at row 2 leaves one row on each side. |
| Ordered IDs agree across only those two files | Duplicate at reverse row 84 leaves matching 83-item lists. |
| Probe exit zero and positive processed count | The one-row prefix has both under ordinary replay assumptions. |
| Probe exit zero and the full planned count | Before expected write at row 84 gives the probe all 84 requests, but only 83 answers were written to expected. |
| Both streams match the full planned IDs | Derivation content failure follows all 84 pairs but withholds the generator marker. |
| Derivation merely exists, or has matching case names | Preexisting stale file survives early failure; a hypothetical stale file with all current names still lacks run provenance. |
| All streams match one another and have 84 rows | Synthetic, same-size reorder and duplicate controls agree across streams but fail comparison with the independent ordered plan. |

## Replay and proposed check

**SOURCE (author execution).** `check_prefixes.py` compares an explicit event/sink model against prefix formulas; both share the publicly bound roster, abstract phase names and a projection formatter, not transition logic. Rotating the roster is not used: the reverse control is the complete reverse of the official order, and edits are by that order's position. Parsing uses independent standard-library JSON, never an import of the oracle. The before-write cases stop the symbolic calls, not an actual file object. Per-row actions abstract decode plus uniqueness guard together and model including preparation together; `PREFIXES.json` has exact first-failure phase, explicit modeled row positions and source rows not visited. `audit_prefixes.py` read the export alone, rebuilt ordered-prefix joins and counts, and checked all rows, 20 trace lengths and nine validator controls. Exact replay of the JSON also passed. See `RUN_LOG.txt`; separately run the recorded commands under the same ceiling.

**PROPOSED.** Independently bind the intended case plan, receipt of generator and probe completion, both ordered output streams and a fresh, bound derivation to the same completed run. Verify exact results per ID, not only absence of mismatches on the prefix, and do not admit empty completion as a pass for this 84-case plan. `INDEPENDENT_CHECK.md` states what each premise would require and where this bounded check stops. No installation, harness change, production certification or assertion of native correctness.
