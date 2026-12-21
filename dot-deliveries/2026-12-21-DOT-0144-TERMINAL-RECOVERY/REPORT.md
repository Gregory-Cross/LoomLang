# DOT-0144: Terminal report recovery

**Verdict: PASS for the bounded author model.** The hand table and separate
exception-transition model agreed on all 116 labelled paths and 628 modeled
calls. Six incorrect models were rejected. The 16 supplied descriptors map
to 10 distinct path shapes; the other 106 have no supplied descriptor.
No production defect was found in the scoped handler tree. This is not an
OCaml execution, runtime fault test, independent review, or installation.

**SOURCE.** Public commit `928720a550f0a51cc93b88a417163b16562f5a94`, with all six
raw blobs verified before use. Locations below refer to that commit. The source
of the last part of the reporting contract is `compiler/DRIVER.md:23–25,41,45`.
The driver source, not the prose contract or a fixture name, selects the actual
handler. The model begins after `invoke` has returned a result or the invocation
handler has obtained a tool-error outcome. It changes no Loom sort, theory or
carrier.

## What each handler protects

**SOURCE.**

1. **Invocation and fault selection** (`compiler/src/driver.ml:49–83,110–151`).
   The context and phase reference are made before `try invoke`. `invoke`
   advances the phase from `invocation` to `read`, `check`, `evaluate` and
   (after successful evaluation, before value rendering) `report`. The
   `invoke` handler calls `external_error !phase`. That function passes a
   `Source_fault` through, classifies memory and stack exceptions by phase,
   and classifies remaining exceptions as internal with the text from
   `Printexc.to_string`. `fault` builds a fresh `Tool_error` with the facts in
   lines 77–83 and the code selected by `compiler/src/reader.ml:41–50`. In
   particular source I/O keeps `operation` and `system_error`, without an
   extra phase fact. A failure inside this handler, or before the `invoke`
   try, would escape to the outer handler; these starts are outside this trial.
2. **Primary encoding** (`driver.ml:152–155`). Its `try` surrounds the primary
   encode and selection of its status and `recovering=false`, not stdout.
   Its handler builds `external_error "report" exn` and then encodes it once
   with `recovering=true`. Neither operation in that handler is protected
   by its own `try`. If both succeed, the resulting detailed report still
   goes to **stdout**. The fixed `"report"` wins over the invocation phase.
3. **Primary or recovering stdout** (`driver.ml:145–147,156–165`). A write is
   one modeled operation covering binary-mode selection, the report string,
   LF, and flush. The `try` also surrounds `exit_code status` (a status
   lookup, `compiler/src/run_record.ml:70`). The precise catch is
   `with exn when not recovering`. Only an ordinary stdout failure enters
   that handler. `Sys_error m` becomes `tool.report_io` with
   `operation="write"` and the exact `system_error=m`; other exceptions go
   via `external_error "report"`. The handler constructs the new outcome,
   encodes it, writes to **stderr**, and returns exit 4 on success. A fault
   in any of those handler operations escapes instead of re-entering the
   handler. If stdout throws while `recovering=true`, the guard is false
   and the original write exception escapes without a new detailed outcome.
4. **Outer handler and exit** (`driver.ml:167–177`). The outer `try` covers the
   pre-main signal setup and `exit_without_hooks (main Sys.argv)`. A regular
   return from `main` invokes the raw nonreturning exit; it does not run the
   outer handler. On an escaping exception the outer handler attempts
   `write_report stderr "loom-b: report unavailable"` once, catches and
   ignores any exception from that attempt, then invokes
   `exit_without_hooks 4`. The declaration names `caml_sys_exit`; this is not
   `Stdlib.exit` and there is no further report encoding. The catch around
   the terminal write does not wrap the raw exit. The exact completed
   diagnostic ends in one LF.

**SOURCE.** Detailed recovery uses the same context and fresh outcome defaults.
`compiler/src/run_record.ml:38–70,97–125` shows the distinction: available
source identity, effective limits and meter accounting are read from the
context, while a freshly built fault has no old value, invoice or location
and has its own facts. The prior result's facts are not merged into those of
the fault. The synthetic projection keeps a context label and the facts, not
the report's JSON layout, accounting encoding, or value representation.

**INFERENCE (smallest separating pair).** Hold the returned start and eventual
stdout fault class constant. With successful primary encoding, stdout throws
while not recovering and the structured stderr path is enabled. With only a
primary encoder fault added and successful detailed encoding, stdout throws
while recovering and goes directly to static stderr. The latter is not a
second `tool.report_io` attempt. For example, the matrix paths
`returned/stdout-sys/recover` and `returned/encode-stack/write/terminal-ok`
exhibit the two control shapes. The second injected exception is deliberately
synthetic in the matrix, not a claim about the OS exception produced in the
existing stack fixture.

## Hand table and finite comparison

**INFERENCE.** Each start is distinct even when later detailed reports share a
code and phase:

| Already-obtained outcome | Representative primary code | Origin phase | Exit after normal stdout |
|---|---|---|---:|
| returned | `value.returned` | report | 0 |
| refused | `read.character` (the descriptor's `#`, code point 35) | read | 3 |
| out_of_fuel | `fuel.insufficient` (the descriptor's entry stop) | evaluate | 2 |
| tool_error | `tool.host_memory` (hash-complete setup example) | read | 4 |

For each start, let `P` be primary encode, `W` primary stdout, `D` detailed
construction, `E` detailed encode, `V` detailed write, `S` static stderr
write, and `X(n)` raw exit. Each is one modeled call; `!` means it throws:

| First fault or normal case | Ordered prefix | Detail code and available facts if built | Detail channel |
|---|---|---|---|
| None | `P, W, X(original)` | None | None |
| Primary encode `Out_of_memory` | `P!` | `tool.host_memory`, `phase=report` | stdout |
| Primary encode `Stack_overflow` | `P!` | `tool.host_stack`, `phase=report` | stdout |
| Normal stdout `Sys_error m` | `P, W!` | `tool.report_io`, `operation=write`, exact `system_error=m`; no phase fact | stderr |
| Normal stdout generic | `P, W!` | `tool.internal_error`, `phase=report` and stipulated printed `reason` | stderr |

The four fault prefixes each have seven tails: `D,E,V,X(4)`; or
`D!`, `D,E!`, or `D,E,V!`, each followed by `S,X(4)` or `S!,X(4)`.
Use a distinct synthetic second exception by reached site and first lane. A
failing `D` has no built detailed outcome; failed `E` has no reached detailed
write. No report facts are serialized by `S`. The model treats stdout's generic
exception as neither the I/O special case nor an invocation wrapper, memory, or
stack exception. Its rendered text is stipulated, not computed through OCaml.
The four supplied synthetic OS messages are distinct and include quote and
backslash characters as logical strings.

[DECISION-TABLE.json](DECISION-TABLE.json) is the hand-written recipe; its
interpreter does not execute exception handlers. [check_recovery.py](check_recovery.py)
also runs a separate model with nested exception scopes, injections consumed
only at reached calls, and a nonreturning exit sentinel. The two views compare
ordered attempts, phases, report facts and context, channels, write effects,
static content including LF, completion and exit. They share the injected
inputs and projection vocabulary, not transition selection. The Python
"phase" field on calls identifies an operation stage; it is not a public
phase fact. A build fault records the attempted operation and fault but does
not claim the detailed outcome was obtained.

**Actual author evidence.** 4 × (1 + 4 × (1 + 3 × 2)) = 116 distinct inputs,
29 per start, all planned injections reached. There were 4 original report
completions, 16 detailed completions, 48 completed static writes and 48
failed static writes. Exit counts are 1 at 0, 1 at 2, 1 at 3 and 113 at 4.
Of the 628 modeled calls, 116 were primary encodes, 60 primary writes, 112
detailed constructions, 80 detailed encodes, 48 detailed writes, 96 terminal
writes and 116 raw exits. Maxima per correct path were 7 calls, 2 encodes and
3 writes, including the terminal write. Each of the four detailed codes had
20 completed constructions; available OS messages and generic reasons were
compared wherever their detailed outcome was built. No case was capped.

| Rejected wrong model | Different paths | Discriminating case / first mismatch |
|---|---:|---|
| Retry recovering stdout failure | 16 | `returned/encode-stack/write/terminal-ok`: call 5 constructs again instead of terminal write |
| Lose the OS error message | 20 | `returned/stdout-sys/recover`: call 3 loses the report fact |
| Send the detail to stdout after ordinary stdout fails | 24 | `returned/stdout-sys/recover`: call 5 has the wrong channel |
| Attempt a third encoding | 64 | `returned/encode-oom/encode/terminal-ok`: call 4 encodes instead of terminal write |
| Run exit hooks on the terminal path | 96 | `returned/encode-oom/build/terminal-ok`: extra hook call instead of raw exit at call 4 |
| Change exit on terminal stderr failure | 48 | `returned/encode-oom/build/terminal-fail`: call 4 exits with a different code |

The initial hand-table run rejected one copied suffix: its
`encode/terminal-fail` cell tried to advance to an unscheduled detailed
write instead of stopping at encoding. The corrected cell follows the source
scope in both lanes; the exception-transition model did not change. The
pre-run hashes, failure and correction are recorded in [CHECK.log](CHECK.log).
[PREDICTIONS.md](PREDICTIONS.md) states the predicted counts and separators.
The successful check and serial byte replay agreed on all three generated
outputs. [RECOVERY.json](RECOVERY.json) contains all path results;
[SYNTHETIC-FIXTURES.jsonl](SYNTHETIC-FIXTURES.jsonl) contains their injections.

## Existing fixture coverage and its limits

**SOURCE.** `compiler/fixtures/driver/report_faults.ml:1–11` describes a test
prefix and a separate append-only trace. The descriptor is the expected
evidence, not a run receipt. Use `report_faults.ml` lines below as prefix
locations and `report-faults.jsonl` line numbers as row IDs. For external
unwritability the premise must be arranged by a harness; it is not
implemented by the healthy prefix. The prefix does not instrument
`fault`/`outcome` construction, all writes, or the exit primitive.

| Row and fixture | Premise, site and trace visibility | Expected final completion / exit |
|---|---|---|
| 1 `fault.healthy` | Healthy return. Hash and primary encode entries (`41–64`); no write trace. | Primary stdout / 0 |
| 2 `fault.encode-once` | First encode raises memory fault (`55–56`); two encode entries. | Detailed stdout / 4 |
| 3 `fault.encode-persistent-return` | Returned; both encodes throw (`55`). | Static stderr / 4 |
| 4 `fault.encode-persistent-fuel` | Valid source and fuel zero; both encodes throw (`55`). Trace starts from `fuel.insufficient`. | Static stderr / 4 |
| 5 `fault.encode-persistent-refusal` | `#` reader refusal precedes fuel; both encodes throw (`55`). Trace starts from `read.character`. | Static stderr / 4 |
| 6 `fault.stderr-encoder` | External stdout `Sys_error`; prefix throws on the `tool.report_io` encode by code (`58`), not by channel. No detailed write reached. | Static stderr / 4 |
| 7 `fault.both-streams-unwritable` | External stdout and both stderr write failures; healthy prefix only logs hash/encodes. | No completed write, expected empty stderr capture / 4 |
| 8 `fault.hash-complete` | Setup: EOF, known 13-byte size, hash wrapper throws (`41–46`) before digest assignment. Only a primary encode. | Tool error stdout / 4 |
| 9 `fault.hash-empty` | Setup: same wrapper, known size 0, not null. Only a primary encode. | Tool error stdout / 4 |
| 10 `fault.stdout-recovers` | Real stdout flush must throw; wrapper logs and rethrows (`66–77`). Real stderr flush is logged, then requires `stdout-restored` on stdin. | Detailed stderr / 4 |
| 11 `fault.encode-once-stdout-unwritable` | First encode stack fault (`57`), second encode explicitly logged as successful (`60–63`), then externally broken stdout. No trace of that failed write. | Static stderr / 4 |
| 12 `fault.stdout-unwritable` | Externally broken primary stdout, healthy prefix; `tool.report_io` encode trace, no write trace. | Detailed stderr / 4 |
| 13 `fault.eof-length.incomplete` | Setup: read 5, then memory fault before EOF (`15–29`). No size/digest publication or hash entry. | Tool error stdout / 4 |
| 14 `fault.eof-length.copy` | Setup: read 5,5,3 then EOF; `Buffer.contents` faults (`31–39`), after length publication (`driver.ml:64–66`), before hash. | Tool error stdout / 4 |
| 15 `fault.write-sentinel` | Prefix stdout `output_string` throws the sentinel before delegating (`79–86`); message traced and expected verbatim. | Detailed stderr / 4 |
| 16 `fault.open-sentinel` | Setup: prefix logs exact supplied path as byte hex then throws at open (`88–95`); driver `Source_fault` retains open operation and message. | Tool error stdout / 4 |

**INFERENCE.** [FIXTURE-OVERLAY.json](FIXTURE-OVERLAY.json) lists all 16 mappings,
their exact descriptor traces, expected facts and exits, and all 106 absent
IDs. "Covered" means structural overlap, not descriptor execution, exact
synthetic exception identity, wire equality, or known harness behavior. The
five setup faults precede reporting and share the normal tool-error shape; row
16 is `tool.source_io`, unlike the model's representative `tool.host_memory`.
A missing suffix in this overlay means absent from the supplied descriptor
list, not absent from the repository or impossible in the implementation.
In particular there is no detailed-construction fault, no generic first
stdout fault, and no reporting-failure case starting from an already-obtained
tool error in these descriptors. Row 7 is the only overlap with a throwing
terminal write, under its external premise; empty stderr cannot establish
that the terminal write was attempted. Row 10 does not make stdout unwritable
itself, and a broken handshake could throw **after** stderr flush; its stated
successful handshake excludes that alternate. The row distinguishes real
flush/restore ordering, not direct invocation of the raw-exit primitive.

**Attempted operations are not bytes.** A completed abstract report denotes
the final channel and a logical report, not measured JSON bytes. Static
success records exactly `"loom-b: report unavailable\n"`, including LF.
The same literal is intended on a terminal attempt that throws, but bytes
are unknown for any throwing write, and a null completion is not a claim
that the actual stream was empty. Binary mode, newline and flush are not
separate modeled sites. The checker does not model byte transport, buffering,
signals, JSON layout or actual exhaustion.

**PROPOSED.** If another bounded reporting fixture is approved, start with a
detailed-construction refusal in each handler and an independent call marker
at the terminal stderr boundary. Entry/return markers for construction and
stderr writes, distinct from observed stream bytes, would distinguish
unreached calls, calls that threw, and calls that completed. An explicit
exit/hook marker would distinguish raw exit from hook-running exit with the
same final code. Exact OS text in a completed detailed report needs a distinct
sentinel and a report-fact observation; it cannot be established from the
encode code or process status alone. Consider clarifying `DRIVER.md:41` that
OS text is retained when a normal stdout failure completes detailed recovery,
not when the false guard or a second fault reduces the output to static
stderr. No source, tool or fixture change is proposed as already adopted.

## Reproduction and review scope

Public input verification was a no-checkout clone followed by raw
`git show` piped to `sha256sum` for each allowed blob (see
[SOURCE-CHECK.log](SOURCE-CHECK.log)). Only the stipulated public repository
blobs were read, with OCaml source and prefix read as text. No unlisted
imports, captures, runtime binaries or
fixture runner were consulted or executed. The checker only consumes the
bound public descriptor on stdin and its own table/map, using Python standard
library modules on Linux. Run from this delivery directory with an adjacent
verified no-checkout public clone named `public`:

```bash
set -o pipefail
pin=928720a550f0a51cc93b88a417163b16562f5a94
git -C ../public show "$pin:compiler/fixtures/driver/report-faults.jsonl" |
  timeout 15s prlimit --as=1073741824:1073741824 --cpu=8:8 -- python -B check_recovery.py
git -C ../public show "$pin:compiler/fixtures/driver/report-faults.jsonl" |
  timeout 15s prlimit --as=1073741824:1073741824 --cpu=8:8 -- python -B check_recovery.py --verify-output
```

The first command writes the three generated artifacts in this directory; the
second compares their bytes without writing. For read-only replay use the
second command only. The 1 GiB address-space cap and 8 s CPU cap are checked by
the script, with a separate 15 s wall limit. It bounds descriptor and table
input sizes to 64 KiB each, generated artifacts to 1 MiB each, fixture rows to
16, and modeled calls to 24 per path. Each successful run compares 116 base
paths plus 696 sequential mutant paths and maps all 16 descriptors.
Clocked command status, versions and output digests are in `CHECK.log`.
Tool versions observed: Python 3.12.16, git 2.56.1, util-linux prlimit 2.41.5
and GNU coreutils timeout/sha256sum 9.7. An internal desk cross-check
separately derived the handler scopes, descriptor classes and counts. This and
the replay are author evidence only.

**NOT RUN:** native and repository execution, all actual fixture stream
arrangements, resource or signal faults, and independent review. Independent
reviewer availability and independence were not verified and no review was
routed. A future independent reviewer can derive the handler tree from
`driver.ml:145–177`, compare all labelled returned bytes in `RECOVERY.json`
and the full overlay against the six bound inputs, and check the terminal raw
exit on both stderr results without running the author script or the prefix.
