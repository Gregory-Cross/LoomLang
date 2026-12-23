PASS WITH NITS. TRIAL.patch writes the right bytes and saves time, but don't take its text over as it stands: its pointer difference `end - first` is reported by the repository's own source scan (c_forms.py: 0 findings before, 1 after, exit 1), and its comment calls itself a scratch trial. RUNS.patch here has neither fault and passes the same tests.

**Use it for:** the finding that record assembly dominates these programs, the byte safety of bulk copying, and a saving of about 21 % (chain) and 12 % (live) of the instructions a run executes.
**Correct first:** the pointer difference and the comment (or take RUNS.patch); HOTSPOTS.md item 7 (wrong file).
**Still open:** a build with the pinned Windows gcc, the assembly reader on it, `a1_release.py`, `a1_offer.py`, `a1_jumps.py`, `check_pins.py`: NOT RUN. A quiet timing run.

Base: e674e459. a1_records.c there has the digest that the author's SOURCE-SHA256.txt gives (SOURCE), so the older base of the report makes no difference. The patch applies cleanly (`git apply --check`).

## 1. By reading (SOURCE: a1_records.c, `append` line 15, `put` 39, `string` 40)
| Question | Answer |
|---|---|
| Wrong byte, read past the end | Neither. The scan reads unsigned bytes and stops at NUL, since 0 < 32. If it stops anywhere else, the old loop starts again at the first byte; only the quote was written |
| Which bytes can come in | Labels of the offer, choice names, constants of the C text. child.c refuses NUL, raw bytes below 32 and bad UTF-8. Bytes >= 128 and DEL come in and are plain in the old and the new text |
| Overlap | None. No caller passes text of the line itself. The one append from line to line (digit reads) doesn't use `string` |
| Empty string | `append` returns at n = 0, as before |
| Limit of a record (4,000,000) | Same record stops, same text. Only the unused `length` of the failed line is smaller |
| Storage requests | Same number, sizes and order for every label of at most 256 bytes: the line has at least 256 bytes, so such a label crosses one doubling at most. A longer one can skip doublings (600 bytes on an empty line: 256, 512, 1024 becomes 256, 1024). The final capacity is the same; the new sizes are a subset |
| Fault tests (A1_FAIL_AT) | The repository plants requests 1 and 2 only, on short labels: not moved. With a label over 256 bytes, request k can move or not occur (80 of 270 own cases) |
| Counters, hooks, a mode that only counts | None in `append`, other than A1_FAIL_KIND above. "Sizing-only" is a mark of the bundle (frames not measured); it writes real records |
| Stack | `string` needs 16 bytes more (112 for 96; gcc 13, -mabi=ms). RUNS.patch: no change |

## 2. Checks run (all SOURCE)
| Check | Result |
|---|---|
| Function alone, ASan + UBSan, each label in its own allocation (string_test.py) | 293,170 runs per patch: all strings of 1 and 2 bytes, all of 3 to 5 over 10 letters, every fill of the line 0 to 1100, the limit at each distance, failing requests, random up to 60,000 bytes. Old = new = an own spelling. All agree |
| Planted wrong versions there | 8 of 10 seen (no backslash, no quote, 31 plain, one short, one long, all signed, late start, no closing quote). The other two (scan alone signed; DEL as special) give the same bytes in TRIAL, because they only take the slow loop. In RUNS all 10 are seen |
| All 200 start files of edition 3, both builds, both observers, ASan + UBSan, against the evaluator (images_test.py) | 800 runs: 716 same bytes (364 return, 344 stop, 8 refusal before the entry), 8 both refuse, 72 no image ("rules not supported yet", 18 files), 4 are DC-ordinary (below). No sanitizer report. Planted "last byte lost": 128 of 128 own runs differ |
| The same on the unpatched base | exit, stdout, stderr and live record identical for all runs (`outputs.json`, cmp) |
| Edition 1 and 2, frozen starts and streams (escapes_e1.py) | 962 runs equal the frozen stream; 6 don't, and are the same on the base |
| Labels with escapes, edition 1 | 1480 runs, 470 with escapes: all equal the frozen stream with Python's JSON spelling put in. Planted "no backslash": 40 differ |
| e3_stops.py, patched copy | 11,061 runs, 20 twins, failed [] |
| a1_case, a1_form, a1_order, a1_kinds, a1_analysis | no failure, same counts as on the base. a1_case has the twins with failing requests, a1_form those of the record limit |

DC-ordinary: 129 calls deep, and an image holds 64 frames. It stops by its guard; the records before the stop are the evaluator's. Same on the base.
In whole images the labels of an offer lie in one buffer, so ASan can't see an overrun of one byte there. The function test is what shows that.

## 3. Texts with escapes: the slow loop can't run in edition 2 or 3
No start file makes it run: 22 MB of records without one backslash. No start can: the evaluator refuses ("escape sequences are not accepted"), so does the emitter (a1_emit.py:118), so does the image's reader (child.c, `ESCAPES false`). Of 100 own starts per build, 59 with an escape were refused by both sides. The accepted ones had DEL, slash, é, U+2028, a letter outside the first plane, 300 and 1200 bytes: same bytes.
Consequence: a wrong escape set passes every check of edition 3 (planted and run: 0 of 128 differ). Only edition 1 shows it.

## 4. Pins and texts bound to the file
- No file of the repository holds the SHA-256 of a1_records.c (searched). The pin in m1/checker is on m1_records.c of milestone 1, another file.
- The twins edit m1_records.c by text anchors. None lies in `string`, and those of the checks run above still occur once.
- check_pins.py ends INCOMPLETE on Linux with and without the patch (it wants the Windows tool), so it decides nothing here.
- c_forms.py on the bundles of G28 and AW02c, both builds: base 0 findings, TRIAL `m1_records.c:53: pointer-subtraction`, RUNS 0. compiler/README.md says that the assembly reader decides and this scan is a hint. No new kind of instruction appears in gcc 13's text (INFERENCE for the pinned gcc 16.2).
- Every image's digest changes, so old build evidence doesn't carry over.

## 5. Measured again (timing.py, 25 rounds, turns, -O0; load of the machine about 8 on 4 cores)
| Start | Wall ms old, TRIAL, RUNS | Saving in each round, TRIAL: median (middle half) | Instructions, million: old, TRIAL, RUNS |
|---|---|---|---|
| chain-128 | 11.1, 8.0, 8.2 | 20 % (-19 to 46) | 45.2, 35.8 (-20.8 %), 36.8 (-18.7 %) |
| chain-512 | 26.7, 24.2, 23.7 | 12 % (-4 to 22) | 180.7, 142.7 (-21.0 %), 146.6 (-18.9 %) |
| live-32 | 4.8, 4.6, 4.4 | 3 % (-27 to 28) | 20.0, 17.3 (-13.4 %), 17.6 (-11.9 %) |
| live-128 | 32.4, 28.7, 28.7 | 13 % (0 to 22) | 235.0, 206.1 (-12.3 %), 209.6 (-10.8 %) |

The instruction counts (callgrind) don't depend on load and carry the claim. The wall times agree with the author's 14.0 and 11.9 % but are too noisy to add to them. For the small starts wall time shows nothing. All of this is at -O0, which is how the repository builds.

## 6. The author's other claims
| Claim | Finding |
|---|---|
| Decisive table (14.0, 11.9, 12.6, -0.4, -6.7 %; pairs 14.3, 14.4, 12.9, 15.1, 8.3 %) | Recomputed from TIMES-*.jsonl: right. Only 5 pairs each |
| Records dominate | Confirmed: `a1_record` with what it calls is 70 % of the instructions in chain-512 and 99 % in live-128. For these families, not in general |
| Shares of append, put, string | Direction right. Undisturbed own shares: 61 % in chain-512, 60 % in live-128, plus 18 to 20 % in memcpy and strlen that they call. The counts 1,427,287 and 24,896 are exact |
| Completed-position cache, 10 to 30 % | Not measured. Possible: `completed` is 72 % of the instructions of live-128 (after the patch too), of which copying the text remains. It is the larger prize, but its text depends on the origin, so its risk is another order |
| Context cache, 5 to 15 % | Not measured. Possible, but lower after this patch: `context` falls from 32 to 27 % of the instructions of chain-512, and is 2 to 3 % in live-128. The two estimates don't add |
| HOTSPOTS.md item 7: "m1_records.c lines 65-66 calls fwrite then fflush" | Wrong file. That is milestone 1's runtime. These images compile a1_records.c, whose `a1_transport` uses WriteFile, unbuffered. The conclusion (don't touch delivery) stands |
| "no proof of unchanged storage-failure timing" | Honest, and now settled: section 1 |

## 7. A better version (PROPOSED: RUNS.patch)
One loop: copy the bytes up to the next escape as one piece, write the escape, go on. No second path, so no duplicated closing quote and no rescan; a wrong scan can't hide behind a slow loop; labels with escapes gain too (not measured); no pointer difference. It executes 2 to 3 % more instructions than TRIAL. I prefer it for its simplicity, not its speed. Smallest correction of TRIAL instead: count with a `size_t`, and new comment text.

## Can we take it over?
As it stands: no, for the two small faults above. With them corrected, or as RUNS.patch: yes, after these go along with it:
1. a comment that says what holds, e.g. RUNS.patch's ("Only a byte below 32, a quote and a backslash are escaped");
2. a test of `string` alone, since no program of edition 3 reaches the escapes: string_test.py, or a frozen edition-1 start with a quote, a backslash and a control byte in a label;
3. on the PC: check_pins.py, c_forms.py, the native build with the assembly reader, a1_release.py, a1_offer.py, a1_jumps.py. No digest in the repository needs a change.

Own mistakes and limits: EXPECTED.md guessed 25 to 40 % fewer instructions; it is 12 to 21 %. The wide, equal and deep families, the profiles' raw files and clang's sanitizers: NOT RUN.
Files: linux/ is copied from the tools of the earlier review, starts/ and TRIAL.patch from the author's delivery (data).

## Added after the review: quiet timing (2026-12-22)
SOURCE. Run again with nothing else on the machine (load 0.5), 120 alternating rounds, `timing-quiet.out`. Saving of wall time in each round, median (middle half), TRIAL: chain-128 10.5 % (7 to 13), chain-512 10.3 % (7 to 15), live-32 7.6 % (2 to 13), live-128 4.7 % (0 to 9). RUNS: 9.4, 15.7, 6.5 and 7.1 %. The instruction counts are those of section 5. These numbers replace the noisy wall times there.
