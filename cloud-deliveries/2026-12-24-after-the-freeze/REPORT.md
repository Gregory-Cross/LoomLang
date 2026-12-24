# Everything for the days after the freeze, in one series

**GO, after the freeze of edition 4.** Twelve patches in [series/](series), nine in [owner/](owner) that wait for the owner, and one script that puts them on a new clone and stops at the first difference. Order, tests, times: [INSTALL.md](INSTALL.md). Which patch comes from where: [01-TABLE.md](01-TABLE.md). **Windows is NOT RUN.**

**Is a published theorem in doubt? No.** The checks of the proofs had two gaps, in E3 and in E4: two files could prove each other's axiom, and the kernel's second reading left out three files. I planted both; 1 = 2 passed. Nothing in the repository uses them: 0 axioms in all 35 files on main today and in all 258 after the series, and the kernel has read every file again. Both gaps are closed ([02-GAP.md](02-GAP.md)). The first isn't quite what drawer-and-guard believed: Lean's `collectAxioms` sees the plain form and misses only a hidden one.

**The unread lines:** no theorem and no definition is wrong, and nothing calls two different records equal. Several checks missed faults, and some sentences on pages said too much; all of it is mended ([03-READING.md](03-READING.md)).

## Before the freeze: one question that can't wait

**May a rule be added to edition 4?** If a program rightly refuses an input, but ends with an unexpected exit number, the new sentence says: this counts as "not finished", not as "wrong". Our test programs already do so, and no answer or price changes. But no rule said it before, so it needs your yes by name. (It is the third of the three sentences in last-lines-four's report, section E4-f.) My lean: yes.

## Questions for the owner, after the freeze

| | Question | My lean |
|---|---|---|
| a | May the pages for visitors say that there are now two editions, and recommend the older one to beginners? Without this, the front page calls edition 3 the newest, which is then false. | yes |
| b | May five more programs go on the shelf, each with its page: a large prime, equations in 0 and 1, sorting networks, counting primes, and a graph on 42 points? | yes |
| c | May the shelf's page be ordered by what a visitor wants to see, in place of by number? (needs b) | yes |
| d | May there be a page on which somebody checks their own shortest route on a map? | yes |
| e | May the page on writing programs give two small pieces to copy? | yes |
| f | May there be a page that says what edition 4 is good for, compared with the best we could do in edition 3? (needs b) | yes |
| g | May visitors be told how to turn a program into a fast one on Linux? The page says first that this is a trial and proves nothing. | yes |
| h | May a visitor's run cost a hundred times more than now? A prime of 100 digits then takes ten seconds, and a careless input runs longer before it stops. (needs b) | yes |
| i | May there be a page that explains on one small program what "proved" means? | yes |

Any choice works: all 288 were applied. INSTALL.md says what each no changes.

## What was run, on the tree with all patches

| | Result |
|---|---|
| from nothing, one thread, before the last change, one digest in `E4/checks/edition3.txt`, which none of these checks reads | `E3-shelf` 69 files, `E4-shelf` 106, `E3` 35, `E4` 48: all passed, no fingerprint moved |
| planted faults of the two shelf folders | 85 of 85 and 69 of 69 as they should be, one honest file in each |
| planted faults of `E3` and `E4` themselves | 47 of 47 and 68 of 68. In E4 the run **without** a fault failed first: my cure changed a file that E4 pins (check 6). Patch 01 now brings the new digest. After that I ran the healthy folder (all nine checks pass), the growing one, and the faults of check 6 and the two new ones: 4 of 4. The other 64 ran before that one line |
| shelf, pages, page on proofs | 46 of 46 `MATCH`; 162 as printed, 0 not; as it says. Without the owner's patches 30, and 99 with 0 not |
| writer, kept starts, compile script | 0 wrong; 12 of 12; test passed, and programs 03, 10 and 20 `SAME` |
| one planted fault for each of these | noticed. `run.py`: a changed answer; pages: one digit; writer: 20 of 20; compile test: 5 of 5; kept starts: a program missing |
| `apply.py`, from GitHub | 35 s, the same tree as here. Eight faults planted: it stops at each. With git's Windows setting for line ends the files come out the same |

## Still open

1. **My own lines**, listed at the end of 03-READING.md, need another reader; above all `apply.py`.
2. **The freeze was played by a stand-in**: FREEZE.md with "stand-in" in each gap, and one row in DECISIONS.md. Not in it: the new digests of the evaluator's two images. No patch touches those files.
3. If the freeze changes a price or an operation, stop: prices stand in proofs and on pages.
4. **The graph's proof isn't in the repository**, only on the branch `dot/0612`; its page says so. Nor has anybody compared its 16 changed edges with the paper itself.
5. `reference/lean/E4/THEOREMS.md` doesn't list programs 16 to 19 and 01 to 05 yet.
6. A changed `lakefile.toml` can still bring in files from elsewhere; every change of one must be read.
7. One fault stays unseen by the compile test: wrongly measured frames. It could make a run crash, not make it `SAME` (INFERENCE).
8. Page 18 has rows for 5 and 12 wires whose networks aren't on the shelf, so nobody can repeat those numbers from it.
9. NOT RUN: Windows, a browser, the pinned compiler and `check_pins.py`, edition 4's whole set on compiled programs.

Lessons: try a feared gap before you mend it, in each form that you can think of; the feared form was harmless here, and a neighbour of it wasn't. Run a folder's whole set of faults after every change of a check: only the run without a fault showed that mine broke another. And let somebody read the cure: the second gap stood beside the lines that I had just mended.
New ideas: PROPOSED (1) one list of attacks on the proofs' checks that every later guard must stop, `checks/pair.py` as its beginning (reference/lean) · (2) one patch for each file that several deliveries change, or lists that say "if it is there": one line of `check_pages.py` stopped three patches (all deliveries) · (3) a fault run first runs the check without a fault, else everything counts as noticed (all `--faults`)
