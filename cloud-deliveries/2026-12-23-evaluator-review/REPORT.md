# Second reading of the evaluator's next change

| What | Verdict |
|---|---|
| **Step 1**, ledger | **PASS** |
| **Step 2**, text | **PASS** |
| **Step 3**, sites | **PASS WITH NITS** |
| **Step 4**, words | **PASS WITH NITS** |
| The kept test | **PASS WITH NITS**: it sees 10 of my 15 faults |
| **INSTALL.md and `step.py`** | **RETURN**. A mended version is here, PROPOSED |
| On top of edition 4 | The delivered patches **don't fit**; the same changes do. One series is in [package/](package) |

**No record and no exit differs between old and new** under OCaml 5.5.2, the version that the PC has. I found no must.

**Still open**
1. **Windows: NOT RUN.** That is the two images, `check_pins.py`, and the installation. The source gate ran unchanged with 5.5.2 on Linux, and passes after every step.
2. **My package needs a reader:** the changed `step.py`, its page, and the additions to the kept test.
3. **For the owner:** the open rows of the source gate. My advice is to accept them; only four of step 4 need a word ([ROWS.md](ROWS.md)).
4. **`a1_compare.py` still needs its row** for the new words about too many faults before such a start is next recorded. In what I read, no tool compares these words live.
5. How the checks run under `run_capped.py` on the PC. The page never said it.

Statements are SOURCE, run or read here, unless marked.

## 1. The repairs, and each changed line

The repairs were read first. In the kept test and the guide they are right. In `step.py` they aren't enough: `undo` can still take back somebody else's edit, now only of the image rows, and `commit` can undo a foreign commit if HEAD moved in the meantime. [INSTALL-READING.md](INSTALL-READING.md) has these and the smaller points.

Nits of the steps:
- **Step 3:** with names chosen so that all fall into one bucket of the table, the new evaluator is slower than the old one: 9.7 s against 6.6 s at 15,998 sites. Same record; nobody writes such names by accident.
- **Step 4:** in the probe image the line for the final message has the new words too. The report says only that the words on standard error change.

## 2. Which record could each step change?

| Step | If it were wrong | Starts drawn for it |
|---|---|---|
| 1 | the older starts: `prefix_before`, `prefix_after`, and `earlier_prefix` of a counted loop under reading A | older starts with small budgets, reading A drawn more often |
| 2 | every text and number of every record; an exit if two names of one object counted as equal | odd letters, numbers around 2^30, 2^60 and powers of ten |
| 3 | any step of a run: another site's value, price or name | equal and nearly equal names in several definitions, rules, branches |
| 4 | no record; exit and words of a refusal | one or two faults, slips in the profile |

**8,280 drawn starts, 68,114 comparisons of old and new**, among them 34,491 with an exact budget and 10,453 with a stop from outside. Both observers, regular image; 180 starts also on the probe image with its standard error.

| Drawn starts | Number |
|---|---:|
| edition 3 | 3,860 |
| edition 4 | 1,860 |
| kept older programs with other budgets, stops and faults | 1,810 |
| the older command line with odd names of runs | 600 |
| a3a-pair, nearly all refused | 150 |

24 comparisons differ, and each has its reason: 11 faulty starts name a4-pair, where I held main against edition 4; 13 have step 4's words on the probe. One run was too slow to judge. ([results/drawn.txt](results/drawn.txt))

## 3. The table of sites

It is right in every case asked for: equal names in two definitions, rules, no site, no rule, thousands of sites. Each definition has its own table, and nothing walks through it. Repeated names can't arrive, since the reader refuses them.

| Sites | Main | After step 3 | After step 4 |
|---:|---:|---:|---:|
| 1,000 | 0.05 s | 0.04 s | 0.04 s |
| 4,000 | 0.32 s | 0.14 s | 0.15 s |
| 16,000 | 3.09 s | 0.58 s | 0.58 s |

The time now grows with the number of sites and no longer with its square. ([results/speed.txt](results/speed.txt))

## 4. The ledger

No longer kept: site and record of every payment of edition 3 (and 4) but the last. **Nobody asks for them.** The list has three readers. Two are called only in `driver.ml`, for the older command line; the third writes the turn of a loop under reading A, which editions 3 and 4 refuse. Refusals, the last line, the diagnostics and the probe take their numbers from the sums, which stay. Edition 4 adds no reader. A loop of 20,000 turns needs 17 MB, not 46.

## 5. With edition 4

- **None of the delivered patches applies** to the nine, neither `main` nor `after-seven`. Digests and tables of places are in the way, not the changes: the same edits, line for line, fit.
- **The series:** the nine unchanged, their step 10 for the images, then four of mine and one that may be left out ([SERIES.txt](package/SERIES.txt), [INSTALL.md](package/INSTALL.md)).
- **On the final tree, with 5.5.2:** the set of edition 3 in all four forms, the set of edition 4 (1,104 of 1,104, also renamed), the 13 suites on both images, and the kept test: all pass. The probe image on the set of edition 4 passes too, with 4.14. So does every step alone ([results/sets.txt](results/sets.txt), [results/rehearsal.txt](results/rehearsal.txt)).
- The quick tests of gate, receiver, planner and descriptor say the same with and without the steps; `check_pages.py` 85 of 85.
- **Digests:** [DIGESTS.md](DIGESTS.md). `run.py`, the two tables of places, two files of the source gate, `stream_reference.py`. Three of the values can only be made on the PC.

## 6. The rows of the source gate

The author's numbers are right with 5.5.2 as well: 18, 2,418, 2,888, 2,975. On edition 4: 18, 2,440, 2,917, 3,006. Most are old rows that come back because a line near them changed. The full list grows from 14,324 to 14,641. The gate's own self-test passes too, on the tree after step 4 on main. Nearly all of the growth is one thing: each line of the probe goes through the two rewritten writers. [ROWS.md](ROWS.md) explains each kind.

## 7. Long names, and OCaml 5

**No input found on which edition 3's evaluator and the new one end differently under 5.5.2.** Tried: names up to 2.6 million letters for definitions and 7.9 million for pool entries, profiles and unknown members; also tuples of 60,000, chains of 6,000 `let`, 1,500 nested tuples, 300 open calls and a number of 20,000 digits ([results/limits.txt](results/limits.txt)). The evaluator's sources haven't changed since the freeze, so main is edition 3's evaluator. Under 4.14.1 the difference is there as reported, from 262,144 letters on.

INFERENCE: with too little memory the old one can break off in a very long run where the new one ends, since it alone grows. That is a limit of the machine, not an answer.

## 8. INSTALL.md

Not every step has an expected answer, and the final tree that it names is wrong. No call for Windows was found that wouldn't work. See [INSTALL-READING.md](INSTALL-READING.md).

## 9. Fifteen planted faults

The kept test sees 10. A further one is seen by the suites. **Four pass everything that is stored** ([results/faults.txt](results/faults.txt)):

| Fault | With my addition |
|---|---|
| the table takes only the first 1,024 sites | seen |
| choices `A` and `a` count as one name | seen |
| every older profile is called unknown in a refusal | seen |
| every tenth payment stays in memory | not seen; a tighter bound would need the PC's own numbers |

The two new records in the kept test come from the evaluator, old and new alike; compiled programs weren't asked: NOT RUN.

## NOT RUN

- Windows, the pinned Windows build, `check_pins.py`, the launcher, `a1_offer.py`, `a1_rules.py`, `a1_jumps.py`, `a4_ends.py`.
- Compiled programs: the four steps don't touch them.

Lessons: the pinned compiler version exists as a Linux package (conda-forge, `ocaml_linux-64` 5.5.2), so the source gate and all comparisons can run on Linux with the right version; look for it before translating a tool to another one.
New ideas: PROPOSED (1) let the source gate print beside its count how many rows have a new text (gate); (2) let every installer bind a pass to the commit below it, not to the content alone (installers); (3) a document with more than 1,024 sites and one with choices that differ by capitals in the next sealed set (tests); (4) make patches of pinned sources without their digests and let one tool write these, so that two changes at the same time don't collide (tools).
