**SEALED for source inspection and the frozen synthetic panel.** A returned `PROCESSED n` call comes after the answer callback, explicit flush and normal answer close returned in these five callers. It is not a success test on its own: zero rows prints `PROCESSED 0` and requests exit 2, and a marker fault can request exit 2 after all answer rows have flushed and normally closed. Checked 180/180 symbolic paths and 1,260 mutation comparisons, without a search cap. No native probe, disk fault or durable publication was tested.

## Source and exact boundaries

**SOURCE.** The six files in `INPUT_BINDINGS.json` were read as text at LoomLang `554bea9417426cbcedfb2d0117e2b274058d5a66`. All source locations below are under `compiler/src/`.

The shared `probe_output.ml:3–13` helper opens the answer at line 4 **outside** its `try`. Lines 5–9 protect the callback, explicit `flush` and normal `close_out`, in that order. Its exception branch records the current raw backtrace, tries `close_out_noerr`, then raises the original exception with the saved backtrace. Thus failed answer open does not enter that branch; failed normal close does. In the latter case the cleanup call is a separate attempt, not a report of a second copy of the first exception. The design explicitly guards the saved exception/backtrace across cleanup, conditional on the no-error cleanup contract. A saved raw backtrace can be empty; this is not a claim that any trace is printed or recording is enabled.

| Caller | Request and answer boundaries | Per-row sequence and successful-loop boundary | Marker, zero rule and outer handler |
|---|---|---|---|
| `natural_probe.ml` | Initial request `open_in_bin` at 75; `Fun.protect` and explicit `close_in_noerr` finalizer at 76; answer helper at 78 | `input_row` 45–62, per-row answer and `output_string` 80–82, then `incr count` 83; end-of-file at 84 ends the loop. The exception alternative is on evaluation of the match scrutinee, not an instruction to swallow an answer or write error. | At 86–87 marker and status are **inside** the input protection after the answer helper; finalizer runs before return to 89–96 (handler and exit), including if marker raises. |
| `reader_probe.ml` | Request `In_channel.with_open_bin` 154 encloses answer helper 155–161 | `input_line` 157, request split/check 143–148, answer before write 149–150, then increment 151; `None` 159 ends the loop. | 162–163 after the request wrapper returns; handler and exit 165–173. |
| `checker_probe.ml` | Request wrapper 116 encloses answer helper 117–131 | `input_line` 119–121, request shape/answer/format write 122–127, then increment 128; `None` 120 ends the loop. | 132–133 after the request wrapper returns; handler and exit 135–142. |
| `eval_probe.ml` | Request wrapper 193 encloses answer helper 194–209 | `input_line` 195–197, primitives or frame answer then format write 198–206, then increment 207; `None` 196 ends the loop. | 210–211 after the request wrapper returns; handler and exit 213–219. |
| `meter_probe.ml` | Request wrapper 131 encloses answer helper 132–146 | `input_line` 134–136, `trace` request/fault parameter/answer and format write 137–142, then increment 143; `None` 135 ends the loop. | 147–148 after the request wrapper returns; handler and exit 150–157. |

**SOURCE.** All markers use `Printf.printf "PROCESSED %d\n%!" !count`. Each top-level handler explicitly matches `Invalid_argument`, `Sys_error`, and `Failure`, emits `ERROR` with only the message via `Printf.eprintf`, and selects 2. The explicit `exit` follows that expression. An exception raised by the handler's own reporting is not caught by the same handler; its resulting process behavior is outside this panel. No status for an arbitrary uncaught exception is inferred.

**SOURCE.** Secondary inputs belong to answer computation, not the outer request stream. Reader answer uses a bytes-file scope or delegates through `R.read_file` (113–122); checker answer delegates through `Input.read_file` (103–112); eval opens a case source in 93 or 159. Those bodies were not invoked. Ordinary refusals or stops can be formatted as a successful row: checker 109–112, reader 119–122, eval 125–136 and 164–189, and meter 104–125. In particular meter's explicit `Callback_fault` conversion at 118 does not by itself abort a row. Do not count a formatted refusal as a write error.

**INFERENCE from source order and stated library contracts.** For the four `In_channel.with_open_bin` callers, source alone proves the boundary: the wrapper must return before the marker attempt. The model treats its input cleanup as scoped and an ordinary cleanup as preserving the original error; the implementation of that library wrapper was not inspected. The natural caller names its input finalizer: the model uses the usual `Fun.protect` finally contract and the no-throw `close_in_noerr` contract, and puts that finalizer after the marker attempt on the successful-answer path, even when the marker fails. These are not claims about input-close failure internals. If request open fails in natural, its count cell is not yet created; the fault-time count in the table is null, not a stored zero.

## What the count can and cannot establish

**INFERENCE.** If the marker call was reached, all preceding logical answer row actions returned, including final explicit flush and normal close. The counter is incremented after each write call returns, not when a row is merely selected or computed. With ordinary, distinct input and answer paths, the logical answer for those requests is complete in the model. A returned marker call includes the requested stdout flush (the `%!` directive); it does not certify a reader received it, that exit completed, or that the file reached durable storage. A failed marker call can already have written some bytes, so “not known completed” is not “no bytes appeared.”

**INFERENCE.** After a write/answer/flush/close fault, the fact that cleanup returned (including a suppressed internal error) does **not** establish a completed answer. For failed close, the prior explicit flush is known to have returned, but normal close is not. After failed open no usable channel was returned, not necessarily “the file was never created.” After a row fault even the exact answer prefix on disk is unknown. Successful write calls, bytes present, and persistent/distributed delivery are distinct. Keep a healthy zero selection (`PROCESSED 0`, status 2, no ERROR) separate from a reporting failure (`ERROR`, status 2, no known returned marker) and a positive clean run (status 0 after marker return).

## Executed panel

**SOURCE (new author evidence only).** `FIXTURES.json` lists the exact symbolic labels, boundaries and two row-2 exception recipes per caller. `check_completion.py` supplies two derivations: a nested scope/exception interpreter with a mutable count, and a position-based event specification which computes row/flush/close frontiers before assembling event segments. They share labels, input records and the six-file reading, not control flow or mutable state. `COMPLETION.json` records each ordered trace, count at first fault, write returns, flush/close status, marker attempt and return counts, both escape boundaries, cleanup, backtrace action, diagnostics and explicit exit request. `RUN_LOG.txt` records Python 3.12.16, commands, limits and actual UTC times. Pinned bytes were fetched by the GitHub file connector into a separate public snapshot (no checkout or repository code run), then checked for SHA-256 and Git blob identity.

| Quantity | Executed result |
|---|---:|
| Cases per caller | 36 |
| Two-derivation matches | 180/180 |
| Clean / initial request-open / answer-open | 15 / 15 / 15 |
| Write / final flush / normal close / marker faults | 40 / 30 / 30 / 15 |
| Malformed row / answer-stage exception, each after one good row | 10 / 10 |
| Answer cleanup calls / suppressed second errors | 120 / 60 |
| Marker attempts / known returned | 30 / 15 |
| Explicit exit requests 0 / 2 | 10 / 170 |
| Highest trace length, baseline / altered | 35 / 37 (limit 40) |
| Altered-rule comparisons | 1,260 (7 × 180) |

**INFERENCE.** The count of 170 includes all clean zero selections; it is not a count of 170 primary exceptions. A marker fault changes knowledge about stdout even though normal answer closure is retained. Cleanup variants retain the same primary error label and outer error text in all matched protected failures. All five answer handlers preserve the call boundary; this is not a whole-repository caller inventory.

## Sensitivity and remaining proof obligations

**SOURCE (new author evidence).** The six requested planted changes plus loss of the saved-backtrace path were each tested against the complete schedule. `WITNESSES.md` gives the smallest witnesses and calls out stronger examples when a difference is only seen internally. The external comparison is the trivalent marker knowledge (completed count or unknown), expected diagnostic text and explicit exit code under reporting assumptions; it is not recovery of an external byte stream. Early count increment and omitted saved-backtrace changed 120 traces apiece and changed zero such public projections. Holding a marker until after close is distinguishable on modeled close faults, even though successful runs can have the same public marker either way.

**PROPOSED.** A stricter future test should attach a row/site-labelled event at successful write return and at increment and keep a portable comparison of the original throw site and rethrow under cleanup. An output-completion test should separately record the final explicit flush return, normal answer close return and completed stdout report. It should avoid using a generic exit-2 observation as proof of any specific stage. Neither a deployed I/O failure nor a general driver recovery or physical persistence guarantee was established here. No source change, native acceptance, or installation is proposed.
