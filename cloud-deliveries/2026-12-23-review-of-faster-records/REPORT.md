# Which patch for faster records do we install, and can we rely on the other numbers?

**Install `RECOMMENDED.patch`** (PROPOSED): RUNS.patch together with the macro, and one comment. It writes the same bytes as the base in every run here and saves about 15 to 20 % of the time of a run, except on one very wide sum.

| Result | Commit reviewed | Verdict |
|---|---|---|
| 0325, macro.patch | a9ec85d5 | **PASS WITH NITS**: right as it is; its condition (an argument is read twice) belongs in the C text |
| 0325, clean.patch | a9ec85d5 | **RETURN**: right bytes, but `end - first` is a pointer difference, which our own scan `c_forms.py` reports (m1_records.c:53, `pointer-subtraction`; base, macro and RUNS: nothing). RUNS.patch does the same work without it |
| 0315, first version | f8b4a463 | **PASS WITH NITS** as a measurement, not for installation: the same clean.patch; 345 changed lines where the macro needs one; its third part (balance) changes how memory is asked for and gains nothing |
| 0322, stack room | c5501520 | **PASS WITH NITS**: the numbers are right for gcc on Linux; on the Windows ABI they are 16 to 32 bytes higher and two limits are one lower |
| 0314, faults that tests miss | 19c82a4d | **PASS WITH NITS** for the measurements. Its proposal to keep the 17 documents isn't supported: our own checks notice the same faults |

**Still open**
1. NOT RUN: the pinned Windows gcc 16.2, the assembly reader, `check_pins.py`, `a1_offer.py`, `a1_release.py`, `a1_jumps.py`. They need the PC. Do them before the installation.
2. No start file of any edition writes an escape (0 of 57 MB). A test of names with a quote, a backslash and a control byte in edition 1 should go along with the patch; `patches-checks/limits.py escapes` is one.
3. For the owner to see, not caused by any patch: for `frozen/A1/batch-A/starts/MR-schedule.json` the evaluator refuses the document (exit 2), while the compiled program writes a `missing-operation-row` report. I didn't look for the reason.

Everything below is SOURCE (read or run here, on Linux with gcc 13.3 unless said otherwise), except where marked. The base is e28a039.

## 1. The patches, by reading
| Question | Answer |
|---|---|
| Can a byte change? | No. `P(x)` was `put(l,x)`, and `put` is `append(l,s,strlen(s))`: the same call with the same length. In `string`, bytes that were appended one at a time are appended in one piece, in the same order |
| Can a length be wrong? | No. It is `strlen` of the text, never `sizeof`, so a pointer can't give the length 8. In RUNS the count stops at NUL, since 0 < 32 |
| Which arguments aren't fixed texts? | 36 of 604 calls: 19 read a pointer, 17 choose between texts. None has a call, an assignment or a step, so reading it twice gives the same text |
| What if someone later writes one with a side effect? | `i--` in the argument is refused by gcc (`-Wsequence-point` with `-Werror`). A function call that changes something is **not** refused: planted, it writes wrong bytes in 24 of 200 runs. Hence the comment in the patch |
| Would a compiler with other settings see it? | Only as time. Without built-in functions `strlen` is really called, with the same result. Tried: gcc 12 `-fno-builtin`, gcc 14 `-O2` and `-O3`, clang, and the development build; same bytes everywhere. `-flto` didn't finish: NOT RUN |
| Do editions 1 and 2 use the same code? | Yes: `a1_bundle.UNITS` makes m1_records.c from a1_records.c for all editions. Only edition 1 accepts names with escapes, so only there does the escape branch run |
| The limit of a record (4,000,000 bytes) | Same outcome. A line fails exactly when its whole length passes the limit, however it is cut. The digit text of an event can end elsewhere when it fails, but an event with failed digits never prints them |
| Requests for memory | A name of over 256 bytes can skip a step of doubling. The final size is the same. By reading only: faults in memory were not planted |

## 2. The same bytes
Writers: base, clean, macro, clean with macro, RUNS, RUNS with macro. Compared: exit, stdout, stderr and the account of memory, under both observers.

| Programs | Documents | Runs of each writer | Runs where a writer differs |
|---|---|---|---|
| All start files of editions 1, 2 and 3 | 227 | 418 | **0** |
| All frozen starts (editions 1 and 2) | 549 | 982 | **0** |
| Own drawn programs (`draw.py`) | 2,000 | 4,000 | **0** |
| Names with escapes, edition 1, against the frozen stream | 542 | 1,084 | **0** |
| Every small limit from 1 byte to past the longest line; names of 300 bytes: a selection | 4 | 16,053 | **0** |

Endings, counted by kind (runs):

| | returns, reader answers | cut by the grant | scheduled stop | stack guard | report before entry | both sides refuse | not compiled |
|---|---|---|---|---|---|---|---|
| Edition 1 | 8 | | | | 2 | | |
| Edition 2 | 10 | 32 | | | 2 | | |
| Edition 3 | 182 | 172 | | 2 | 4 | 4 | 36 (rules) |
| Drawn | 1,946 | 780 | 544 | | 264 | 466 | |

- The base equals the evaluator in all drawn runs and in all start files but `DC-ordinary`, which needs more than the 64 frames of an image. Of the frozen starts four differ, for every writer alike: SJ4, DC3 and DC7 (the same limit of 64) and MR-schedule (open point 3).
- The drawn programs have no rules, which the compiler doesn't take yet.
- **Planted faults, all seen:** a piece one byte short (169 of 200 runs), a lost closing quote (169), bytes from 128 on taken as signed (55), `sizeof` for `strlen` (157), an argument with a side effect (24), no backslash among the escapes (20 of 316 runs with escapes), a limit one byte early (4 of 5,999 limits).
- **The repository's own checks**, on base and with RECOMMENDED.patch: a1_case, a1_form, a1_order, a1_kinds, a1_analysis, e3_offer, e3_shared, e3_stops. No failure, and the same printed result.

## 3. Time
Nine runs each, the writers taking turns, machine idle (`wall.out`). Median in ms, with the lowest and highest run.

| Family | base | clean | macro | clean + macro | RUNS | RUNS + macro |
|---|---|---|---|---|---|---|
| chain-512 | 27.0 (26.0–29.7) | 24.6 (22.9–33.3) | 25.1 (23.6–31.4) | 22.0 (21.2–23.9) | 23.8 (23.4–31.4) | **22.0** (21.4–25.1) |
| live-64 | 11.1 (10.0–14.8) | 10.4 (9.2–12.8) | 10.0 (9.4–13.7) | 10.5 (8.6–11.7) | 11.8 (9.6–13.9) | **9.3** (8.7–12.2) |
| equal-64 | 12.7 (10.1–14.6) | 12.0 (9.3–14.4) | 10.3 (9.4–13.1) | 9.1 (8.1–10.0) | 9.7 (9.3–12.8) | **9.2** (8.6–11.4) |
| deep-32 | 6.1 (5.4–7.4) | 5.4 (5.0–6.8) | 5.6 (5.0–6.6) | 5.0 (4.7–5.8) | 5.4 (5.1–6.9) | **5.4** (4.6–5.8) |
| wide-2048 | 3.5 (3.3–4.2) | 3.8 (3.5–4.7) | 3.5 (3.2–4.2) | 3.5 (3.3–4.5) | 3.5 (3.3–3.8) | **3.7** (3.0–5.0) |

Instructions of a run, which don't depend on the load (`instructions.out`), against base:

| Family | clean | macro | clean + macro | RUNS | RUNS + macro |
|---|---|---|---|---|---|
| chain-512 | -17 % | -9 % | -26 % | -16 % | **-24 %** |
| live-64 | -12 % | -11 % | -23 % | -11 % | **-22 %** |
| equal-64 | -13 % | -11 % | -24 % | -11 % | **-23 %** |
| deep-32 | -14 % | -8 % | -22 % | -12 % | **-21 %** |
| wide-2048 | 0 % | -8 % | -8 % | 0 % | **-8 %** |

- RUNS + macro against base in the same round, median: 17, 17, 17 and 15 % faster on the first four families. On `wide` the times show nothing. An earlier run, with some other load on the machine, gave 21, 14, 17 and 14 % (`wall-first.out`).
- The times don't separate the two combinations; clean + macro executes about 2 % fewer instructions. The scan decides, not the speed.
- The author's 24.9 % on chain and 5.4 % on wide are at the upper edge or outside of what I see. The author does say that wide shows no clear gain.

## 4. The recommendation: RECOMMENDED.patch
One patch on the base, in one file. Its machine code equals that of the tested RUNS + macro in all three editions and both builds, with gcc 13 and with a Windows gcc 13 (`same_object.out`).

Why no byte can change:
1. **The macro.** The old `P(x)` calls `put(l,x)`, which calls `append(l,x,strlen(x))`. The new one calls that `append` directly. All 604 arguments are fixed texts, pointers or a choice between texts, so reading one twice gives the same text.
2. **The string.** The loop appends all bytes up to the next byte below 32, quote, backslash or end. Those are exactly the bytes that the old loop appended one by one in its `default` branch. At the end it leaves. Otherwise it writes the same escape as before and goes on behind it. In `default` only bytes below 32 are left, so the inner test isn't needed.
3. **`append`** copies n bytes, or fails when the whole would pass the limit. Two calls with n and m bytes give the same line as one with n + m, and fail in the same cases.

The scan reports nothing. With the Windows gcc 13 no new kind of instruction and no new callee appears in the writer; the frame of `string` grows from 48 to 64 bytes.

## 5. 0322: stack room (details in `0322/REVIEW.md`)
| Root frame, old → new | gcc 13 and 14, Linux | Windows ABI, mingw gcc 13 | clang 18 |
|---|---|---|---|
| 1,000 flat branches | 72,208 → 256 (as the author) | 72,224 → 288 | 72,200 → 248 |
| 1,000 calls of two arguments | 136,256 → 336 (as the author) | 136,272 → 368 | 168,200 → 80,248 |
| Nested through the subject, first refused (new) | 80 | **79** | 80 |
| Unequal branches, first refused (new) | 158 | **157** | 159 |

- **Does an estimate ever lie below what gcc uses? No, for gcc.** Its reported frame equals the machine code in all 5,442 functions, with gcc 11 to 14 and mingw 13. The bound B was reached exactly in 662 of 698 runs, not reached in 36 that stopped early, and never passed.
- **For clang yes:** it leaves out the 8 bytes of the return address, so B is up to 512 too low. We don't build with clang.
- The author's fitted formula `round_up16(24*cells+128)` is 16 to 32 too low on Windows. It guards nothing: the compiler takes measured frames.
- I repeated the two families of 1,000 branches with a script of my own (`0322/spot.py`): the same numbers.
- Nits: the headline numbers don't say "gcc on Linux"; the constant size for calls depends on gcc sharing arrays, which the report doesn't say; of the 327 equal old/new pairs only 214 return a value.
- NOT RUN: gcc 16.2, any Windows program, the families "nested" and "held".

## 6. 0314: are the 17 documents needed? (details in `0314/REVIEW.md`)
**No.** Beside the 200 start files and the repository's own checks they add nothing.

| Tests | Notice, of the author's 145 reachable name faults | Notice, of our 11 own faults that can show |
|---|---|---|
| 200 start files of edition 3 | 136 (as the author) | 7 |
| The repository's checks | all 9 that the start files miss | 11 |
| The 132 documents of 0320 | 7 of those 9 | 9 |
| The 17 | 145 (as the author) | **5** |

- The 17 were chosen for renamed members. Of our faults, planted in conditions, order or operands, they miss six.
- 15 of the 17 already are in the start files or in the 52 documents of 0304. Of the two new ones, N48 adds nothing.
- The author never compares with the repository's own checks. That is the gap in the argument.
- PROPOSED: where the 132 run without those checks, add one document, `0314/add-this-one.json`. It shows the two faults that the 132 miss (K034, K070) and a third that no document of edition 3 shows: a `get` of a formed part that names the tuple instead of the part.
- I repeated these three faults on all 200 start files and on that document with a script of my own (`0314/spot.py`), and K034 with `a1_analysis.py` (76 failing rows): confirmed.
- Twelve own faults were planted. One can't show (INFERENCE from the text); its spelling was changed after the freeze because gcc refused it.
- NOT RUN: the author's three faults in a program's report text, N16, twins under planted writers; and the repository's checks weren't run against each of the 136 faults that the start files notice.

## 7. To repeat
Sections 5 and 6 were run by two subagents; I read their reviews and repeated the decisive rows. With W a new folder each time and REF the evaluator (`sh shared/build_reference.sh REPO FOLDER` makes FOLDER/ref):
```
python3 -B patches-checks/bytes.py W REF editions | frozen | drawn 0 250 | plants 0 100      [--cc "gcc-14 -O2"] [--development]
python3 -B patches-checks/limits.py W limits 0..4 | escapes
python3 -B patches-checks/timing.py W wall 9 | instructions
SystemRoot=/ python3 -B patches-checks/scan.py W        python3 -B patches-checks/same_object.py W
```
`patches/` has the author's patches and RUNS.patch as they were delivered. My expectations before the runs are in `EXPECTED.md`; they held, but for RUNS alone, which saved 9.5 % on chain and not at least 10 %.

Lessons: a set of documents that catches every renamed member shows only that each line is reached; plant wrong conditions, orders and operands before calling a set sufficient (0314/REVIEW.md).
New ideas: PROPOSED (1) run `c_forms.py` on every patch of a runtime file before it is delivered, since the same pointer difference came back in 0315 and 0325 (card template); (2) let the limit of a record come from the environment in a test build, so that one build tries every limit (`limits.py`, for the development checks); (3) build frames with mingw gcc on Linux, which shows the limits of the Windows ABI without the PC (stack reviews).
