# Milestone 2: pieces that have exited, and what each left open

Each section is written when a piece exits. The frozen tables and the packages named here are the evidence, and this page only points to them. Packages are in the review archive, outside this repository. Each is cited by a key. The table at the end of the section gives its folder and the first 12 digits of the SHA-256 of its OUTPUT_BINDINGS.json. The commit that adds a section binds the full values.

SOURCE means read from the named evidence. INFERENCE means a reading of it.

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

### Inherited, and not passes

- SOURCE. The first measurement FAILED on rows 168 and 169 of batch A and on one control of the strict image check (MEAS). The check was repaired, every plan was checked again, and both rows and the control then passed (REMEAS).
- SOURCE. G2's 36 established mismatches with the reference, and its one incomplete row, legacy row 76, recur unchanged (MEAS).
- SOURCE. M1's row 076 stays UNRESOLVED, with the owner's separate credit recorded in [M1's page](../m1/OPEN-ITEM.md).

### Limits of the evidence

- **The release order in the printed code** is not checked by the emitter. SOURCE: swapping two printed releases changed no output and left zero held (R1F). A-1b part 2 adds the check.
- **Rows 108 and 109** accept any of 31 wrapped values. Claude Arch widened the set after seeing the planted line, under a rule sealed before that (FD1RULES).
- **The reference changed after the measurement** (856dec4). Every frozen A1 start gives the same bytes under the new one (R2).
- **Rows of later pieces** were not run: 288 installed rows belong to A-1b and 74 to A-1c.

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
