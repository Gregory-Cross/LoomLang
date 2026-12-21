# Card 0107 · Published record versus accepted tail

**Verdict: SYNTHETIC MATCH.** All 44 bounded cases matched the predictions. A record can be published and its debit committed before any output byte becomes visible. The M2-live-2 transport check distinguishes an incomplete tail from a complete line, but does not establish a matching prefix. With one earlier byte changed, our TP1 example still had 3 complete lines and passed generic transport; only 1 whole line matched and the TP1 helper refused it.

This is author evidence about the seven pinned inputs and synthetic returns. It is not an observed short write, a TP1 recording, a full comparer verdict, a protocol change, or grounds to close an open item.

## SOURCE · Order of effects and evidence

Paths and line numbers below refer to `compiler/m2/` at the exact commit in [INPUT_BINDINGS.json](INPUT_BINDINGS.json). All seven blob hashes matched before source inspection; [SOURCE-CHECK.log](SOURCE-CHECK.log) records the check.

| Source | What it fixes |
|---|---|
| `runtime/a1.h:56–61,67–85`; `runtime/a1_runtime.c:655–658` | The ready line carries data, length, and a failed flag. The run carries pending and fallback buffers, published and accepted counters, the sticky transport stop, and (in the observed build) current site and observation count. The run initializer sets the unspecified members to zero. |
| `runtime/a1_records.c:390,405,407–438` | A paid event's line already ends in LF. `a1_transport` refuses a failed line or stopped run at entry. It requests `min(remaining, 1048576)` bytes. In the ordinary branch `live_stdout(sent)` and `accepted += sent` precede the ordered tests `!ok`, `!sent`, `sent != amount`. A stopping call returns before increasing the loop offset, even if it reported a positive byte count. `finish_line` adds LF and increments `published` for a nonfailed buffer before calling transport. It frees that buffer. It sets a storage reason on failure only if neither an earlier fault nor a transport stop is present. |
| `runtime/a1_runtime.c:317–330,362–376,542–545,561–599,610–614` | Commit increments the paid prefix, moves the prepared record into `pending`, increments `published`, and posts the debit before the send. The sender selects pending if present; the non-pending branch increments publication itself. It clears pending after transport and a transport stop makes the step return false. No transport step undoes the paid accounting. |
| `machine/a1_emit.py:19–34,45–53,234–247,325–329,342–356`; `runtime/a1_runtime.c:496–501,719–734` | The TP1 action plan names record four. Emission derives the A1_SEND record, site, visit and frame flags from a bound twin row, with commit ordinal equal to record. At a matching pending record and offset zero the plant sets the stop **before** WriteFile, with `sent` initialized to zero. Only the additional paid-prefix, activation (frame plus CALL bit), site and visit match increments observation. This branch prints no U7 stderr. The runtime submits publication and stop to `live_transport`; in the corresponding build, observation 1 changes the incomplete runtime status to injected and the reason is record transport. The writer and reporting implementations beyond the shown calls are outside this input set. |
| `compare.py:9–16,254–263`; `a1_compare.py:139–157,196–205` | Thirteen counters, including `stdout_bytes`, have an unsigned 64-bit bound. Transport requires exact edition keys and exact byte-count agreement with its supplied stdout. M2-live-1 returns after that test. M2-live-2 also checks publication type/range and transport shape. `prefix` credits only consecutive equal LF-closed records, independently of child counters. |
| `a1_compare.py:8–9,159–187`; `machine/a1_emit.py:55–72` | TP1 binds the healthy byte stream, singleton zero-byte-write hook, supplied stdout byte binding, exact LF-closed prefix, and the next healthy line's canonical Commit identity. It then checks the exact diagnostic and exit, the observation plan, generic transport with the actual selected line length, and named M2-live-2 fields. The reported first checks below are those of these helpers, not the first detector of the entire comparer. |
| `a1_compare.py:299–359,361–385,415–431,448–483` | The outer comparer has separate evidence obligations, including termination/capture binding, selection, live evidence, and resource-stop checks. In particular an unattested launch does not gain a row pass because a child count agrees. None of that outer path was executed here. |

**SOURCE, standing.** `OPEN-ITEM.md:7–12` separates the frozen G2/M2-live-1 *prepared* child count (including LF even after failed send/flush) from independently verified received bytes. It leaves capture length unknown when not verified and keeps G2's equality check and historical verdicts. Lines 42 and 48 distinguish E1 coverage and E2 probes from a TP1 recording; K1 did not record TP1. Lines 126, 132 and 172 distinguish later TP2 and projection recordings from TP1; the documented TP2/projection release-order limit stands. The page is cited for standing only; none of its named evidence packages or captures was opened.

## INFERENCE · Chunk controls and the smallest separations

Start each case with a valid, ready, LF-terminated buffer and a clear stop flag. The carrier of this model is byte buffers, not a new Loom sort or theory. The 1-byte case is the deliberately empty LF-only transport control, not a valid JSON program record; these raw fixtures do not assert reader admission. The larger fixtures are quoted strings of the required lengths. The synthetic receiver takes exactly the bytes represented by each injected count; that premise is not inferred from the child counter, and the return pairs do not claim OS reachability.

Let `Q = 1,048,576`, `P` the bytes of earlier successful chunks, and `q` the current request. Five all-success controls have request vectors `[1]`, `[1048575]`, `[1048576]`, `[1048576,1]`, and `[1048576,1048576,1]`. Each ends with accepted equal to line length, 1 publication, 1 LF-complete line, 0 tail, no stop, and an open guard for a different valid line.

For every reached chunk below, the two zero modes have accepted total and tail `P`, increment 0, and first predicates `!ok` for **false,0**, `!sent` for **true,0**. **True,q-1** gives the rightmost two columns, with `sent != amount` first if `q > 1`, otherwise `!sent`. All 24 cuts have publication 1, 0 complete lines, no further eligible write, and no change to `off` at the failed check.

| Total line bytes | Cut chunk | P | q | Increment for true,q-1 | Accepted total and tail for true,q-1 |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 1 | 0 | 0 |
| 1,048,575 | 1 | 0 | 1,048,575 | 1,048,574 | 1,048,574 |
| 1,048,576 | 1 | 0 | 1,048,576 | 1,048,575 | 1,048,575 |
| 1,048,577 | 1 | 0 | 1,048,576 | 1,048,575 | 1,048,575 |
| 1,048,577 | 2 | 1,048,576 | 1 | 0 | 1,048,576 |
| 2,097,153 | 1 | 0 | 1,048,576 | 1,048,575 | 1,048,575 |
| 2,097,153 | 2 | 1,048,576 | 1,048,576 | 1,048,575 | 2,097,151 |
| 2,097,153 | 3 | 2,097,152 | 1 | 0 | 2,097,152 |

The smallest publication/count separator is a 1-byte LF and a zero-byte stop: `published=1`, `accepted=0`, no full line. The smallest two-request fixture is `Q+1`. After the first complete chunk, stopping on the final one-byte request leaves a tail of `Q` with no LF even though a whole write request succeeded. The cases retain both labelled true/zero modes at each 1-byte request. The 36 direct retry probes use a supplied ready buffer and the already-stopped state; they hit the entry guard before a write and change neither counter. They do not call `finish_line` again. That wrapper would check publication before reaching the guard if invoked on a fresh buffer after stop; it is not a retry permitted by this caller path.

## INFERENCE · Edition checks are not capture evidence

Let `C` be the number of LF bytes, `t` the bytes after the last LF or all supplied bytes if no LF, `p` publication count, and `D` the declared full failed-line length including LF. The raw helper gate is:

| Check | Decision in these controls |
|---|---|
| M2-live-1 supplied `stdout_bytes = len(out)` and exact keys | MATCH even where format metadata says an incomplete stop; no look at `C,t,p,D` in this helper. A prepared count instead of the accepted count refused all 24 stopped one-line cases at `accepted byte count`. No old edition's producer was run. |
| M2-live-2 `ok` | `p = C` and `t = 0` after the count and shape preconditions. The clean wrong-publication control refused at `complete transport`; Boolean publication refused at `publication count`. |
| M2-live-2 `failed` | `p = C + 1` and integer `D > t`. Holding all else fixed, `D=t` refused all 24 and `D=t+1` passed all 24. In the `Q+1` final-request cut this changes only the declaration from 1,048,576 to 1,048,577. Neither result proves where `D` or the supplied bytes came from. |
| Exact byte prefix | Changing an earlier byte can keep length, LF count, tail, and publication unchanged. Only matching bytes can advance the whole-record floor. Child and synthetic comparison byte bindings are kept separate. |

The other two edition key/count controls make M2-live-2 refuse a prepared count on a failed line and make the downgraded label with newer keys refuse at `live edition keys`. [TAILS.json](TAILS.json) gives all evaluated branches.

## INFERENCE · Separate four-record TP1 controls

The synthetic healthy stream is four records of 133 bytes each; its fourth commit has ordinal 4, site `d0.n3`, visit 1 and frame 1 in a non-call fixture. These selectors are fabricated for this test, not read from a frozen table. In the plant control, three successful writes supply 399 bytes. The fourth commit already gives paid prefix and publication 4. Its plant stops at offset 0 without calling WriteFile or `live_stdout`, advances accepted by 0, and increments observation 1. The helper returns `(4,133)`. The exact synthetic diagnostic is `m1 child: record transport\r\n` with integer exit 4 and declared conclusion `incomplete`.

The mutations below are separate supplied comparator controls, not additional claimed executions of the plant. Known lengths/digests are deliberately correct for the changed input where necessary to make the intended predicate the first discriminator.

| Control | Supplied bytes / LF / tail | Whole matched lines / bytes | Generic helper | First TP1 helper decision |
|---|---:|---:|---|---|
| Plant baseline | 399 / 3 / 0 | 3 / 399 | MATCH | MATCH |
| Only failed event visit changed in the bound healthy line | 399 / 3 / 0 | 3 / 399 | MATCH | `failed paid event` |
| One changed byte in line 2, with the supplied stdout binding refreshed, healthy unchanged | 399 / 3 / 0 | 1 / 133 | MATCH | `transport prefix`: fails healthy byte prefix, not LF count |
| Only live publication changed 4 to 3 | 399 / 3 / 0 | 3 / 399 | REFUSE | `failed transport` |
| One-byte tail, actual first intended byte of line 4 | 400 / 3 / 1 | 3 / 399 | MATCH | `transport prefix`: healthy starts with stdout, but stdout is not LF-closed |
| Only action point changed | 399 / 3 / 0 | 3 / 399 | MATCH | `transport observation plan` |
| Generic injected false/zero write, synthetic exit 3 | 399 / 3 / 0 | 3 / 399 | MATCH | `transport exit` |
| Only live subset status changed | 399 / 3 / 0 | 3 / 399 | MATCH | `TP1 live` |
| LF diagnostic instead of CRLF, with diagnostic binding refreshed | 399 / 3 / 0 | 3 / 399 | MATCH | `transport exit` |
| Hook accepted bytes changed to 1 | 399 / 3 / 0 | 3 / 399 | MATCH | `transport hook` |
| Wrong healthy binding | 399 / 3 / 0 | 3 / 399 | MATCH | `healthy binding` |

The one-byte tail is a generic synthetic short write, outside TP1: it goes through a writer return and records `live_stdout(1)` before stopping, where the plant takes no writer return at all. The generic false/zero case likewise goes through `live_stdout(0)`, has no plant observation, and can have the same stdout bytes and publication counters as the planted case. The supplied exit 3 is just a negative comparator input, not an assertion about the OS or installed child's exit mapping.

## INFERENCE · Executed checks and limits

- Predictions were written and hashed before any synthetic run. [PREDICTIONS.md](PREDICTIONS.md) and [RUN.log](RUN.log) bind the hypotheses, tool versions, exact commands, UTC boundaries and return statuses. Python 3.12.16 ran alone for each check, with a 1 GiB virtual-address-space limit and 30-second wall-clock limit. In-process limits were 96 cases, four records per case, 2,097,153 bytes per record, three chunks per record, and a 1 MiB ledger. No limit was reached.
- [check_tails.py](check_tails.py) emitted the deterministic ledger and reran the same model to match the exact returned bytes. There were **44 cases** (29 chunk cases, 4 edition controls, 11 TP1 controls), **83 injected writer return calls** in that model, **9 before-call plants**, **36** direct sticky-stop probes, **193** generic edition evaluations (**140 MATCH**, **53 predicted refusals**) and **11** isolated TP1 helper evaluations (**1 MATCH**, **10 predicted refusals**). Edition evaluations are metadata subchecks, not new raw fixture cases; nested helper calls are not separately added to that count.
- [crosscheck_tails.py](crosscheck_tails.py) does not import the main checker. It rebuilt each fixture a case at a time, derived requests by division and remainder rather than simulating a writer, and recomputed whole-prefix bytes from separate LF splits. It matched 44 ledger cases, including all 48 equality/plus-one decisions and all 11 TP1 byte floors. This is a second author check, not the designated independent review. A desk cross-check within the author team separately matched the 8 reachable positions and the strict tail and whole-prefix rules.
- To repeat from this delivery, run each separately: `(ulimit -v 1048576; timeout 30s python3 -I -B check_tails.py verify)`, then `(ulimit -v 1048576; timeout 30s python3 -I -B crosscheck_tails.py)`. The recorded emit command wrote only the deterministic JSON ledger, including per-call outcomes, recipes, record/stream lengths and SHA-256 values. The full-size fixture bytes are not included as files.
- **NOT RUN:** unlisted selection files, historical captures, launcher and outer comparer, any native or OS call, installed M1, stdin, live JSON parsing, construction and allocator failures, and designated independent review. The only decoded stdout is the small self-generated TP1 record for its synthetic event comparison. No native measurements, installation, owner decision, closure or change to the frozen protocol is claimed.

**PROPOSED evidence check, not a protocol change.** An outside reviewer can derive `[Q,1]` and its last-byte cut directly from the recurrence, then separately recompute the 399-byte TP1 prefix and change one earlier byte without moving any LF. Match the returned ledger's check names and byte digests without executing either author checker. If a real capture is ever in scope, keep the verified capture bytes distinct from publication and the child count.
