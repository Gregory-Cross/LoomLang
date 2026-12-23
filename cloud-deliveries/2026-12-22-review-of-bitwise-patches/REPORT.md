# Review of the bitwise and multiplication patches and of the third text

Reviewed: commit 6ff70a2 of `claude/cloud-2026-12-22-bitwise-in-the-evaluator`.

| | Verdict | Correct first |
|---|---|---|
| Patch 1, bitwise | **PASS WITH NITS** | Nothing stops it. I advise `corrections/1a-limit-of-the-build.patch` with it (part 6) |
| Patch 2, `mul` and `divmod` | **PASS WITH NITS** | Nothing by itself. **When it meets the names change, one place must be edited by hand** (part 3), or `divmod` gives wrong names without any merge conflict |
| Third text | **PASS WITH NITS** | Two sentences that are false or too wide, F1 and F2 (part 5). `corrections/3-text.patch` has them. No record changes |

**No wrong result, price, digit range, stop or record was found.** A reader who saw only the text wrote an evaluator; it agrees with the patched one in all 69,924 questions.

**Still open**
- **Owner:** the greatest width that this build forms. I propose 8,000,000 binary digits (part 6).
- **Owner or the next author:** bodies for quotient and remainder in the account of storage (point 6 of part 3). No record depends on it.
- The two rows of Windows image digests in `run.py`, and the pins after every join.
- **NOT RUN:** the pinned OCaml 5.5.2 and Windows; the source gate and the written-order scan (they need 5.5.2: the scan doesn't compile with 4.14); `compiler/check_pins.py`; the C functions; any compiled Loom program; storage and delivery failures.

Labels: SOURCE is read in a file, INFERENCE is what I ran or concluded, PROPOSED is my choice. Results below are INFERENCE unless marked. All builds are Linux, OCaml 4.14.1. Two subagents worked: the blind reader and a reader for part 5. I ran the comparisons and judged their findings myself.

## 1. The blind reader

The reader had six files of the text and nothing else, and finished before I opened the patches or `e4.mjs`. `blind/blind.py` answers one operation on two operands; `blind/NOTES.md` lists where the text left a choice. `checks/blindcmp.py` compares the event's line member for member: request, deficits, every phase, prices, S and D, ranges, digits, holds, balances.

| Questions | Count | Differences |
|---|---:|---:|
| all pairs 0..19, ten operations, seven grants | 28,000 | 0 |
| `shl` at small W: certified stops, C at the edges of S | 19,584 | 0 |
| long numbers to 220 digits, word edges, tuples and none, interruptions | 22,340 | 0 |

- Of these, 9,207 end in Commit. 6,886 numbers were also checked against Python's arithmetic: none wrong.
- That was the build with names by number. Patch 2 as it is agrees too, with names left out (pairs and long, 50,340). So does patch 1, which refuses `mul` and `divmod` as it says.
- *Limit of this witness:* the reader doesn't have the prices of `add`, `sub` and `compare`, which stand only in E3. Those numbers were not compared here; the old suites hold them.
- **There was no difference to sort.** I also compared whole records, both observers mixed, with `e4.mjs`: 15,314 runs of the kept starts and of new random programs, and 104 of my corner starts. All are byte for byte equal, with names by number and no translation.

## 2. `program.ml`, every changed line

**The order for the old operations is the same**: visit, stop before the quote, headers, wrong kind, quote, work check, work hold, size pass, construction check, preparation of a stop, reservation, FullHold, Stage, Commit. Three things moved, and none can be seen:
- the balance is read before the view of the account is made;
- the comparison of the emission with the size pass comes before the zero is written into cell 0;
- `finish_binary` prepares the stop of `divmod.funded` after the size pass. All other rows of that function still prepare it before the hold.

**Older profiles**

| Check, base against patch 1 and against patch 2 | Runs each | Result |
|---|---:|---|
| the 1,783 starts that the repository keeps, both observers | 3,566 | equal; 3,327 complete, 233 are refused with exit 2, 6 endless ones reach my time limit and are not judged |
| the same starts under up to 16 other profile names | 26,747 | equal; 4,494 complete, 28 not judged |
| each of the seven names in place of an operation, both spellings | 5,726 | all refused with the same message, but for 51 |
| the 13 suites against their bound digests | 904 | equal after each patch; after patch 2 in the probe build too, with its diagnostics |

The 51 are `divmod` in its own spelling under b8-pair: it stays and gives the same bytes. My first run of these checks was worthless: I gave a wrong key, and both sides refused everything alike. Counting the endings showed it.

SOURCE · All four patches also apply to `main` at e28a039, with the same `run.py` as result.

## 3. The nine points

1. **The same reading twice.** The blind reader is a third witness, and I compared the numbers with Python. The three pages were used for the limits only.
2. **Names.** They fit, but not by themselves; see below.
3. **Two edits of one file.** True. I ran `move_pins.py` after two joined edits; both builds then passed the staging locks and suite b14.
4. **Image digests.** SOURCE: true. It needs the build on the PC and is no fault of the patch.
5. **The standing zero of n/0.** Right in both states. With the old names a later computed zero gets `["formed",k]` beside `["canonical","natural-zero"]` if the pool has none. The text needs no rule for that mixture, since it ends with the names change: then every computed zero is `["formed",k]`. 16 programs with standing and computed zeros and parts of divisions, with and without a zero in the pool, agree with `e4.mjs`.
6. **Holders.** For records it is right. For the account of storage it is incomplete: a body is known by the ordinal of its commit, so one commit can make only one, and a division forms three values. The tuple has a body; its parts count as pool values that never die. So the account can't refuse a read of a dead quotient. PROPOSED: let the key be (commit, part) before a compiled division is judged on what it releases.
7. **Written order.** By my reading of all new lists, records and calls, no two operands of one expression both have effects. The scan itself is NOT RUN.
8. **Long shifts.** Confirmed: 1·2^131,071 takes about 4 s, 1·2^1,048,575 more than 25 s. The time goes into the decimal text. A quote with a grant of 60,000 digits takes 4 to 5 s, of which 2.9 s is the grant's own text.
9. **Exit 4.** See part 6.

**Where patches and names change meet.** I put the decided change (its test form from the review of 0307) on the base and on both patches.

| Place in `program.ml` | Patch 1 | Patch 2 |
|---|---|---|
| `run_arithmetic`, `length`, `construct` | merges alone | merges alone |
| `formation` in `finish_binary` | merges alone | **conflict**: both edit the same lines |
| `stage_natural` in `finish_binary` | not touched | **no conflict and wrong**: these lines are new, so the change doesn't know them |

The smallest sign: 12 ÷ 5 then gives `["formed",1]` to the quotient and to the remainder. It must be 1, 2 and 3. The two edits needed are in `corrections/names_division.py`. With them:
- all 3,566 older starts give the same bytes as the names change on the unpatched evaluator;
- all a4-pair records compared equal `e4.mjs` (part 1).

PROPOSED: land patch 1, then the names change, then patch 2 with these two edits, then the pins once.

## 4. Planted faults

48 faults, each alone, with the counts in [results/FAULTS.md](results/FAULTS.md).

| Noticed by | Faults |
|---|---:|
| the starts that the repository keeps for older profiles | 9 |
| the edition's 267 kept starts | 31 |
| the comparison: kept, random or blind | 36 |
| only the starts with exchanged names (`xor` or `mul` allowed in edition 3) | 2 |
| only my corner starts | 2 |
| none of these populations | 7 |

- **Two real gaps.** (a) *The amount of `shr` cut to 10 bits*: no population shifts right by 1,024 or more. (b) *The digits of the standing zero not kept*: nobody uses that zero as an operand when the pool has none. The starts `shr-1504-1024` and `use-standing-zero` in `results/corners.txt` see them. Take both into the kept starts.
- **Of the seven**, four change no record at all: a branch that can't be reached, a slower way, an older counter with the same answers, and the same zero stored twice. One loosens a guard that fires only if a pass is wrong. One, exit 2 in place of exit 4, is seen by `checks/limits.py` alone.
- **The seventh matters for the design:** a digit read twice shows nowhere, since a range doesn't say how often. SOURCE: the text says so. So no record tests that a pass makes the steps that its price counts. PROPOSED: let the probe build count the reads of each pass and compare them with γ.

## 5. The third text

**All 17 corrections are in, word for word, and right**; [text/TEXT.md](text/TEXT.md) has the evidence for each. Every other change from the second text is right too.

| | Place | What | Smallest start |
|---|---|---|---|
| F1, correct before adoption | CHANGED-SENTENCES, scope | "Every sentence of a page holds for a4-pair too, except where this list gives another one" is false. TUPLE:21 returns the first equal tuple, and CASE follows it. It isn't in the list | form ⟨⟩ with `e` in the pool: `["formed",1]` |
| F2, correct before adoption | E4-e | "In the projection, `stop` has only the cause" follows sentences about refusals. For those it is `axis`, as MEMBERS says | a call refused for work |
| R1, two readings | MEMBERS, lines of a run | "whose subject is still being evaluated": is it, when the stop comes at the `commit` that gives the subject? Both programs write the cut | `case_of` over a read, stopped at its `commit` |
| Missing | E4-b | that taking a width from a word is a read of the header (0·2^32 in C) | no record |
| Missing | BUILD-ORDER | three starts with `and` and `or` in no step: `bare-none`, `branch-payload`, `never-selected` | |
| Missing | E4-e | what a run at a limit of the build shows | part 6 |
| Clumsy | E4-b, E4-e | a child reached twice; steps reserved and not made; "has no phase" beside `phase` `HostStop` | 0·5 for the second |

The first page of the text says that it wins over the pages, so F1 leaves no byte open. The patch has all of these; `render.py --check` and `changes.py --check` pass on the result.

## 6. A paid shift that is too wide

**What happens now.** Exit 4 with nothing on stderr. The bound is `Sys.max_array_length`, 2^54 − 1, so it is hardly ever the reason:

| 1 shifted by | Now | With the correction |
|---|---|---|
| 2^20 − 1 | no answer in 25 s | the same |
| 2^24 − 1 | no answer in 25 s | exit 4 at once, with the reason |
| 2^29 − 1 | exit 4, because my test allows 6 GB; it depends on the machine | the same exit 4 on every machine |
| 2^61 | exit 4, silent | exit 4, with the reason |

**PROPOSED answer.** A fixed, named limit, checked when the full pair is held and before the Stage. No further line of the record; exit 4; one line on stderr:

`program: limit of this build: the result at d.n0, visit 1, has 16777216 binary digits, and it forms at most 8000000`

Why this one fits:
- *A refusal* is forbidden. SOURCE: SHIFT:74, "never an allowance cut and never 'unavailable'".
- *Exit 2* would say that the document is wrong.
- *Exit 4* is already the comparers' code for an incomplete run (SOURCE: `a1_compare.py`).
- *A new line of the record* would need a new member and a rule for the comparers, for something that says nothing about the program.
- All checks and an interruption at `hold` still come first, and a shift that is refused, or of zero, is answered as before.

**Where 8,000,000 comes from:** it is `input_bound` of the driver, the bytes that a start can have. It is a choice, not a law. It doesn't make a run quick: `run.py` stops after 12 s, which 1·2^250,000 already passes by my estimate.

**Cost:** about 20 changed lines and one paragraph in PROGRAM-INPUT.md, then the pins. Older profiles, kept starts and suites give the same bytes. The patch also turns `two_to` from a recursion into a loop; its depth is the width of the grant, and a like recursion overflows the 8 MB stack here between 500,000 and 600,000. `2a-limit-for-products.patch` gives `mul` the same limit.

## 7. Corrections, and how to run again

| File | On top of |
|---|---|
| `1a-limit-of-the-build.patch` | patch 1 with pins, or patch 2 with pins |
| `2a-limit-for-products.patch` | patch 2 and 1a |
| `names_division.py PROGRAM.ML` | patch 2 and the names change |
| `3-text.patch` | the author's branch |

After 1a, 2a or the names change run the author's `move_pins.py`. The patches carry no pins, since those depend on what is joined.

```
cc -O2 -o batch batch.c ; python3 old.py REPO old.txt ; python3 mutate.py old.txt prof.txt names.txt ; python3 keys.py old.txt old.in
HASH=1 ./run.sh BASE/ref old.in old.base ; HASH=1 ./run.sh PATCHED/ref old.in old.new ; cmp old.base old.new
python3 blindcmp.py ../blind/blind.py - - pairs gen ; ./run.sh PATCHED/ref pairs.in pairs.out 20 ; python3 blindcmp.py ../blind/blind.py - - pairs cmp
python3 corners.py > corners.in ; ./both.sh corners PATCHED/ref E4.mjs ; python3 limits.py PATCHED/ref ; python3 plant.py BUILD POPULATIONS SCRATCH 0/4
```

Builds come from `shared/build_reference.sh` of the review of stops and refusals. `populations.py` collects the starts for the last line.

Lessons: count the endings before you trust an equality, since my first 36,000 equal runs were all refusals of a wrong key (`checks/keys.py`); and after a merge without conflict look for new code that does what the other change abolishes (`corrections/names_division.py`).

New ideas: (1) count the digit reads of a pass in the probe build and compare them with the price, which no record does (evaluator); (2) give each rule that is abolished a search that must find nothing after the join, here for look-ups by content under the new names (tools); (3) have a blind reader write one event and not the whole language: it took minutes and tests every member of the line (method); (4) keep `shr-1504-1024` and `use-standing-zero` as starts of the edition (editions).
