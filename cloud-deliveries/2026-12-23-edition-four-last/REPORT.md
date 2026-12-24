# Edition 4, the last reading

| Question | Verdict |
|---|---|
| **Can the series go onto the PC?** | **Yes.** Seven patches in two forms, [without-L](without-L) and [with-L](with-L). Missing are the runs on Windows and the owner's yes ([OWNER.md](OWNER.md)) |
| Is `last/3-shift-zero` right? | **Yes, it is in.** One rule on the page, in evaluator, compiled programs and tests: 5,754 runs of the reader's own, none different |
| What had no reader yet | Read by an independent reader. **Six faults and some nits**, the faults mended but for a rest in the two comparers (point 3 below) |
| Does the whole gate refuse a driver that skips the copying of the arguments? | **No, not if the compiler itself wrote it so.** Repaired in patch 5, with tests that failed before ([gate/GATE.md](gate/GATE.md)) |
| The places of nnevess, and the head without patterns | The page says each of them now; one new test document ([PLACES.md](PLACES.md)) |
| Blind readers, who saw only the page | **Six of six records right, byte for byte, no doubts. Eight of eight runs judged right**, six doubts, none of which changes a verdict |
| The pages to read | [read/](read), renewed after each change of a sentence |

## Still open

1. **The owner:** `L`, the number of the source gate, the freeze.
2. **Windows: NOT RUN**, all of it, as before. New and first to look at: `a1_hand` with the pinned compiler. The check of drivers is stricter now. If GCC 16.2 writes the end of a driver in another way than GCC 13.2, it could refuse a right one. INSTALL.md says what to do then.
3. **Two comparers still call "incomplete" what the page calls a difference**, in two cases, both after a program's own stop: a cut last line with other bytes, and a member too many in the projection. The runner of the set is right in both. Such a run is a failed run either way.
4. **Two wrong programs that the gate still takes**, if the compiler itself wrote them: a wrong room or a wrong field handed over with a call, and a definition that says yes before its first step. Each needs a check of its own design. No program of ours is known to do either.
5. **Nobody but me has read** the new sentences (the blind readers used them without stumbling), the rows in DECISIONS.md, the changed INSTALL and DAY, and how the reader's patches and the gate's met. The rows say what the task told me; the records themselves aren't public.
6. **`three-installs` stops at its fourth commit on today's main.** See the next section. That is for whoever installs it, before this series.

## Main has moved

`c6ef29ca` is on main since. It already has the one changed line of `04-section-name.patch`, so that patch doesn't apply any more, and the page of `three-installs` would stop there. **Leave commit 04 out**; the other eleven apply. SOURCE: done here. All seven patches of this series apply, unchanged, on both: on `875e89ad` with twelve commits and on `c6ef29ca` with eleven. `compiler` and `reference` are the same bytes at the end. For this the new rows of DECISIONS.md stand before the row "Pages for visitors" and not at the end of the table.

The packages also bring an example number 14, so the one of edition 4 is number 15 now.

## 1. What had no reader

The whole reading: [READER.md](READER.md). I looked at each finding and at the code behind it.

| What | Verdict |
|---|---|
| Places where parts met | right, all seven |
| `a4_page.py` | **fault, mended:** it never read the column *When*, so "y = 0" in place of "x = 0" passed. Now that and three more are seen, and the count of rows. It still doesn't read the phases, the certified stop and the counts in the text, and says so |
| `check_pins.py` | right. One new line took any digest; now it is a pin |
| `last/3-shift-zero` | right |
| Mends after the reading of the pages | right, but for the two faults of the page below |
| The sentence without a reader, on how the left operand of `shl` is classified | right. The blind reader's start `two` rests on it |

**The two faults of the page.** (1) By its words our own compiled programs were wrong when they ran out of room at an addition or subtraction. Programs and all three judges agreed with each other, only the page didn't. I changed the page (INFERENCE that the programs are what is meant, since edition 3's do the same). (2) WORDS.md said that work depends only on lengths.

**The faults of the judges.** The runner and the two comparers let pass, as "incomplete", stops with something wrong after them; `a1_compare.py` called one incomplete run different. The reader's two patches passed their own tests each, but together with mine one kept test failed: two of its stand-ins weren't what the page asks for. Mended, with two rows more.

**Nits left as they are:** an unused parameter of `nat_size_shl` in `a4_nat.c`, and in `a4_page.py` the reading of a form of S that the page no longer has.

## 2 to 7

- **2.** Document `rules-without-patterns`. Planted fault: an evaluator that calls such a head uncovered passes edition 3's set and the 564 others, and fails here.
- **3.** Settled already: C3, C4. A few words more: C1, C5, C6, C7. The task says seven places and lists six; C2 is missing there.
- **4 and 5.** Five rows for the operations, five for the points and zero shifted left, and every record by its name. No `RECORD NAME` is left.
- **6.** Before the repair `check_image.main` said MATCH to a Windows image built with Ubuntu's GCC 13.2 for Windows, with two stand-ins that GATE.md names. An image changed *against* its assembly is refused more than once. Of 9,556 functions of right programs none is refused now.
- **7.** The thanks stand in DECISIONS.md, FREEZE.md and HOW-IT-WAS-BUILT.md.

## 8. The final series, from nothing

| What | Result |
|---|---|
| INSTALL.md in PowerShell 7.4 on Linux, both forms, on a base with other image digests | seven times `committed`, every test of each step passes |
| edition 4's set, both forms, plain and renamed | 1,130 of 1,130 each time |
| the same, compiled | 1,908 match, 76 only reported, 252 refused as due, 12 no image, 12 incomplete, **0 different**. The same in both forms |
| edition 3's set, plain and renamed | PASS |
| all kept suites with images that run on Linux | exit 0. 21 suites without `L`, five of them also with `L`, three on the tree after patch 3 |
| **2,263 drawn starts**, the evaluator against two second evaluators | **6,693 runs, 0 different**; 300 starts with a head without patterns, 300 with 0 shifted left. With `L` 93 starts more |
| Lean, ten checks | exit 0 each, 740 theorems. Built from nothing once, on the tree before the last mends; for the two final forms on that build, since only digests and one count changed in that folder |
| nine planted faults of the last series | all noticed; one had to be planted anew, since its place had changed |
| every pin of a file in the repository | right, but for the one of `run.py` that INSTALL section 2 writes |
| the two long starts, evaluator alone | the digests that INSTALL names |

Lists: [results/](results). The form without `L` differs from the other in 15 files ([SERIES.md](SERIES.md)).

## NOT RUN

Windows, PowerShell 5.1, the pinned compiler, the launcher, the gate on a real plan, the source gate, `check_pins.py` to its end. The long starts as compiled programs. The suites with images after each single patch: only after patch 3 and at the end. The drawn starts in compiled programs. Speed.

Lessons: two patches that each pass every test can fail together, so run the whole list after the last one goes in; and when page, program and judges disagree, count who agrees with whom before mending, since here three judges were right and the page wrong.
New ideas: PROPOSED (1) one table of a program's own stops and what may follow them, read by all three judges, in place of three pieces of code (compiler, next edition); (2) a check of the gate that follows arguments, for the two wrong programs that still pass (compiler); (3) each install page names the patches that are empty by now, and a script asks main before the first one (tools); (4) new rows of the register stand before the last ones, or in a file for each day, so that packages don't collide at the end of a table (docs).
