# Fuzzing the numbers, the reader of offers and the run behind it

SOURCE unless a line says INFERENCE or PROPOSED. Repository at commit 7bae139. No file of the repository was changed. Ubuntu on x86-64, gcc 13,
clang 18, four cores shared with other work, so the times are rough. Author evidence only: nobody else has run these scripts.
Edition words: E1 has `LOOM_A1`, E2 also `LOOM_A2`, E3 also `LOOM_A3`. The unit `m1_admission.c` of a bundle is `runtime/a1_nat.c`.

## Finds

**No undefined behaviour, no memory fault, no leak, no use of an unset value and no wrong number was found** in the runs below.
Four other things were found. None of them is a memory fault, and the third is a question about a page.

1. **E1 starts a program whose literal has no entry in the pool.** `runtime/a1_runtime.c:228` (`seed`) does not look for it. The event finds no block at
   line 1432 and the run ends with `empty read source t1`, exit 2, after the record of the entry is already on stdout. The account of blocks closes.
   A real start can reach it: `a1_emit.prepare` and the emitter take such a start in E1 (`finds.py`, a pool without the label `gone`). E2 and E3
   refuse it twice, in `a2_subject.py` and in `check_catalogue`. The older `runtime/m1_admission.c:165` to 171 also checks its constants before entry.
   PROPOSED: in `seed`, after the pool is read, refuse with M1_INVALID when a literal of the image names no entry; and the same check in `a1_emit.prepare`.
2. **A pre-entry report has no limit on its bytes.** `runtime/a1_records.c:750` (`a1_report`) never sets `l->limit`, while the records of events, lets,
   analyses and the projection stop at `A1_RECORD_BYTES`, 4,000,000. An offer of 7,800,578 bytes gives one E3 report of 11,700,378 bytes with exit 0, because
   the label is written three times. That is more than the 8,000,000 bytes that the launcher takes, so the launcher would call the run CAPPED
   (INFERENCE from `machine/launcher.py:22`; the launcher was not run). PROPOSED: set `limit` and `at_limit="record bytes"` there from E2 on, as `a1_project` does.
3. **The reader of E2 takes the members of the offer in any order.** `editions/E2/EDITION.md:29` allows permutations within the final three members only.
   `integration/child.c:557` calls `object` with tail 0. `finds.py` gives the members in the opposite order and gets exit 0, in E2 and in E3.
   E3 names the same framing, and no line on the order was found there.
   Judged again for REPORT.md: this is no fault of the reader, and a fixed order must NOT be built in. The page asks for the order of the start's own document, which the reader
   never sees, and 606 of the 702 frozen E2 offers read have their members in alphabetical order. A reader with one fixed order would refuse them.
4. **Time grows with the square of the input in three places.** See the next section. The launcher stops a child after 12 s (`machine/launcher.py:23`),
   so such a start ends as CAPPED and never gives a wrong answer (INFERENCE).

Each of the four depends on no compiler, so the 64-bit Windows image is INFERRED to do the same.

## Time

`reader_times.py --limit 12`, CPU seconds of a whole image. -O0 is the level that the lab takes for the team's flags. The last column is an INFERENCE from the exponent (1.9 to 2.3).

| Offer | Measured, -O0 | Measured, -O2 | About, at 8,000,000 bytes, -O0 / -O2 |
|---|---|---|---|
| E1, one decimal numeral, offered | 250,499 bytes 16.9 s | 250,499 bytes 12.1 s | 18,000 s / 13,000 s |
| E2, one decimal numeral, which no root reaches | 500,523 bytes 25.7 s | 1,000,523 bytes 41.2 s | 5,800 s / 2,600 s |
| E3, the same | 250,552 bytes 13.1 s | 500,552 bytes 20.7 s | 11,000 s / 5,700 s |
| E3, one binary numeral, offered, so its decimal text is printed | 1,000,567 bytes 15.5 s | 1,000,567 bytes 13.7 s | 840 s / 850 s |
| E1, many handles | 2,000,495 bytes 25.2 s | 2,000,495 bytes 21.0 s | 510 s / 390 s |
| E1, many entries | 2,000,498 bytes 48.5 s | 1,000,490 bytes 12.7 s | 800 s / 1,400 s |
| E2, many entries with names that crowd the index | 2,000,515 bytes 23.4 s | 2,000,515 bytes 14.1 s | 360 s / 290 s |
| E3, many handles with names that crowd the index | 2,000,541 bytes 30.7 s | 2,000,541 bytes 24.5 s | 520 s / 390 s |

- Numerals: `m1_nat.c:32` (`m1_nat_parse`) and `m1_nat.c:91` (`m1_nat_decimal`) take one digit in each pass over the limbs. E3 reads each numeral twice
  (`a1_runtime.c:355` and 586), and an E2 numeral that a root reaches is read twice too (465 and 588).
- E1 compares each new name with all earlier ones (`child.c:491`), and each value with all earlier ones (`a1_runtime.c:247`).
- `a1_runtime.c:171` to 301: `text_hash` has no secret and the index goes to the next free place. Names whose places all lie in the first 64th of the table form one block of full
  places. One name in 64 is such a one, so they are cheap to find, but only a hostile offer has them. 8 MB with common names take 0.3 s.

PROPOSED for the numerals: nine digits in each pass. `proposed_numerals.py` has the exact text, on a scratch copy. 1,647,076 operations agreed with Python
under gcc's and clang's address sanitizer, and the time fell from 4.24 to 0.49 s (E1, 125,499 bytes, -O0) and from 3.81 to 0.45 s (E3, binary, 500,566 bytes, -O0).
It stays quadratic; a bound on the digits of a numeral would be a decision of the edition.
PROPOSED for the names: give E1's reader the index of E2; against crowding, sort the names (n log n for any input).

Not slow, at 7.1 to 8.0 MB: a binary numeral that is not printed (0.11 s), a chain of 250,000 tuples (0.32 s), a tuple of 1,600,000 slots (0.13 s), a tower of tuples that
doubles at each level, offered or reserved (0.39 s at most; stopped by the projection's bytes or by the bound of 100,000 entries).

## What ran

### Numbers against Python (`nat_check.py`)

Right answers come from Python's integers and from the price rows of the editions. Each operand has exactly its own storage, and a result has the storage that the scan asked for;
beside it the same operation with one limb less must refuse and with one more must give the same number. The order and the number of the digit reads are checked too.
All x, y < 300; every width 1 to 200 at 2^k−1, 2^k, 2^k+1; widths around multiples of 32 up to 8,001 bits; random and long-run operands up to 20,000 bits.

| Build | Operations | Differences | Wall |
|---|---|---|---|
| gcc address+undefined | 4,058,052 | 0 | 213 s |
| clang address+undefined | 3,034,590 | 0 | 215 s |
| clang memory | 3,832,901 | 0 | 212 s |

Of the 10,925,543 operations: 2,560,936 pairs of numbers and 670,066 single numbers (3 × 90,000 exhaustive pairs among them), 331,450 texts to parse, 194,246 balances and clamps, 161,558 comparisons
by length, 161,557 binary numerals, 6,845,721 prices, and 9 reservations of storage that no host has. One pair answers for both sums and differences.

### Offers made by structure (`reader_check.py`)

`reader_gen.py` varies the pool (numerals in both spellings, tuples, cases, shared and missing entries, cycles, repeats, chains of 700), handles, reserved labels, declarations, grants, selection, schedule, observer,
strings with escapes, blanks and the order of members, and then spoils about half of the texts. A separate Python model says for each text whether it is an offer, whether it fits the
image, and which faults the catalogue has. The reader must agree, main must agree with its own body, every output line must be JSON, and blocks and owners must close.

| Run | Documents E1 / E2 / E3 | Faults | Wall |
|---|---|---|---|
| gcc address, seed 11 | 58,400 / 53,200 / 58,400 | 0 | 3 × 200 s |
| gcc address, seed 31, and clang memory, seed 32, after more E1 programs and strings | 27,600 and 12,000 / – / – | 0 | 60 + 41 s |
| clang memory, seed 12 | 24,800 / 21,600 / 22,000 | 0 | 3 × 101 s |
| gcc address, each allocation refused once, at most 400 a run, seed 13 | 11,160 / 8,360 / 8,800 | 0 | 3 × 100 s |
| gcc address, development mode, seed 14 | 19,200 / 15,200 / 16,800 | 0 | 3 × 60 s |
| whole processes, gcc address, seed 15 | 1,500 / 1,500 / 1,500 | 0 | 132 s |
| whole processes, clang memory, seed 16 | 500 / 500 / 500 | 0 | 47 s |
| gcc -O0, gcc -O2, clang -O3 and gcc address give the same bytes (`reader_same.py`, seed 2) | 16,500 / 11,700 / 15,600 | 0 | 3 × 60 s |
| the frame's bounds and one very long thing (`reader_edges.py`), gcc address and clang memory | 62 cases each | 0 | 6 + 8 s |

Answers in the run with seed 11 (E1 / E2 / E3): refused as no offer 33,026 / 23,700 / 28,548; not for this image 6,756 / 3,435 / 7,840; fault of the catalogue 4,097 / 9,961 / 8,640;
run to its end 8,991 / 11,861 / 7,863; a report 3,103 / 3,338 / 2,600; more than one pre-entry fault 2,175 / 608 / 525; output cut by the harness's bound of 2,000 writes 215 / 291 / 182;
find 1 above 37 / – / –; the projection's limit – / 6 / –; not supported or over the bound of the walk – / – / 2,202.

The first pass of the processes with seed 15 called nine loops with a very large grant faults: the lab stops an image that writes too much. The check now counts them as cut, and the numbers above are from the second pass.

### libFuzzer (`reader_fuzz.py`)

The whole of main and, with buffers of the exact size, its body. A mutator for JSON values and the made offers as seeds. Several programs lie in one image; the subject digest picks one. A leak is looked for after each document.

| Run | Documents E1 / E2 / E3 | Finds | Wall |
|---|---|---|---|
| address+undefined, one allocation refused by most documents, seed 2 | 4,558,345 / 3,275,344 / 2,222,710 | 0 | 3 × 481 s |
| address+undefined, seed 4 | 3,973,270 / 4,618,589 / 2,799,910 | 0 | 3 × 481 s |
| address+undefined, refusals, development mode, seed 5 | 1,952,263 / 1,629,829 / 1,094,258 | 0 | 3 × 151 s |
| address+undefined, refusals, seed 6 | 2,001,227 / 1,664,722 / 1,239,924 | 0 | 3 × 151 s |
| memory, seed 3 | 2,859,993 / 3,290,783 / 2,426,356 | 0 | 3 × 241 s |

39,607,523 documents in all, of at most 5,000 bytes. The first memory runs stopped within seconds on reports in my own mutator, since libFuzzer's library is not built for memory sanitizer. That was
mended in the harness, and no report was in the runtime. Seed 2 ran before loops with growing values and some E3 programs were added, and seeds 2, 4, 5, 11 to 16 before three E1 programs were.

### Planted faults

- `nat_check.py --plants`: 13 faults, among them a lost carry, a lost borrow, storage one limb short and the price without its limit. Each was seen by at least two of the three builds, at the latest after 13,708 right answers.
  The two plants that only write past the end are not seen by the memory build, as expected.
- `reader_plants.py`: 18 rows, all seen within 8 s: a short text buffer, a leak in main and one in the runtime, unset fields, a missing end check, five wrong acceptances, a lost release, a missing test of an allocation, a short limb.
  The buffer `length+1` has room to spare: a document always opens with `{"`, and such a text decodes to at most length−2 bytes. So a buffer of `length` bytes would show no fault; the plant takes one byte less than the need, length−3.
- `reader_same.py EDITION 20 1 planted`: a wrong digit in one of the four builds was seen in the first 300 documents.

### Lines that ran (`cover.py`, llvm-cov: the corpora of libFuzzer and 3,000 made documents for each edition)

| | E1 | E2 | E3 |
|---|---|---|---|
| child.c | 344 of 351 | 329 of 371 | 409 of 452 |
| m1_nat.c (all 102 in the numbers' run) | 80 | 80 | 84 |
| a1_nat.c (all 92 in the numbers' run) | 92 | 92 | 91 |
| a1_runtime.c | 624 of 715 | 988 of 1,080 | 1,158 of 1,252 |
| a1_records.c | 524 of 532 | 672 of 734 | 736 of 793 |

What did not run: in child.c the two stops of the frame, which `reader_edges.py` runs, the failure of `_setmode`, and in E2 and E3 the code of escapes and statements, which these editions cannot reach. In a1_runtime.c nearly all
is the text of inner faults (dead block, wrong holder, wrong producer) and, since each run releases its cells first, the walk of formed blocks that are still held at close.

### Unsigned numbers that wrap (`inventory.py`)

C allows these. Clang names 17 places in the runtime's units and in no case a lost bit in an implicit conversion. All are of three harmless kinds: `i--` as a loop's test at 0, the product of the hash (`a1_runtime.c:171`), and the
difference of two limbs, of which only the low 32 bits are used (`a1_nat.c:108`).

## Again

    LOOM_LAB=<scratch folder> sh campaign.sh numbers     # about 45 min
    LOOM_LAB=<scratch folder> sh campaign.sh fuzz        # about 71 min
    LOOM_LAB=<scratch folder> sh campaign.sh plants      # 1 min;  also: edges, times (10 min)
    python3 -B finds.py;  python3 -B proposed_numerals.py;  python3 -B cover.py 3000;  python3 -B inventory.py 600;  python3 -B reader_same.py 2 60 2

The steps were run one by one with these arguments, apart from: memory runs of libFuzzer with 240 s, not 300, and the seeds 6, 31 and 32 beside it
(`reader_fuzz.py E fuzz-asan 150 --refuse --seed 6`, `reader_check.py 1 gcc-asan 60 --seed 31`, `reader_check.py 1 clang-msan 40 --seed 32`). libFuzzer stops by time, so its counts differ from run to run.

## NOT RUN

- Nothing ran on Windows, with MinGW-w64, or with its C library (`printf` of `%zu`, pipes, `_setmode`). `../shim` stands in for the host.
- The launcher, and so its verdict on finds 2 and 4.
- Valgrind. The two sanitizers cover its ground here.
- Whether the records are right. They are parsed as JSON and compared between compilers, not with the reference evaluator or a model. The count of pre-entry faults has no model either.
- Offers over 5,000 bytes under libFuzzer; larger ones only in the made offers, in `reader_edges.py` and `reader_times.py`. Arithmetic in an image on numerals of megabytes.
- Programs of our own beyond six loops and four one-line programs; the runtime takes the generated program as given, and it was never varied against its checks.
- Two refused allocations in one run, and the refusal of a write other than at the end of the harness's bound. The estimates of time at 8,000,000 bytes were not run to the end.
