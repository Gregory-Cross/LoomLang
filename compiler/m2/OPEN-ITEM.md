# Milestone 2: pieces that have exited, and what each left open

Each section is written when a piece exits. The frozen tables and the packages named here are the evidence, and this page only points to them. Packages are in the review archive, outside this repository. Each is cited by a key. The table at the end of the section gives its folder and the first 12 digits of the SHA-256 of its OUTPUT_BINDINGS.json. The commit that adds a section binds the full values.

SOURCE means read from the named evidence. INFERENCE means a reading of it.

**SOURCE · Reading a frozen G2 result (M2-live-1).** Report two byte counts separately.

- **Child count.** In `comparison.json`, `comparison.record.stdout_bytes`, when present, includes the whole prepared line, including its final line feed, even if the write or flush fails. The child counts the line before trying to send it.
- **Bytes received.** Use `stdout.bytes` in the same run’s `launch.json` only for a complete, verified capture. Otherwise report the total as **unknown**, never as zero, and retain any observed prefix (`stdout.hex`).

G2 still requires the child count (after any applicable control adjustment) to equal the captured length. A disagreement fails cleanup at check 5. Agreement alone cannot turn an incomplete run into a success. The frozen edition and all historical verdicts stand. See the [owner decision](../../docs/design/DECISIONS.md#decisions-of-2026-12-19).

**SOURCE · The word `agreement` on a stopped row.** A run that stopped, for lack of fuel or of another resource, does not show agreement. Without an established mismatch its conclusion is `incomplete` ([DESIGN.md](../../docs/design/DESIGN.md), §8.10 and §8.12). The frozen G2 table nevertheless says `agreement` on 29 allowance cuts: rows 1, 2, 5–8, 21–24, 27, 28, 33–36, 39, 40, 45–49 and 52–57. `receipts.py` repeats that word, and the A-1a and A-1b measurements below used it on stopped rows too. Those tables and verdicts stay as they are, and no row's pass or fail changes. The corrected counts, in the order agreement, incomplete, established mismatch, are: G2 29, 30 and 36 (recorded as 58, 1 and 36); A-1a, as judged again (REJUDGE), 224, 146 and 74 (recorded as 368, 2 and 74); A-1b's first measurement 340, 268 and 0 (recorded as 608, 0 and 0); and A-1b's second measurement 10, 22 and 120 (recorded as 24, 8 and 120).

## A-1a: metered Add and Sub, and reads, in the compiled path

**Status: exited at PARTIAL, 2026-12-18.** A-1b's authoring may start. PARTIAL is the owner's intermediate bar. It grants no acceptance, no real-workload memory-safety, capacity or protection claim, and no phase advance.

**Words.**
- **O9** is the cleanup that runs after a stop and releases every owner still held.
- A **name** is the runtime's record of a result's digits and number. It is reserved before the commit and published by it.
- The **comparer** is `a1_compare.py`. The **launcher** is `machine/launcher.py`.
- **K1** is the detailed cleanup recording that the specification asks for at A-1a.

### What was measured

SOURCE. The code was measured as committed at c4aa591. The comparer was then repaired (d01fb56), and every receipt was judged again with those same bytes.

| Finish line | Result | Evidence |
|---|---|---|
| Every A-1a row | 376 installed rows, all pass: 354 launched, 10 at the reference gate, 12 local shape fixtures | MEAS, REMEAS |
| Both builds | the 90 unplanted production rows of batch A ran again in the development build, with equal results | MEAS |
| Judged again under the repaired comparer | 444 of 444 results unchanged | REJUDGE |
| The 54 planted rows that must differ | each first difference is one that an independent table accepts | REJUDGE, FD1, FD1RULES |
| Strict image check | MATCH on all 493 plans | REMEAS |
| Checks 1 and 2, and the 95 rows of M1 | both checks pass, and the 95 rows equal the earlier G2 run, its nonpasses included | MEAS |
| Source review | The runtime: Codex C's R1F review closed every finding on it, and its RETURN was for the comparer (R1F). The emitter, the comparer, the reader, the launcher's stream handling, the live line and the strict check each have an independent PASS. A second reviewer returned the comparer on one finding, I-1. Its repair is reviewed: PASS | R1F, SRC, R4REV, M3REV, LIVEREV, STRICT, I1, I1FIX |
| Account review | confirmed at the committed bytes, with changes to this record, which it now carries | ACCOUNT, E21CONF |
| K1 | four starts recorded: AG01, A13, IN1 and A14 | K1, K1R1, K1E1 |

No compiler warning: every compile command of the 218 measured images used -Wall -Wextra -Werror and succeeded (the build reports, read by the Math role). MEAS binds each report by hash in IMAGES.json, and EXITCHECK holds the reading, in exit_checks.out.txt. This covers the measured images, not the legacy and control ones.

**What K1 shows.** K1 records AG01, A13, IN1 and A14. A14 shows O9 freeing a block after the Add's commit (E1, which also covers TP1). K1 does not show three other stops: O9 freeing the result when the projection or reader line cannot be sent or stored (E2), a stop discarding a name that was reserved and never published (E3), and a cut before the hold. The Math role read A14's recording and confirmed E1 and its cover of TP1 (E1READ). TP1 itself was not recorded.

### Open

| Item | What is missing | What it rests on now | Closed by |
|---|---|---|---|
| **E2** | No frozen row and no recording reaches O9 freeing the result from the projection. | The account review. Codex C's probes made the projection's and the reader's sends fail, and found zero held (R1F). | two frozen rows (POP4) and a recording, with A-1b part 2 |
| **E3** | No frozen row and no recording reaches a reserved name that is discarded. | Reading only, by the Math role and by Codex C (E21CONF). Codex C's probes reached this stop, but no count shows a name, so their zeros say nothing about it. | two frozen rows (POP4) and a recording with a new field, with A-1b part 2 |
| **A cut before the hold** | K1 has no recording of it: A13 and IN1 stop after the hold, and A14 after the commit. | Frozen and measured rows, by their totals only: 98 measured A-1a rows (80 unplanted, 18 planted) end in a cut while owners are held (EXITCHECK). Its releases are the same kinds of release as A13 shows (E22CONF). | the recording of CB2, with A-1b part 2 |
| **F5** | When a child fails readiness, the launcher records a kill that did nothing. Its cleanup is then UNCHECKED, in 20 of 20 launches. In 12 more, timed with a wrapper, the exit showed 0.20 to 0.35 ms after the launcher looked. | With that wrapper, which waits for the exit, all 12 are judged correctly. The fault never passes a row, and no measured row is affected (REJUDGE, REJUDGE1). The code came with G2 (309304c). Owner, 2026-12-18 (chat), answering Claude A's question: 'Exit now': A-1a exits PARTIAL with F5 open; repaired in B4a (2026-12-18-CLAUDE-ARCH-B4-ADDITIONS-2). This is the owner's exception to the bar's 'no open bug'. | card B4a (B42) |
| **F6** | On rows 114 to 123 of batch A, the comparer and the independent table name the place of the first difference differently. | The record, the prefix and the value agree on all ten. The difference is one of labels (REJUDGE). | nothing planned. A check that compares places literally would need a table between the two |

**Since then.** A-1b closed E2, E3, the cut before the hold and F5. Its section below says how, and names the one limit that stays on E3.

### Inherited, and not passes

- SOURCE. The first measurement FAILED on rows 168 and 169 of batch A and on one control of the strict image check (MEAS). The check was repaired, every plan was checked again, and both rows and the control then passed (REMEAS).
- SOURCE. G2's 36 established mismatches with the reference, and the one row that it records as `incomplete`, legacy row 76, recur unchanged (MEAS).
- SOURCE. M1's row 076 stays UNRESOLVED, with the owner's separate credit recorded in [M1's page](../m1/OPEN-ITEM.md).

### Limits of the evidence

- **The release order in the printed code** is not checked by the emitter. SOURCE: swapping two printed releases changed no output and left zero held (R1F). A-1b part 2 adds the check. It now does: see A-1b's section.
- **Rows 108 and 109** accept any of 31 wrapped values. Claude Arch widened the set after seeing the planted line, under a rule sealed before that (FD1RULES).
- **The reference changed after the measurement** (856dec4). Every frozen A1 start gives the same bytes under the new one (R2).
- **Later pieces at the A-1a measurement** (PARTIAL exit 2026-12-18). The 288 A-1b rows and 74 Batch C A-1c rows were outside this run. The later SJ addition is listed under A-1b.

### Evidence

| Key | Package | Seal |
|---|---|---|
| MEAS | 2026-12-17-CLAUDE-MEASURE-M2-A1A-MEASUREMENT | aff137757cac |
| REMEAS | 2026-12-17-CLAUDE-MEASURE-M2-A1A-REMEASUREMENT | 181a4b2abeeb |
| REJUDGE | 2026-12-18-CLAUDE-MEASURE-M2-A1A-REJUDGE | 1e76f64512bd |
| REJUDGE1 | 2026-12-18-CLAUDE-MEASURE-M2-A1A-REJUDGE-R1 | 7dc08a674ea4 |
| FD1 | 2026-12-18-CODEX-B-FZ-FD1-R1 | 648d3cbdce59 |
| FD1RULES | 2026-12-18-CLAUDE-ARCH-CARD-A1A-R3-ERRATUM-FD1-R1 | 793894d849aa |
| SRC | 2026-12-17-CLAUDE-ORGREV-M2-A1A-R1I-REVIEW | 34ed94e68dad |
| I1 | 2026-12-17-CODEX-C-M2-A1A-R1I-REVIEW | 6f0ddc5b4b58 |
| I1FIX | 2026-12-18-CLAUDE-REV2-M2-A1A-SPARSE-RECEIPT-R1-RECHECK | 876bb459c5c0 |
| ACCOUNT | 2026-12-18-CLAUDE-ORGMATH-M2-A1A-K1-CONFIRM | 16c124fa1afd |
| K1 | 2026-12-18-CLAUDE-MEASURE-M2-A1A-K1-RECORDING-R2 | 860867e897da |
| K1E1 | 2026-12-18-CLAUDE-MEASURE-M2-A1A-K1-RECORDING-R3 | 6adbbac39d73 |
| R1F | 2026-12-16-CODEX-C-M2-A1A-R1F-REVIEW | 159b82df2727 |
| E21CONF | 2026-12-18-CLAUDE-MATH-SPEC-A1-ERRATUM-21-CONFIRM | 582a0e7db0c1 |
| B42 | 2026-12-18-CLAUDE-ARCH-B4-ADDITIONS-2 | 947725d65b12 |
| R2 | 2026-12-18-CODEX-Z-RESERVED-ROOT-REPLAY | f530aa234dd9 |
| R4REV | 2026-12-17-CODEX-G-M2-READER-R4-RECHECK | 481a494545ad |
| M3REV | 2026-12-17-CODEX-G-M3-REVIEW | da9e269a459d |
| LIVEREV | 2026-12-17-CLAUDE-ORGREV-M2-LIVE-LINE-ALL-REVIEW | a06f49bf251f |
| E1READ | 2026-12-18-CLAUDE-MATH-M2-A1A-K1-E1-READING | 2bbbf961613e |
| E22CONF | 2026-12-18-CLAUDE-MATH-SPEC-A1-ERRATUM-22-CONFIRM | 845d49293704 |
| K1R1 | 2026-12-18-CLAUDE-MEASURE-M2-A1A-K1-RECORDING-R1 | 7e1b14c7f6ae |
| EXITCHECK | 2026-12-18-CLAUDE-MATH-A1A-EXIT-RECORD-CHECK | 2c5895e30eaf |
| STRICT | 2026-12-17-CLAUDE-REV2-M2-A1A-STRICT-G2-F1-F3-R1-RECHECK | a8aa1fde6267 |

## A-1b: ordinary calls and let, in the compiled path

**Status: exited at PARTIAL, 2026-12-19.** A-1c's code may be installed after it. PARTIAL is the owner's intermediate bar. It grants no acceptance, no real-workload memory-safety, capacity or protection claim, and no phase advance.

**Words.** O9, name, comparer and launcher are as in A-1a's section. Also:
- A **planted** row carries one fault, put there on purpose, and the frozen table says which check must find it first.
- The **strict check** is `check_image.py` run on a plan.
- **K2** is the set of cleanup recordings that the specification asks for at A-1b.
- A **generated function** is `root` or `definition_N` in the printed C. **B** is the largest sum of their stack frames over a chain of calls from `root`.

### What was measured

SOURCE. The code was measured as committed at aae6536. M1 took the healthy rows and the older routes, M2 the planted rows and the recordings.

| Finish line | Result | Evidence |
|---|---|---|
| 1. Every healthy A-1b row, in both builds | 252 of 252, under the comparer and under the measurer's own second judge | M1 |
| 2. Every planted A-1b row: its first detector, its text or none, and its cleanup verdict | 64 of 64, under both judges; one rule of the second judge was changed after the launches (see *Limits*). For 12 of them the frozen cleanup verdict is FAIL, so FAIL is the pass | M2 |
| 3. A-1a's rows again, since every unit changed | 354 of 354 launched rows, and the 90 development reruns: output, exit and live record equal those of A-1a's measurement, apart from the challenge. For rows 168 and 169 of batch A that is the remeasurement. The 12 local fixtures ran again. The 10 reference-gate rows run no changed file and stand | M1, M2, MEAS, REMEAS |
| 4. Every record field has a producer | the author's audit, and Codex C's check of it | P2R1, P2REV1 |
| 5. The recordings | 34 of 34: 17 images, each under both observers. The reader was changed after the runs (see *Limits*) | M2 |
| and the account | On the final bytes: CONFIRMED (ACCA). Of the recordings: CONFIRMED WITH CHANGES, and this record carries the changes. All 34 equal, line by line, the account that the Math role had sealed before they existed. Under the covering rule of ERRATUM-22 (22.2), they together cover every stop of A-1a and A-1b that its table (22.3) names (ACCB) | ACCA, ACCB |
| 6. The source review, with the guards in both builds | Part 1: PASS. Part 2: Codex C returned it on four findings; its R1 closed them and was returned for one import; its R2 passed. The image checker, the sized reader and the stack rule each have an independent review: passed, and their two nits were taken | P1REV, P2REV1, P2REV2, P2REV3, B4AREV, SIZEDREV, B4BREV |
| Strict check | MATCH on 760 of 760 plans. Eight altered plans were refused | M1, M2 |
| M1's 95 rows, and G2's controls | 95 of 95 as in A-1a's measurement, its nonpasses included. 27 native arms and 47 comparer controls as before | M1 |

No compiler warning: every command that compiles C for the 368 measured images used -Wall -Wextra -Werror and succeeded (the build reports, which M1 and M2 bind by hash). This does not cover the legacy images.

**What the recordings show.** K2 records G08, CB4, G07, CB2, G19, G25, CB3, TP2, NC1, LET3 and LET4. K1's four starts ran again on the new units, and GROW_PROJECTION_1 and GROW_PAID_1 were added to them. In A13 the plant stands in for a block that the allocator refuses. No allocator refusal was recorded.

### What this closes from A-1a

| Item | Closed by |
|---|---|
| **E2**, O9 freeing the result from the projection | two frozen rows and the recording of GROW_PROJECTION_1 (M2) |
| **E3**, a reserved name that is discarded | two frozen rows and the recording of GROW_PAID_1 (M2), with one limit. The recording shows the name reserved, never published, and its block freed. That the name itself is freed is read from the code, since no line and no count shows it (ACCB) |
| **A cut before the hold** | the recording of CB2 (M2), which covers all 98 rows (ACCB) |
| **F5**, a child that fails readiness | the launcher's repair: 20 of 20 launches, on the launcher's own schedule, now get a cleanup verdict, and their rows still fail (B4AREV, M1) |
| The release order in the printed code | Print now checks every line of each printed function and of the wrapper. Codex C returned the first version, which missed an extra release (P2REV1). The repaired one accepted none of 360,877 changed texts and refused no healthy one (P2REV2). LET3 and LET4 also show two binders of one definition released in order (M2) |

### The stack

PROPOSED, from ERRATUM-24: *The strict check refuses an A-1 image whose planned stack, with an assumed margin of 1 MiB, exceeds the reserve in its header. This is a sufficient check under that assumption. It is not a measured capacity, and an image that never passed the strict check is not covered.*

- SOURCE. The reader's text limit refuses the deep programs tried so far before the stack rule does (B4BREV1).
- INFERENCE. No printed program tried comes near the stack rule below the text limit; the estimated largest B is 335,398 of the 1,048,577 needed (B4BR1). That is for a production image. A development image also has a fill, whose largest frame in the measured images is 544 bytes. There the figure is 1,048,033. Nothing depends on the estimate: a program that is too deep is refused by one rule or the other.
- SOURCE, on the final bytes. Claude Rev2 ran the unmodified strict check on copies of real images whose reserve was lowered by hand. At exactly B + S_fill + 1,048,576 it gives MATCH, and one byte less is refused: 6 runs of each, all as expected, and so were the 8 other runs of that test (B4BREV). The linker made none of these copies, and none was started.
- SOURCE, on the final bytes. In the receipts of 373 images, each call was removed or sent to another function: 1,473 changes, all refused, 184 of them with the same B (B4BREV).
- The largest B + S_fill over the measured images is 1,248 bytes. 13 of the 368 images reach it, batch-B#004's among them (M1, M2).

### Open

| Item | What is missing | What it rests on now | Closed by |
|---|---|---|---|
| **F4** | No program runs under b4-pair or b8-pair, which edition 1's table doesn't have. The reference runs both. | The writer of the offer refuses the two by name, and an image of either refuses every offer (exit 2, `image or offer`). It does so also for a start that the reference answers with a report before the entry, which the image could print correctly. Under b4-pair a call or a let, and under b8-pair a let, is still refused earlier, when the image is built (P2REV2: 784 cases). Before this refusal, the event lines of a plain program lacked the member `choices` of `start_context`, which the reference prints for each profile with a price for `case`. The eight frozen rows `gate-b4` and `gate-b8` keep their words, because their offers fail before the profile is looked at. `development/profile_names.py` has a row for each profile name. | whoever wants to run these profiles: print the member, take the two refusals away, and give both profiles a place in the edition's table |
| **Names** | In editions E1 and E2, a name of a definition, a parameter or a site is an ASCII letter or underscore, then ASCII letters, digits, underscores or hyphens. So is a label that a literal reads. Any other is refused when the image is built. The reference takes every name that is not empty and has no dot, and every label ([PROGRAM-INPUT.md](../../reference/ocaml/PROGRAM-INPUT.md)). Edition E3 follows the reference. All refuse a parameter or a site named `entry`, and a parameter named like a site of its definition. | A named limit: no image gives a wrong answer (P1REV). | nothing planned |
| **No parameter** | In edition E1 a definition or a call without arguments is refused at Read. | The reference refuses the call, too. It runs a program of b2-pair or b3-pair with such a definition that nothing calls. | nothing planned |
| **Labels** | In editions E1 and E2 the labels `canonical` and `hash` must be K0 and H0. The writer of the offer refuses others by name, and so does every image. | The reference takes any text there. Only in edition E3 does it want these two. | nothing planned |
| **Report only** | In edition E1 a program with a tuple or a case is refused at Read. | The reference answers a b2-pair or b3-pair start with one such site by the report `missing-operation-row`. | nothing planned |
| **N1, a limit of `ref()`** | It marks a null block as a failed line and cannot name the fault itself. With no earlier refusal the run would end as a storage stop. | By reading, no path does that: an earlier check refuses first (P2R2, P2REV3). | the next change to a1_records.c, if one is wanted |
| **Unwind table** | The strict check does not compare the unwind table with the instructions that move the stack pointer. | Claude Rev2's own reader found the two equal in all 259 images it read (B4AREV). | nothing planned |
| **F6** | as in A-1a's section | unchanged | nothing planned |
| **The name in E3** | No line shows that a discarded name is freed. | `forget(k)` in a1_runtime.c, line 591, by reading (ACCB). | a line after it, at the recorder's next change |
| **IX0Lx's line** | No frozen file names the line that this plant prints. | The comparer names it, and the Math role derived the same line from the plant's code (ACCB). | the frozen row or the manifest, at their next change |
| **Two sets in one frame** | No recording and no frozen row ends with two argument sets open in one frame. | The loop in `a1_abandon`, by reading, and the Math role's interpreter (ACCB). | nothing planned; NC1's program with W = 5 would show it |
| **The order of `_PLANTS`** | The pin check matches this table of a1_recording.py by position, and no comment there says so. | Exchanging two of its rows makes the check fail (PINREV). | a comment beside it, at the recorder's next change |
| **A word in 22.3** | ERRATUM-22's table speaks only of a filled argument that a caller holds, not of an operand. | By 22.2 an operand is the same kind of cell, so NC1 covers it (ACCB). | the next erratum |

### Inherited, and not passes

- SOURCE. G2's 36 established mismatches with the reference, and the one row that it records as `incomplete`, legacy row 76, recur unchanged (M1). M1's row 076 stays UNRESOLVED.
- SOURCE. The pin check was on HOLD when A-1b was installed, with 40 new places that its rules did not know (INSTALL). Each was then matched to the tracked start that it names, and the repair was committed with A-1b. The check passes with nothing unresolved (PINREV).

### Limits of the evidence

- **Two checks of the measurer were changed after their results were seen.** The second judge first passed 150 of the 152 planted rows, and 152 after one rule was changed; the two rows are IX0Lx's. The reader of the recordings first held 16 of 34, and 34 after its change. The Math role judged both: neither is fitted to the data, and on these 17 images the new reader accepts nothing that it should not (ACCB). It does not check the place of the plant's own line, and it compares that line only with the launched row's. The Math role's comparison covers both. Both versions are kept (M2).
- **TP2 and GROW_PROJECTION_1** have no frozen order of releases. Their recordings are read against an order derived from the specification.
- **The order of releases inside an image** is not shown by the records. The printed code is checked, and the recordings show it for their 17 images.
- **The old checker.** The optional comparison of the new sparse comparer with its older files was NOT RUN (INSTALL).
- **A-1c at the A-1b measurement** (PARTIAL exit 2026-12-19). Batch C had 74 A-1c rows. SJ later added 16 distinct rows checked on the regular OCaml reference only. Neither set ran as compiled A-1c in this measurement. The later SJ rows earn no compiled credit. The original note records their arrival after measurement (a2eecbe).
- **The recorded images** are diagnostic. They had no strict check, and they earn no agreement and no cleanup credit.

### Evidence

| Key | Package | Seal |
|---|---|---|
| M1 | 2026-12-19-CLAUDE-MEASURE-M2-A1B-MEASUREMENT-1 | 5039b05e7e4b |
| M2 | 2026-12-19-CLAUDE-MEASURE-M2-A1B-MEASUREMENT-2 | 88e4f035842a |
| ACCA | 2026-12-19-CLAUDE-MATH-M2-A1B-FINAL-BYTES-ACCOUNT | cb9b2a6ac6e1 |
| ACCB | 2026-12-19-CLAUDE-MATH-M2-A1B-RECORDINGS-ACCOUNT | de0f60812165 |
| REMEAS | 2026-12-17-CLAUDE-MEASURE-M2-A1A-REMEASUREMENT | 181a4b2abeeb |
| PINREV | 2026-12-19-CODEX-G-A1B-PIN-CLASSES-REVIEW | d082ea7017e9 |
| MEAS | 2026-12-17-CLAUDE-MEASURE-M2-A1A-MEASUREMENT | aff137757cac |
| INSTALL | 2026-12-19-CODEX-Y-A1B-COMBINED-INSTALL | d178492c4a92 |
| P1REV | 2026-12-18-CODEX-C-M2-A1B-P1-R2-RECHECK | e108ed4cf306 |
| P2R1 | 2026-12-18-CODEX-D-M2-A1B-P2-R1 | 105941460d30 |
| P2REV1 | 2026-12-18-CODEX-C-M2-A1B-P2-REVIEW | bacc1d9773a4 |
| P2REV2 | 2026-12-18-CLAUDE-REV2-M2-A1B-P2-R1-RECHECK | fad76fc23b23 |
| P2R2 | 2026-12-18-CLAUDE-C-M2-A1B-P2-R2 | 3530106d8e02 |
| P2REV3 | 2026-12-19-CLAUDE-REV2-M2-A1B-P2-R2-RECHECK | b1ba453cdb2d |
| B4AREV | 2026-12-18-CLAUDE-REV2-M2-B4A-REVIEW | 485eade6254c |
| SIZEDREV | 2026-12-18-CLAUDE-REV2-M2-SIZED-READ-REVIEW | 1835fabd27a8 |
| B4BR1 | 2026-12-18-CLAUDE-C-M2-B4B-R1 | 7e45c02a92a7 |
| B4BREV1 | 2026-12-18-CLAUDE-REV2-M2-B4B-R1-REVIEW | 92007cdeac41 |
| B4BREV | 2026-12-19-CLAUDE-REV2-M2-B4B-R2-RECHECK | b8782fb95496 |
| ACC1 | 2026-12-18-CLAUDE-MATH-M2-A1B-P2-R1-ACCOUNT | be1a57484191 |
| ACC0 | 2026-12-18-CLAUDE-MATH-M2-A1B-P2-ACCOUNT | 11d7313e8b26 |
| E22 | 2026-12-18-CLAUDE-ARCH-SPEC-A1-R6-ERRATUM-22-R3 | 0c43ecfe46e6 |
| E24 | 2026-12-18-CLAUDE-ARCH-SPEC-A1-R6-ERRATUM-24 | 73333035d2cb |

## Self calls in the images of A-1c and A-2: one open item

These pieces have no section yet. This item is written down early, so that it isn't forgotten.

| Item | What is missing | What it rests on now | Closed by |
|---|---|---|---|
| **The checks of a jump** | In `a1_jump` the images of editions E1 and E2 check argument j only after they have moved the arguments before it. The specification of milestone 2 (S3, B10) wants every check before the first move. Images of edition E3 do that. | SOURCE, by reading `runtime/a1_runtime.c`. The checks and their messages are the same, and a refusal ends the run as an internal fault, with no line after it. INFERENCE: only the place of the earlier owners at that moment differs, and the call has checked all of these arguments before. | the next change to that part of the runtime, because the object code of those images stays as it is until then |
