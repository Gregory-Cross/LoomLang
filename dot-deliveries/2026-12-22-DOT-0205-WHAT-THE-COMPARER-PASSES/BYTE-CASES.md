# Byte and normal-terminal cases (desk reasoning only)

**INFERENCE.** These are benign abstract control categories, not concrete byte payloads, live fixtures or actual tests. For healthy distinct-output cases below, "difference" means first observed unequal position; establishing a mismatch additionally requires the independent premises in SC 549–558, 621–629. The complete stream/receipt checks must still pass for agreement. Abbreviations as in STATES.md. A refuted equality can be a definite checked byte difference even if later observations are incomplete (OBSERVATION.md 37, 47), but capture/attribution limitations must not be hidden.

| Case | Predicted local result | SOURCE | Notes |
|---|---|---|---|
| Complete identical finite result streams, natural zero, all other evidence complete | Agreement | SC 315–362, 409–452, 618–631 | All evidence predicates, cleanup required. |
| First byte differs | First `bytes differ`, offset zero | SC 248–254, 298–307 | Subject to checked-image/reference and guard qualifications. |
| Last emitted byte differs in complete rows | First `bytes differ` at last unequal position, or length difference if framing differs | SC 248–254, 298–307, 327–335 | Difference measured in exact byte offsets, not characters. |
| Equal bytes but split into different read chunks | Same reassembled record sequence | SC 116–130 | Exact equality otherwise unchanged. |
| Byte mismatch across a read boundary | First unequal byte of reconstructed row | SC 116–130, 248–254 | Chunk boundaries do not reset offset. |
| Image writes more records after actual ref EOF | Missing-byte witness on shorter ref side | SC 298–304, 331–335, 582–588 | Missing bytes count only if ref normal end attested. |
| Ref writes more after image EOF | Missing-byte witness on shorter image side | SC 298–304, 331–335, 582–588 | Image normal-end certificate needed, incl full launch evidence. |
| One side appears shorter but continues later | Wait, or incomplete if deadline | SC 103–109, 315–325 | Queue empty not EOF. |
| Ref or image stops in the middle of shorter last row | Tail yielded only after EOF; missing/different witness as appropriate | SC 110–115, 331–335 | Failed normal completion cannot prove missing bytes. |
| Both identical last row missing LF | Incomplete, record without LF | SC 208–209, 355–359 | Same truncated text does not earn agreement. |
| Exactly one stream missing LF under normal terminal evidence | Different length or two different present bytes | SC 110–115, 248–254, 331–335 | Need normal shorter side when length-based. |
| Both output empty | Incomplete, no final record | SC 351–354, 245 | Empty output not complete result. |
| Exactly one output empty, natural end known | Missing bytes on empty side | SC 298–304, 331–335, 582–588 | Compiled/regular output contract still needed to attribute mismatch. |
| Shared complete pre-entry report with no private event | Incomplete for streaming positive-result proof | SC 223–224, 440; PI 58–68 | Legitimate pre-entry report can be exit 0; streaming comparator is scoped to complete returned result, not frozen row verdict. |
| Identical semantic allowance/work cut result stream | Incomplete for streaming positive-result proof | SC 235–237, 440; AC 542–550 | A semantic or resource stop is distinguished from returned agreement; this is conservative narrower scope. |
| Same bytes and differing own exit codes | Incomplete, no first byte difference, exit evidence fails | SC 418,430,618–631 | Does not produce agreement, nor a proof of program crash solely from unequal exit. |
| Different bytes and reference exits with tool error | Incomplete, `not_counted` reference not naturally zero | SC 549–558, 625–629; PI 68 | Prefix voided under source contract. |
| Different bytes, ref natural zero, checked image later stops unexpectedly | Difference may be established, subject to explicit mismatch qualifiers | SC 549–558, 621–629 | Earlier actual unequal bytes remain evidence; unknown future data does not erase them. |
| Candidate image stack/memory stop row differs from paid ref row | Incomplete until difference qualified; guard candidate label stops mismatch | SC 257–285, 336–350,556; O 41–49 | Shape matching is not independent permission/actual guard proof. |
| Equal stdout; nonempty reference stderr | Incomplete, missing empty reference diagnostic evidence | SC 417,618–631 | Same stdout does not prove a valid whole purchase. |
| Equal stdout; nonempty image stderr | Incomplete, missing empty image stderr evidence | SC 429,618–631 | Success standing requires empty stderr. |
| Reader raises or loses pipe | Incomplete unless separately qualified actual difference already obtained | SC 173–178,315–325,618–631 | Report capture failure and preserve prior evidence without extrapolating. |
| Reference stderr reader fails or cap reached | Incomplete for equality, diagnostic evidence missing | SC 594,416–417 | Imported Drainer behavior not reviewed; no live execution. |
| Reference stdin incomplete or writer error | Incomplete for positive equality | SC 181–194,413–414; PI 10 | Driver should refuse wrong-count input; full send evidence independently required. |
| Both stdout exactly permitted byte limit, EOF | No stdout size-cap failure from that fact alone | SC 154–162 | Reads one beyond remaining allowance to establish actual EOF; other predicates still required. |
| One stdout exceeds byte limit by one | Reader caps, incomplete absent qualified earlier actual byte difference | SC 154–162,173–178 | Cap is not itself a program error. |
| Record exactly permitted length including LF | Accepted length-wise | SC 120–129 | Other stream limits and ending grammar still apply. |
| Next record exceeds bound by one | Record byte limit End, incomplete absent qualified earlier difference | SC 120–123,317–325 | Partial prefix retained. |
| End-of-pipe arrives but process remains live | Pending until natural exit or deadline | SC 602–605 | Cannot be agreement based on EOF alone. |
| Child doesn't end before deadline | Incomplete unless earlier difference qualifies | SC 84–88,603–607,615–631 | Cleanup distinct; no equality because process missing. |
| Both sides end before deadline but final evidence observed afterward | Incomplete if final time check fails | SC 442,615–631 | Conservative timing sensitivity, not false mismatch. |
| Both complete matching output but live accounting unavailable | Incomplete | SC 365–386,434–436 | Complete byte equality alone insufficient. |
| Reference executable differs from pinned regular expectation | Incomplete harness failure before execute | SR 52–62, SC 700–709 | Pins validated before run. Runtime runner internals opaque. |
| Reference DLL binding wrong | Incomplete if supplied verifier refuses | SR 63–71; SC 700–709 | Dependence on supplied verifier; implementation not in input set. |
| Re-use already existing output folder | Setup error before receipt boundary | SC 671–678 | No permission to overwrite prior run, no verdict necessarily written. |
| Frozen reference output different from frozen hash/size yet ref and image outputs identical | Incomplete | SC 405–406,444–445,618–631 | Online mode has no corresponding frozen-answer arm (43–49); contract differs consciously. |
| Frozen comparison mismatch, image agrees with frozen at differing row | Incomplete, not_counted local frozen consistency | SC 535–558,626–629 | Local matching is not a claim entire image output equals frozen. |
| Both streams share incorrect private record contents, online mode | Byte equality is only about compared bytes; content error can remain outside checked semantics | SC 43–49,213–222,409–445 | Explicit online unchecked category. No false *byte* equality shown; no claim of independent semantic correctness. |
| Missing/invalid independent frozen terminal evidence | Streaming comparison does not check frozen terminal class or row floor | SC 52–57,674–680 | Not equivalent to AC frozen-row pass; report omission rather than pass those claims. |

**INFERENCE summary.** 39 desk categories above if counted as categories, not executed controls; no external fixtures read or actual schedule/OS behavior observed. Byte positions are computed by common-prefix length in `where` and accumulated complete-record size. No native failure or wrong release demonstrated. The caps are inclusive by their source inequalities; a cap or stopped process is not an established mismatch without distinct qualified byte evidence. The most important remaining question is the independent reference/launcher/receipt provenance and strict contract of which evidence a streaming mismatch claims, not how to induce one.

**PROPOSED.** For a reviewer, report the independent outcomes in separate columns: byte evidence (first unequal present byte or established missing byte; otherwise common extent), terminal/capture qualification, and comparison verdict. Preserve final timing and guard qualification, and attach ordinary successful-result or pre-entry/cut scope explicitly. No weakening of full positive-evidence checks.
