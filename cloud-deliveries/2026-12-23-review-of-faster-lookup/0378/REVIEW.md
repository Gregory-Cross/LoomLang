# Review of 0378: find the sites once
**PASS WITH NITS** for the regular evaluator: all five patches, alone and together, wrote the same bytes as the base in every run here. **None can be installed as delivered:** each changes the lines of the probe image, which the author names as not run. Ten of the thirteen bound probe streams need new identities.

**Take sites, then scope** (`TAKE.patch`, one patch for both, with the nits repaired). **Leave defs, distinct and branches.** PROPOSED.

Everything is SOURCE (read or run here, Linux, OCaml 4.14.1) unless marked. Base 49c09dd. The author's scripts were read, not run. My expectations before his arguments: `EXPECTED.md`.

## 1. The patches as source
| Where could something change? | Answer |
|---|---|
| Two equal names | The JSON reader refuses a repeated member at its byte, before any table exists. So site and definition names are always distinct; every table keeps the first entry anyway |
| An unknown name | The table gives nothing, as the list did, and the same line writes the message |
| A place used twice | Decided by `seen`, `active` and `checked`, which stay. The key of `checked` is still the plain list of binders |
| Two binders with one written form (`f.r0.b0`) | The map holds all binders of a form, so the document is still refused as ambiguous |
| Equal hashes | `Hashtbl` compares the names too. Time only |
| Which of two errors comes first | No table can fail to build, and the added record members are constants. The order of the walk is the same |
| Repeated branch numbers | Every later one is reported, in written order, as before |
| A table that is out of date | For the two tables that hold nodes the compiler refuses it: a site or definition before and after the resolution of names has another OCaml sort. Tried: plants 04 and 05 don't compile |
| Order of the five patches | All 120 orders apply without fuzz and give exactly `index-combined5.patch` |

## 2. The same bytes
Exit, stdout and stderr, both observers, base against each of the five and all five together (`suites.py`, `compare.py`, `corners.py`).

| Programs | Runs of each image | Runs that differ |
|---|---|---|
| All 13 suites; records also as bound in run.py | 904 | **0** |
| 5,000 drawn documents (`draw.py`) | 10,000 | **0** |
| 243 written corners: equal names, equal hashes, equal spellings, two faults in both orders, places used twice, planned stops, 21 small grants | 486 | **0** |

Drawn runs by ending: 4,988 refused, 2,264 results, 1,147 stops for lack of work or construction, 598 planned stops, 537 reports before entry, 447 failures, 19 reader answers.
`TAKE.patch` has the same three results: 0 of 904, 0 of 10,000, 0 of 486.

## 3. Planted faults
Eighteen, all in the combined patch (`plants/`).

| Faults | Suites | Drawn documents (300 to 800 tried) | Corners |
|---|---|---|---|
| 12 that can show (06, 07, 09 to 18) | see 2 | see 5 | **see 12** |
| 01, 02, 08: the last entry wins | no | no | no: equal names never get that far |
| 03: no new table after the filter | no | no | no: the table is made again some lines later |
| 04, 05: old table or array kept | the compiler refuses them | | |

**The project's suites see two of the twelve.** A green suite says little about names. The corners belong into the tests, and they are why I trust the zeros above. The plants ran on part of the drawn documents only.

## 4. The probe image, which the author didn't build
I built it, with the tables of read places shifted to the new source (`stage.py`), and ran the suites.

| Patch | Places that disappear | Guard names lost | Runs whose diagnostics change | What changes |
|---|---|---|---|---|
| sites | 1 | 0 | 624 of 904 | only the lines of that place are missing |
| scope | 7 | 1 | 624 | lines missing, and the reads of spellings move to where a binder is made |
| defs | 7 | 1 | 544 | only lines of these places missing |
| distinct | 1 | 0 | 624 | only the lines of that place are missing |
| branches | 9 | 1 | 92 | only lines of these places missing |

- The records of the probe image stay the bound ones, for each patch, for the five together and for `TAKE.patch`.
- In sites, defs, distinct and branches nothing else changes: without the lost lines (and the numbering) all changed streams equal the base's (`probe-lines.out`). In scope the order of reads changes too.
- The number of lost places comes from my shifting. A careful hand could keep one or two more, for example the one of distinct.
- To install: new pins in run.py for the source, the staged sources, both site tables, both images and the diagnostics of ten suites (all but baseline, add-grid and b16). On the PC. The source gate has to run too: NOT RUN.
- The probe image shows each read of the document. After the patch, building a table reads names that no line shows. **For the owner:** is that acceptable, or does the building of a table need a line of its own?

## 5. The gain
Wall time in ms, lowest of 3 (size 4,000) or 5 rounds (1,000). "Check" stops by plan right after entry.

| | base | sites | sites + scope | all five |
|---|---|---|---|---|
| Chain of 4,000 let, check | 727 to 820 | 284 | 27 | 26 |
| the same, whole run | 1,500 | 623 | 328 | 333 |
| One tuple of 4,000 parts, check | 128 to 138 | 15 | 14 | 13 |
| 4,000 rules, whole run | 302 to 336 | 89 | 72 | 72 |
| 4,000 branches, whole run | 196 to 202 | 84 | 79 | 20 |
| 4,000 definitions, each calls the next, check | 209 to 213 | 212 | 210 | 44 |
| Chain of 1,000 let, whole run | 153 | | 82 | 87 |
| **Largest real program (1,397 places), whole run** | **389** | | **352** | **365** |
| the same, check alone | 12.0 | | 6.1 | 6.2 |
| All 904 suite runs together, s | 1.73 | | 1.70 | 1.69 |

- The author's numbers for the check are right (0.87 s to 0.036 s for 4,000 let; mine 0.73 to 0.027).
- **For the programs we have, nothing worth naming is gained.** The check of the largest one costs 12 ms of about 390; the record is the rest. Differences of 10 % between the images there are noise: the check can give back 6 ms at most.
- defs alone gives 0 to 20 %. The author ranks it above distinct; in both families of many definitions distinct gives far more (210 to 95 ms against 210 to 160).
- The machine carried other load, so read factors, not percentages.

## 6. Is it still easy to read?
| Patch | |
|---|---|
| sites | Yes. One table beside one list. Nit: a leftover name for `d.sites` that nothing uses |
| scope | Mostly. A scope is now a pair, which no comment says |
| defs | Worse. A decoded start is built with an empty table and then again with the right one. `place_of` stays without a caller. **It makes a comment false:** `definition_of` says that earlier trials repeat the search *because* its reads are lines of the bound probe streams; those lines are gone |
| distinct | Worse. The probe image runs the old search and the regular image a new one. Then the probe image no longer shows what the regular one does |
| branches | Fine to read, but it buys something only from some thousand branches on |

## 7. Which, and in which order
1. **sites**: the largest gain for the least text, one read place lost.
2. **scope**: without it a chain of let stays quadratic.
3. **Leave** branches, defs and distinct until a real program has thousands of branches or definitions. If definitions come first: distinct before defs, and with one search for both images.

Taking nothing is also sound: the cost is the new pins, and no program of today needs the gain. INFERENCE: worth it once programs are made by a machine, with thousands of places in one definition. If the pins change soon for another reason, take the patch along then. The draft evaluator with multiplication that 0373 builds changes them all anyway, and `TAKE.patch` applies to its program.ml as well (moved by some lines, no other change needed; that combination was not built or run).

## 8. Together with the faster records
They fit. RECOMMENDED.patch changes `compiler/m2/runtime/a1_records.c`, `TAKE.patch` only `program.ml`; both apply to the base together. They speed up two different programs: the writer inside compiled programs, and the evaluator's document check.

832 drawn and written documents, 1,664 runs: old and new evaluator agree in all of them, and where a program compiles, old and new writer too, with the evaluator's bytes (`together/both.py`). Two planted faults, one on each side, were seen.

| Family, ms, lowest of 9 | evaluator old → new | compiled old → new |
|---|---|---|
| chain-512 | 142 → 141 | 31.8 → 27.6 |
| live-64 | 43 → 40 | 9.3 → 7.6 |
| equal-64 | 44 → 42 | 9.6 → 7.3 |
| deep-32 | 20 → 22 | 6.5 → 4.9 |
| wide-2048 | 23 → 23 | 3.8 → 3.1 |

So the records patch brings its 13 to 25 % on compiled programs here, and the lookup patch nothing on these small programs. Neither helps the other. Neither touches what costs the evaluator most: writing the record.

## 9. Into the tests
From `corners.py`: `hash-unknown-definition`, `hash-parameters`, `hash-two-definitions`, `one-spelling-two-binders`, `scope-ends-before-the-next-let`, `names-alike-to-byte-9`, `repeated-parameters-pqp`, `branches-022-ch-default`, `branches-01010-ch`, `b8-same-place-out-of-scope`, `two-faults-definition-site`. Together they see all twelve faults that can show (`chosen.out`).

## 10. NOT RUN
OCaml 5.5.2 on Windows, the source gate and the written-order tools, `check_pins.py`. Lack of memory or stack. Documents of more than 4,000 places. The author's comparison with another branch (his "peer").

## 11. To repeat
D is the author's folder, H this one, W a new folder. `python3 -B H/stage.py REPO W/base regular`; the same with a patch behind it; `probe` for the probe image. Then `suites.py REPO W/base W/x`, `compare.py REPO 0 1250 W/base W/x`, `corners.py REPO W/base W/x`, `probe_lines.py REPO W/p-base W/p-x`, `timing.py 3 4000 W/base W/x`, `real.py FOLDER 9 W/base W/x`.
