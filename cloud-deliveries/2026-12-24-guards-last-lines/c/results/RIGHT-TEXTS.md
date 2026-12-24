# Right texts of edition 4's compiler, given to the second checker

**This page is about the checker as delivered.** What changed since: [../READING.md](../READING.md).

SOURCE (ran) unless marked INFERENCE. The tool is `x/dot/checker/checker.py` (its 9 files match CHECKER-R3.sha256), run by its command line in a process of its own: 120 s, 2 GB address space, 3 at once.
Commands: `python3 -B out/c/right_texts.py S collect|run|plant|deep`. `run` took 1,283 s, `plant` 4 s, `deep` 69 s. Results: `run9/results.jsonl`, `plants.jsonl`, `deep.jsonl`, all starts in `starts.jsonl`; `run9/tally2.txt` has the counts per source file.

**Searched:** every git-tracked `.json` and `.jsonl` of ed4 (also starts inside strings and tables), starts written out in `.md .py .js .lean .txt`, starts that `a4_ends.py`, `a4_storage.py`, `a4_limit.py` build, the shelf (`examples/` through its own `run.py`, `playground/examples.js`, `docs/start`), and the same in proofs, which adds no new start. `reference/lean/E3-shelf` has no start document. 7,302 different documents. Every E3 start is there twice: as written, and with the profile a4-pair.
Rows of `reference/ocaml/*starts.json` that hold no program (graph starts among them) went to the compiler too: it refuses them ("no profile"). 27 files that aren't JSON (wrong on purpose) were left out.
Production and development give the same text for every start (0 differ), so one check serves both.

## Edition 4 as written: 1,381 starts, both observers (same answer for all)
| Source | starts | no text | yes | outside, not active | other refusals |
|---|--:|--:|--:|--:|--:|
| E4 test set (843 lines: 828 a4-pair, 14 a3, 1 not readable) | 843 | 118 | 648 | 67 | 10 |
| a1_hand.json (all 101 texts hand a call over) | 101 | 0 | 101 | 0 | 0 |
| a4_compared.json | 87 | 0 | 87 | 0 | 0 |
| Lean later.jsonl | 304 | 0 | 302 | 0 | 2 |
| a4_ends.py / a4_storage.py / a4_limit.py | 14 / 14 / 23 | 0 | 0 / 14 / 23 | 1 / 0 / 0 | 13 / 0 / 0 |
| shelf 15 (2 inputs), stream_compare_test, EDITION.md | 2, 7, 1 | 0 | 2, 7, 1 | 0 | 0 |

A start in two sources counts in each. All together: 1,278 texts, 1,185 yes, 68 not active, 25 other. No crash, no timeout. a4_set.json holds only names of exceptions, no starts.
Test set by the frozen answers: of 628 texts whose run is admitted, 625 yes, 3 refused (far-shl). This is the author's count. Of the runs that end before entry or are refused, 23 get a yes too ("assuming admitted start"): 20 with exit 2, 3 reports.

## Edition 3 starts under a4-pair (2,389; ordinary only)
186 no text, 2,047 yes, 112 not active, 44 other. Of the files asked for apart:
| | starts | no text | yes | not active | other |
|---|--:|--:|--:|--:|--:|
| a1_jumps.json (18 texts hand over, 16 yes) | 307 | 0 | 296 | 0 | 11 depth |
| a1_rules.json (24 hand over, 24 yes) | 451 | 5 | 442 | 3 | 1 depth |
| a1_analysis.json | 238 | 0 | 203 | 33 | 2 not admitted |
| shelf 01-14, two inputs each (12 hand over, 12 yes) | 28 | 4 | 24 | 0 | 0 |
| playground | 17 | 2 | 14 | 1 | 0 |

No text on the shelf: 07 and 14, and two of the playground: "a definition by rules that may not match not supported yet", the compiler's own limit.
175 texts under a4-pair hand a call over: 170 yes. The other 5: 3 depth, 1 wide choice count, 1 screened.
**Edition 3 as written:** 2,186 texts, every one refused; the active ones as "E4 profile required" (stated), but for the 8 of point 2. Edition 1 and 2 texts: all refused as "image shape", which doesn't name the edition. The author's old `e3_checker.py` was run on edition 3 too: 1,481 yes, 120 not active, 545 refused for their rules (stated), 26 for depth, and one plain no: contrib/second-set all-edges, "no at capacities: canonical frame length". Under a4-pair the new checker accepts that start.

## Refusals of a right text that the documents don't state, or name badly
1. **The text that is really compiled, if calls wait in a cycle.** `a1_bundle.finish` prints edition 3 and 4 programs for the depth that `deepest` computes, not for 64. The checker fixes 64. With depth 130 the text changes for 159 of the 3,232 accepted starts. All 159 get "no at storage: canonical capacities", or "build prefix" with the bundle's prefix. Among them: shelf 03, 04, 08, 10, 12 (under a4-pair) and 3 of a1_hand. LIST.md writes "A1_DEPTH64" and REPORT.md "max depth64", but the reason names no depth. INFERENCE: each such real build has at least 130 (room 1,044,576 bytes, a definition's frame and its driver's under 4,000 each). The native frames were not measured.
2. **A declared choice count of 2^64 or more:** "integer range/suffix", 8 starts, no document states it. 2^64-1 gets a yes, 2^64 a no. The 8: case-count-wide, edge-10001, -10006, -10033, -10083, -10203, wide-1137, F2-largest-case-number. They are edition 3 starts with kept evaluator streams, here under a4-pair.
3. **A grant of 2^62 or more:** "meter envelope", 17 starts. The report calls this "far wide shifts", but the grant alone does it: shelf 15 with W = 2^62-1 gets a yes, with 2^62 a no. The 17: far-shl-1-65b-64.5-1, far-shl-5-65b-64.5-0, far-shl-A-65b-64.5-0, shl-of-zero-far, a-grant-of-2-to-the-128-pays-one, and from a4_ends.py quote-shl, record-shl, hold-shl, record-second-visit and account-{compare,add,sub,and,shr,divmod,get,tuple}.
4. **A number of more than 4,300 decimal digits:** Python's own error text, 1 start (spent-shl). checker.py doesn't lift Python's limit; e3_checker.py does.
5. **A left shift that would form more than 100,000 digits:** "bounded shift formation", 1 start (shl-too-wide-held). Named, but in no document.
6. **More than 64 open calls:** "physical depth guard before commit", 24 starts, all from edition 3 (a1_jumps 11, a1_deep 7, e3_stops 2, others 4). Named; "max depth64" is stated. The compiler's images may go deeper (see 1).
7. **Starts that no run admits (no W, no C, a missing handle, a grant in quotes or a list):** a bare Python error such as `KeyError: 'W'`, 7 of the test set, 11 of edition 3's. Admission is a stated premise, but the reason doesn't say so.
8. **Report-only images:** 74 of 85 are refused as "image pointers", which doesn't say that the image only reports. The other 11, and all 95 screened ones, get "outside grounds, screened or rule image".

There is no third answer: everything outside prints "no at ..." with exit 1, like a wrong text. So the caller must know these reasons to tell the two apart.

**Plants:** 5 texts, each with another program's start: all 5 "no at source" (4 "source target indices", 1 "source row coverage/root"). The 5 with their own start: yes.
**Slowest:** 110 s (docs/start/loops/equal-2000 under a4-pair) and 81 s (sum-2000), both yes and near the 120 s limit; then 37 s.
**NOT RUN:** native builds and compiled programs; the bytes of the predicted records against the kept ones; `linked-exact` for edition 3 starts under a4-pair; random programs of plan_runs.py and random_programs.py; byte fragments in p2_*_test.py; the author's panels.
