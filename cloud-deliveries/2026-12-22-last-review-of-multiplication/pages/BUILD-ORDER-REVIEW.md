# Review of BUILD-ORDER.md

Repository at 724fd4f1. Paths are under `compiler/m2/` unless they begin otherwise. SOURCE has a place, INFERENCE is worked out here, PROPOSED is new text. Nothing was built for this review except a small timing of `m1_nat_decimal` on this machine. NOT RUN: any image, the reference evaluator, any script of the delivery.

## Verdict

The order holds in its main line. Every path and every name in the table exists. **But the list of files is too short to build from, one count is old, one test can't run where it is asked for, and step 0 freezes too early.** The gravest: followed as written, the change would let `mul` pass under E3's own profiles.

## Errors

**B1. The seven names would be admitted under a3a-pair and a3b-pair.** EDITION E4-a: "A program with one of the seven names under a3a-pair or a3b-pair stays a document error." The tables that step 5 extends know no profile:
- `machine/a2_subject.py`:15 PRIMS, used at :127
- `machine/choices.py`:98, the form of `prim`, the first reader of an E3 document
- `machine/calls.py`:327
- `integration/p2_resolve.py`:191
- `reference/ocaml/src/program.ml`:641–645, one match for both E3 profiles

*Add to steps 3 and 5 (PROPOSED):* "The names depend on the profile. Test: each of the seven names under a3a-pair and a3b-pair is a document error in the reference and in the emitter, as today. Until a row is built, the emitter refuses its name under a4-pair with a text of the tool, through `waiting` in `machine/choices.py`."

**B2. `unmatched-after-division` can't run in an image (step 11).** Images don't take rules yet: `machine/choices.py`:190 gives "rules not supported yet"; `runtime/a1_records.c`:521 says the same. Three starts have rules: `matched-rule` (divmod, shr), `ruled-call-refused` (xor), `unmatched-after-division` (divmod). They can test the reference only. Step 10, where the reference learns division, names none of the division programs.

**B3. "104 whole records" is wrong: there are 112**, of 56 starts, both observers (`count_starts.out`; REPORT.md also says 112).
*Old:* "`cases/records/` has 104 whole records, and `checks.json` has the digest of every record" *New:* "`cases/records/` has 112 whole records of 56 starts, and `checks.json` has the digest of every record"

**B4. Step 0 freezes before what a freeze needs.** EDITION E4-g: E4 "can be frozen only with … reference support for all seven operations, and records of the reference that agree with `cases/records/`". That is true only after step 10.
*Old:* "Then the descriptor with its digest, and the freeze of the text and the starts." *New:* "Then the descriptor with its digest. Text, descriptor and starts are bound by their digests, but not frozen." *New step after 11:* "12 | The freeze: the reference's records for all 266 starts that have one, both observers, compared with `checks.json`. | `editions/E4/` | E4-g".

**B5. Step 0 lacks what the emitter reads.** SOURCE: `edition()` in `machine/a1_emit.py`:88–94 opens `editions/<name>/descriptor.json` and `checks.json`, wants `descriptor_sha256` in the latter, and wants that digest inside EDITION.md. The delivered `cases/checks.json` has only `standing` and `starts`, and EDITION.md has no digest. Also descriptor-rows.json has no sets S for the seven, no certificate and no list of forms, which E3's descriptor has.

**B6. The files that dispatch on the edition are missing from step 4.** With a4-pair as edition E4 it leaves `E3_PROFILES`, which `machine/calls.py` asks at :120, 376, 385, 390, 391, 410, 417, 1301, 1337, 1345, 1383, 1404. Also:

| Place | What it does today |
|---|---|
| `runtime/a1_runtime.c`:1735, 1740 | refuses an image whose edition isn't 3. It can't start |
| `runtime/a1_records.c`:278 `third` | prints E2's spelling for any edition but 3 |
| `runtime/a1_records.c`:522 | writes `meaning_manifest` only for the text `a3b-pair`; a4 has it always |
| `runtime/a1_order.h`:21–22, `a1_case.h`:32, `a1_records.c`:315, 363, 398 | print `interned` and `digit_reads` |
| `machine/a1_emit.py`:125–137 | members, declarations and stops of a start only for `name=="E3"` |
| `machine/a2_subject.py`:196 | "the one place that chooses the version" |
| `machine/calls.py`:1315 | the literal edition "3" of an image that only reports |
| `machine/calls.py`:1337 | the flags; a new one for a4 is needed |
| `machine/choices.py`:98 | see B1 |
| `integration/p2_resolve.py`:98, 191; `p2_receive.py`:23 | the independent reader: profiles and names |
| `development/plan_runs.py`:51, 54, 55, 1186, 1190 | stops at once if `A1_ROWS` has a profile that `FORMS` lacks. `OPERATORS`, `SHARING` and `NEVER` need the seven |
| `development/a1_offer.py`:527–530 | the pins of the editions by name |

`machine/shared.py` and `machine/check_image.py` need no change that I can see: they ask for `prim`, not for its name.

**B7. The pins of step 2 are not only in `run.py`.** A change of `program.ml` or `run.py` also needs:
1. `reference/ocaml/src/program-sites.json` and `guard-sites.json`: both are bound to the bytes of the source (`run.py`:746 raises "guard sites belong to different source bytes").
2. In `run.py`: SOURCE_LOCK, READ_REGIONS, REGULAR_SOURCES, PROBE_SOURCES, SITE_TABLES, GUARD_SITES, REFERENCE_IMAGES, and PROGRAM_DIAGNOSTICS where a probe stream changes.
3. **`development/stream_reference.py`:10 `RUNNER_SHA256`**, the digest of `run.py`. Without it no comparison of an image with the reference starts.
4. `reference/ocaml/tools/source-gate` and `written-order`, whose stage 5 binds its own copies.
5. `compiler/check_pins.py`, run before the text is sealed. It counts every digest in code; a digest of a new kind ends as "unresolved" until the script knows it.
6. A suite for a4 in `SUITES` and `REFERENCE_RECORDS`, and the tables in `reference/ocaml/README.md` and `PROGRAM-INPUT.md` (a paragraph a4-pair beside a3b-pair, :126, and the seven names).

**B8. The cited example for failed reservations is wrong (step 9).** `development/a1_release.py` tests release, the walk and the close. It has no failed reservation of an event (`check_order.out`). Those are in `development/a1_form.py`:84–85, `a1_kinds.py`:143–155 and 208–211, `a1_case.py`:129–131 and `a1_order.py`:118.
*Old:* "a failure of each reservation in turn, as `development/a1_release.py` does it now" *New:* "a failure of each reservation in turn, as `development/a1_form.py`, `a1_kinds.py`, `a1_case.py` and `a1_order.py` do it now".

**B9. Step 1 can't be tested as written "on the pinned Windows compiler".** `check-c/build.py` wants gcc with address checks, gcc -m32 and clang. The pinned folder has only MinGW gcc (SOURCE: the lock in `run.py`). INFERENCE: MinGW's gcc has no address checker. `build.py` also looks for the runtime two folders above itself, so it breaks when the files move.
*New:* "tested against `check-c/compare.py` with one more variant, the pinned gcc with the flags of `development/c_forms.py` and no checker; the other variants stay on Linux."

**B10. Sizes of records and time are not in the plan.**
- A record has at most 4,000,000 bytes (`runtime/a1_records.c`:12), a stream 8,000,000 (`machine/launcher.py`:22, `reference/ocaml/run.py` STREAM_LIMIT). A commit writes the result in digits and in decimal, in Stage and again in Commit. INFERENCE: about 2.6 bytes for each binary digit, so a result above about 1.5 million digits ends the run at the record. EDITION E4-e asks a build to name such limits.
- `m1_nat_decimal` was timed here (gcc -O2, `decimal_time.out`): 100,000 digits 0.14 s, 200,000 0.59 s, 400,000 2.49 s. So 1.5 million need about 35 s, and a returned number is written three times. The reference runner stops a run after 12 s.
- Therefore step 7 belongs **before** step 6, as its own text half says.

*Add to step 6:* "Tests: a result just below and just above the record's limit; the run ends as a limit of the tool, never as a refusal. The limits stand in one place that EDITION E4-e can cite."

## Smaller corrections

- **C1.** "commit after the base (724fd4f0, on `main`)": it is **724fd4f1**. The claim itself holds: its message says that E3 images stop at all three places. The 21 starts with `-stop-` are right; `member-stopped` is a 22nd start with a schedule.
- **C2.** Step 3, "`member-…` as far as `shl` is not used": all four `member-` starts use `shl`. *New:* "85 starts (`and-`, `or-`, `xor-`); `drop-least`, `without-constants`, `bare-none`, `never-selected`, `branch-payload`; in the reference also `ruled-call-refused`".
- **C3.** Step 4, "`equal-values` cut down to its sums": it has only a tuple, literals and `add`. *New:* "`equal-values`", whole, and already in step 2.
- **C4.** Not in any step: `bare-none`, `never-selected`, `branch-payload`, `matched-rule`, `ruled-call-refused`. *Step 10, new:* "the starts `divmod-` and the programs of step 11, with `matched-rule` and `unmatched-after-division`; the suite `b8` byte for byte". *Step 11:* strike `unmatched-after-division`.
- **C5.** "The tests `op<TUPLE` and `op>=ADD` … hold without a change": they hold, but two places behind them don't. `runtime/a1_records.c`:443 would print `wrong_kind_sub_price` for a wrong kind of the seven, and :597–600 the route `wrong-kind` where a4 has the row's name. The places that ask `op==ADD`, else `sub`, are :355, 423, 608, 613, 614 and `a1_runtime.c`:1209.
- **C6.** "`LATER` in `a1_bundle.py` refuses a header that is not used": `LATER` leaves it out; the reader of the build refuses. A `.c` file included by a unit must also stand in `HEADERS`, or it isn't in the bundle. An eighth unit would also break `machine/reader/production_assembly.py`:695, which the note doesn't name.
- **C7.** "For a4-pair … the index of contents has no use." Then the publication must count by itself: today `r->formed` grows only with a new key or content (`runtime/a1_runtime.c`:1105, 1109).
- **C8.** `development/twins.py` UNITS is a list for the older live twins. Naming it is harmless.
- **C9.** The screen B14 for the seven: the image has it by PRIMITIVES in `arms.py`; the reference has it if the seven are `Primitive` nodes (`program.ml`:1842). The only start is `analysis-as-operand`, with `mul`, in step 8. Add for steps 3 and 5 one start for each operation, for each of its two sides, also behind a let, expected exit 2 and no line. `plan_runs.py` NEVER should list them.
- **C10.** `pages/changes.py --check` in step 0 passes only while the pages keep the old sentences. See PAGES-REVIEW.md, P1: they should.

## Counts, by my own count

| Claim | Found |
|---|---|
| 85 bitwise starts | 85: 29 and, 28 or, 28 xor, with their 9 stops |
| 9 interruptions in step 5 | 9 |
| 21 `stop-` starts | 21, three for each operation |
| 104 whole records | **112** |
| digest of every record in `checks.json` | yes. All 112 files agree; all 267 start files agree. `analysis-as-operand` has none, since it writes no line |
| starts in all (REPORT.md) | 267, all under a4-pair |

## Is the order right, and what can go first?

Reference and image are tied too closely. PROPOSED:

| Order | Step | Needs |
|---|---|---|
| first, side by side | 1 (C functions), 2 (reference, old operations), 7 (long decimals) | nothing but the pinned text |
| then the whole reference | 3; the reference halves of 6 and 8; 10 | 2, and each other only for mixed starts: `member-` needs `and` and `shl`, `none-goes-up` `mul` and `or`, `zero-by-zero-computed` `xor` and `divmod`, `matched-rule` `shr` and `divmod` |
| image | 4, then 5, then 6 (after 7), 8 | 2; 1 and the reference of the same operation |
| image | 9 | 4 only. Can be done beside 5 to 8, but there is one writer |
| image | 11 | 1, 9, 10 |
| last | 12, the freeze (B4) | all |

INFERENCE · The advantage: the reference confirms all 267 answers before the image work on `shl`, `mul` and `divmod` begins, so a fault of the text is found while it is cheap. The owner's decision "the bitwise operations are built first" is kept in both halves.

## Scripts

| Script | Result | Planted fault |
|---|---|---|
| `count_starts.py` (`.out`) | the counts above | one digit added to a grant in a copy: "digest differs and-0-0-F" (`.planted.out`) |
| `check_order.py` (`.out`) | every path and name exists; 2 absent, both of B8 | the name A4_ROWS in `calls.py`: absent (`.planted.out`) |
