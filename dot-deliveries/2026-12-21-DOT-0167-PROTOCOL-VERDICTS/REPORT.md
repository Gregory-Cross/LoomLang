# SEALED: protocol verdicts are not just decoded equality

**INFERENCE (bounded author evidence).** The two desk models agreed on all
1,179 labelled records. All ten baselines passed. Of 1,169 changes, 77 passed and
52 more decoded to the exact expected object but failed a non-decoding gate.
Ordinary Python equality would admit 21 wrong-category labels, including both
supplied negative controls. Rewriting only the special string's quotation made
no semantic difference but failed the required byte check. No repository module,
probe, driver, or actual process launch was run.

## What was checked

**SOURCE.** Exact public input pin `554bea9417426cbcedfb2d0117e2b274058d5a66`;
SHA-256 bindings in [INPUT_BINDINGS.json](INPUT_BINDINGS.json).
[boundary_checks.py:20,90–97,140–164](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/boundary_checks.py#L90-L97)
selects named records and compares parsed JSON by equality of
`json.dumps(..., sort_keys=True)`, without sorting arrays. In its channel gate
the status must equal zero, stderr must be empty, stdout must end with LF,
and stdout must contain exactly one LF. It additionally searches the
`at3-quote` stdout UTF-8 bytes for the hexadecimal token in the expectation
(lines 151–152). These are checks of the full observed record at the harness
boundary, not of all output bytes being exactly the same. The subsection at
lines 154–164 creates two extra controls which pass their *control* assertions
when the inputs decode but are **rejected** as expected records. These controls
call only the decoded comparator, not the subprocess channel gate. The broader
row counts at lines 206–209 and whole result reduction at lines 223–228 include
other test families; they were not practically replayed by this packet.

**SOURCE.** [protocol.json](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/fixtures/boundaries/protocol.json)
holds the ten expected objects; the exact
[probe match and output wrapper at 236–259](https://github.com/Gregory-Cross/LoomLang/blob/554bea9417426cbcedfb2d0117e2b274058d5a66/compiler/fixtures/boundaries/protocol_probe.ml#L236-L259)
dispatch those ten names, otherwise rejecting an unknown case. The normal
source branch calls `print_endline` once on the returned string and selects
zero; its documented exception branches print a diagnostic and select 2. This
does not establish actual native bytes, persisted output, or process status.

**INFERENCE.** The harness's actual prefix is
`row.lower().replace("-", "") + "-"`. Computing all 12 prefixes (all ten
objects joined once) and independently transcribing the probe's literal
dispatch gives:

| Case | ROWS selector / prefix | Expected distinction | Probe line | Scalar leaves |
|---|---|---|---:|---:|
| at1-root | A-T1 / at1- | limit 0, root refusal site | 239 | 5 |
| at1-edge | A-T1 / at1- | limit 1, edge refusal site | 240 | 5 |
| at1-child | A-T1 / at1- | limit 2, child refusal site | 241 | 5 |
| at1-emit | A-T1 / at1- | limit 3, emit refusal site | 242 | 5 |
| at1-render | A-T1 / at1- | limit 4096, two-node rendered graph | 243 | 10 |
| at3-quote | A-T3 / at3- | NUL, invalid FF, A, and a snowman | 244 | 4 |
| at4-unavailable | A-T4 / at4- | synthetic unavailable-bound report, latched stop, zero callbacks | 245 | 34 |
| at6-guards | A-T6 / at6- | three ordered guards, then paid entry on the same meter | 246 | 24 |
| tuplepayment-short | tuple-payment / tuplepayment- | fuel 13, no reversal or store call | 237 | 23 |
| tuplepayment-exact | tuple-payment / tuplepayment- | fuel 14, one store call and ordered fields | 238 | 16 |

A-T2, A-T5, A-T7, A-D2, A-D3, N5, and Entry select no objects in this protocol
loop. This does not imply those row labels have no cases elsewhere. For dispatch
details, `protocol_probe.ml:19–40` constructs the graph case, 42–50 constructs
the special quotation, 52–101 observes the synthetic unavailable bound,
103–135 observes the three guards and paid entry, and 137–234 observes the
tuple-payment case. The limits and counters in this table are fixture
expectations, not independently derived outcomes of OCaml execution.

**SOURCE and INFERENCE.** At `boundary_checks.py:145–147`, the expectations
for `at4-unavailable` get two report identifiers injected. This packet supplied
distinct stand-ins: SHA-256 over the two public ASCII labels recorded in
`VERDICTS.json.synthetic_hashes`. The same values are used on both modeled
sides of each baseline; this is not evidence for the original manifest,
snapshot, or a deployed report identity. The fixture's own source digest is
unchanged. The meaning of imported object construction and decoding helpers
is left opaque. Predictions about parsing use only unique-key JSON and the
explicit category domain (null, bool, integer, string, arrays, objects).
Duplicate-key handling would depend on the actual imported hook; this packet
does not identify whether it rejects, keeps, or otherwise handles duplicates.
It also makes no claims about floats, nonstandard constants, malformed process
encodings, external serialization, or other reports.

## Replays and equivalent records

**INFERENCE.** Model A recursively checks exact types and content, array
positions and exact object keys. Model B transcribes the sorted JSON comparison
and the surrounding gate, using only the stated JSON domain. For strict UTF-8
the ASCII LF and quoted byte checks can be derived independently on the bytes.
The third export audit uses a path-indexed signature, reconstructs the raw
bytes independently, and compares all 1,179 raw digests and observations.
The models share the fixture and standard-library JSON syntax parser, not
their comparison rules. Tests run serially under a 1 GiB virtual memory
ceiling and only in scratch. No first disagreement, cap, or required
case marked NOT RUN occurred within this desk panel. Maximum observed
record length was 1,126 bytes (cap 65,536), with 131 total scalar leaves
(cap 512) and 1,179 labels including baselines (cap 8,192).

| Label family | Total | Decoded equal | Final acceptance |
|---|---:|---:|---:|
| Baseline | 10 | 10 | 10 |
| Scalar replacement, seven per path | 917 | 36 | 36 |
| Drop one object member | 152 | 0 | 0 |
| Swap adjacent array elements | 5 | 0 | 0 |
| Reverse one object with multiple keys | 31 | 31 | 31 |
| Add internal space | 10 | 10 | 10 |
| Omit final LF | 10 | 10 | 0 |
| Double final LF | 10 | 10 | 0 |
| Add interior formatting LF, retain final LF | 10 | 10 | 0 |
| Relocate sole final LF to interior (supplemental) | 1 | 1 | 0 |
| Change only exit to 2 | 10 | 10 | 0 |
| Change only stderr from empty | 10 | 10 | 0 |
| Change only the at3 quotation spelling | 1 | 1 | 0 |
| Supplied negative controls | 2 | 0 | 0 |
| **Total** | **1,179** | **139** | **87** |

**INFERENCE.** All 1,179 records parse in the modeled domain. The raw gate
passed 1,139 records; the process gate passed 1,159; and final acceptance is
the conjunction with decoded equality. The 40 raw failures include 31 LF
failures and nine exact-quotation failures. Eight of the nine also change
decoded content (seven scalar substitutions of `rendered`, one deletion of
that member); the one alternative quote changes only the bytes. The 77
equivalent labels are exactly the unchanged typed replacement values, each
per-object reversal, and each internal space. No untested permutation was
run; more generally the two stated comparison rules ignore key order when
a unique-key object parses and the separate raw and process gates stay true.
In the finite run every adjacent swap changed decoded array contents.

**INFERENCE.** For at3, the compact baseline includes raw
`22 5c7530303030 5c7566666664 41 e29883 22` (spaces here separate
groups, not bytes in the record). Replacing the `\ufffd` group with U+FFFD's
literal UTF-8 bytes changes the record length and leaves its decoded
NUL–U+FFFD–A–snowman sequence intact; quote verification still fails.
The experiment exercises the necessary raw-substring check on this fixture,
not a claim that the harness independently attributes a found token to a
particular occurrence in full generality. The two mandated controls
`/report/execution/started`: `true → 1` and
`/entry/callbacks`: `1 → true` both parse successfully and are rejected as
records. They remain separate labels from the same substitutions generated
by the census, because their upstream control and wire formatting differ.

## First distinguishing witnesses (fixed census order)

**INFERENCE.** A weakened rule that drops only the indicated check disagrees
on the exact number of labelled records below. Full first raw records and labels
are in `VERDICTS.json.mutants`; these changes were made only in the Python
desk model, not to any harness file or installed behavior.

| Weakened check | Distinguishing labels | First witness and reason |
|---|---:|---|
| Ordinary Python equality | 21 | at4-unavailable#012, boolean /synthetic replaced with integer 1 |
| Compare only shared object fields | 151 | at1-root#036 deletes required /case |
| Ignore array order | 5 | at1-render#084 swaps the two /rendered/nodes |
| Remove final-LF check | 1 | at1-root#048 keeps the sole LF but puts it after the opening brace |
| Remove LF-count check | 20 | at1-root#044 ends with two LFs |
| Remove special byte gate | 1 | at3-quote#040 retains the scalar string but emits literal U+FFFD |
| Remove exit check | 10 | at1-root#046 exact stdout and empty stderr, exit 2 |
| Remove stderr check | 10 | at1-root#047 exact stdout and exit 0, nonempty stderr |

**INFERENCE.** The first development pass exposed a test design dependency:
omitting the final LF fails both LF checks, and adding an internal LF while
retaining the final one only isolates the count check. Adding one supplemental
label with exactly one internal LF separately tests the terminal condition.
The originally frozen 1,178 labels matched their predicted dispositions;
the extra rejection brings the total to 1,179 without changing any original
row's result. The initial sensitivity assertion was not a pass; the
timestamped failed attempt and repair are retained in `RUN_LOG.txt`.

**PROPOSED.** Keep the two LF witnesses separate and keep a decoded-equal
alternative quotation next to the exact quote control. Keep a three-part ledger
(decoded match, raw gate, process gate) so changing JSON key order cannot
accidentally become evidence for or against stdout, stderr, or exit handling.
No source change, broader harness transparency claim, or policy decision is
proposed.

## Exact reproduction

**SOURCE (author checks only).** Record schemas, named fixtures and outcomes
are contained in `VERDICTS.json`, with a separate `FIXTURES.json` extracting
the ten compact baselines and exact supplied controls. From the card's scratch
root, with the three SHA-256-bound public files beneath `public/`, the
timestamped log records Python 3.12.16 and these serial commands:

```sh
ulimit -v 1048576
python3 -B out/check_verdicts.py --public-root public --verify out/VERDICTS.json
python3 -B out/audit_verdicts.py out/VERDICTS.json
```

With only the returned packet, the second command can be run with the script
and JSON in the same directory. It does not use any repository files. Neither
command imports or executes any project code. The timestamped log binds
actual executions; a future independent reviewer should build their own
check from the pinned source and not run the author's scripts.
