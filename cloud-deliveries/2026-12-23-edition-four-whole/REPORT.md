# Edition 4, whole

| What | Verdict |
|---|---|
| **One series on main `875e89ad`** | **Done.** Seven patches in place of the thirty of four branches. Every test that runs on Linux passes after each of them ([SERIES.md](SERIES.md)) |
| **Both new prices, last place, the Lean text** | in. Last place: commit `2b9c8031e556dab5bd906242f1f40fe916b38a8c` |
| **The sentences for the page** | in. None is false. Two got a few words more, one stands in three cells and not two ([SENTENCES.md](SENTENCES.md)) |
| **Three things apart** | built, tested, and each can be left out: the four points, the member `L`, zero shifted left |
| **Blind readers** | **ten of ten records right, byte for byte; ten of ten runs judged as the runner does** |
| **Installing on the PC** | page rehearsed on Linux in PowerShell 7, then read by another reader: 20 findings, all mended |
| **Freeze** | **not ready.** What is missing comes next |

## Still open

1. **The owner:** the four points, `L`, zero shifted left ([OWNER.md](OWNER.md)). Each answer chooses patches, nothing has to be made again. Only a no to one of the four points asks for work: the judges must learn it ([POINTS.md](POINTS.md)).
2. **`RECORD NAME`** stands ten times in patch 6. The names of the owner's records aren't public.
3. **Windows: NOT RUN**, all of it: PowerShell 5.1, pinned compiler, two images, launcher, gate on a plan, source gate and its number, `check_pins.py`.
4. **A reader** for what only I have read: the places in SERIES.md where parts met, `a4_page.py`, the change to `check_pins.py`, `last/3-shift-zero`, and the mends after the independent reading of the pages.
5. **The faster evaluator first?** Then patch 1 is another one. It lies ready ([EVALUATOR-ORDER.md](EVALUATOR-ORDER.md)).
6. **The five decisions on the operations** still have no row in DECISIONS.md. They weren't on my list, and the freeze rests on them.
7. A check with GCC 16.2, as the last-place session made it, wasn't repeated on this tree.

Statements are SOURCE, run here on Linux with OCaml 4.14.1 and gcc 13, unless marked.

## Contradictions between the parts

| Where | Taken |
|---|---|
| Sentence 1 has three of the four points in it, and the four points are to stand apart | the page in `patches` lacks those clauses; `last/1-points` puts them in, and then your sentence stands word for word |
| Sentence 2 calls every stop that isn't "exactly" one of the build a difference; patch 17 says that a stop cut off is incomplete | patch 17, by six words more: "as far as they were written" |
| "in both cells of the cause" | there are three, and an own stop has its cause in each |
| README: "counts as incomplete", while the runner says match | "..., whatever the runner says" |
| DIVISION has two parts in a round now, the page spoke of four | two |

## What I found on the way

- **`check_pins.py` would have stopped the installation.** Five digests in code belong to nothing that it knows: four came with patch 6 of the old series already, one with the Lean text. No public run can show it, since the script needs the PC. An independent reader found it. Mended in patches 4 and 7.
- **WORDS.md still had the old price of 6·7.** The new test that reads the page's tables found it in its first run.
- **No kept test noticed a runner that takes a stop with any cause for one of the build.** Now one does.
- Zero shifted left was the only cheap way to use up 2^64 units of work. With its own row nine test starts didn't reach their limit any more; they get there another way now.

## The new test of the page

`a4_page.py`, four seconds. It reads prices, kinds of row, the sets S and the digits read out of EDITION.md and holds them against `descriptor.json` for all operands below 32, and the worked prices of EDITION.md and WORDS.md against the planner. Its 67 changed pages are all noticed, and so were 203 changed descriptors that I tried besides. It doesn't see a sentence outside the tables that says something else.

## The set

Same 552 documents, new grants where a price decides. **The records come from the second evaluator, which knows the page alone; the reference evaluator gives the same bytes in all 1,104.** 713 keys, before 710. With zero shifted left: 564 documents, 722 keys, and two second evaluators agree on 9,128 records.

## Runs on the final tree

| What | Result |
|---|---|
| edition 4's set, evaluator, plain and renamed | 1,104 of 1,104, twice |
| the same, compiled | 1,856 match, 76 only reported, 252 refused as due, 12 no image, 12 incomplete, **0 different** |
| edition 3's set | PASS and PASS, renamed; compiled 421 of 434, none differs, 13 can't run, as before. Its folder isn't touched |
| programs of the older profiles | assembly text the same but for edition 3, whose depth is computed now (old patch 5) |
| the 13 older suites of the evaluator, comparers, gate, runner, 21 tests with images | nothing failed |
| **5,100 drawn starts, three judges**, at the price and one unit below on each side | **15,103 runs, 0 different** |
| 800 more with zero shifted left | 2,382 runs, 0 different |
| two long starts, about 140 MB each | eight compiled runs agree, each row passes |
| Lean, nine checks from nothing | exit 0 each, 734 theorems; with zero 740 |
| nine faults of mine | all noticed, one only after a new test |

Lists: [results/](results). The final trees differ from those of the long runs in two words of WORDS.md, one test row and `check_pins.py`; the short tests, both sets and six suites with images ran again after that.

**On the tree after patch 3** the suites with images ran too, without `a4_ends`: it asks a comparer that comes with patch 4, and moved there. After patches 1 and 2 only the short tests ran, since these touch no compiled program.

## The three things apart

| | How it can be left out | What it changes |
|---|---|---|
| four points | don't apply it; or `tools/points.py TREE 1 3` for some | words in three files. [POINTS.md](POINTS.md) has each word |
| `L` | don't apply it; its follower exists in a form for that | 137 of 1,104 records, by `,"L":N` alone |
| zero shifted left | it is the last | one row more, 42; three rules fewer. **Every shift of another number gets cheaper by 1**, since the zero test goes. 1 shifted left has an interval in place of "point and interval" |

All seven ways through these choices were applied with Git alone and the set run on each. Page digest for each: [PAGES.md](PAGES.md).

## Integers later

No sentence closes a door ([INTEGERS.md](INTEGERS.md)). The kinds of value stand in MEMBERS.md, not in the descriptor.

## Blind readers

The reader of the ten starts found no gap. One start was refused, which I hadn't meant: two labels held the same number, and the reader saw it. The reader of the ten runs names eight doubts, none of which changes a verdict; the best is that E3-g still sends the reader to CONFORMANCE.md. So nothing was mended on the page for them. For zero shifted left two passages were reworded, and a fresh reader answered seven questions right; the last rewording of one sentence, after that, has no reader yet. [blind/](blind)

## NOT RUN

Windows. `faults.py` of the Lean folder as a whole. The full suites with images on the variants of `last` that aren't the main chain. The two compared judges after a no to a point. Speed.

Lessons: before a digest goes into code, run the count of `tools/pins_linux.py`, since `check_pins.py` itself runs only on the PC and failed unseen for two series; and let somebody else read an install page even when its rehearsal is green, since the rehearsal can't run what matters most.
New ideas: PROPOSED (1) `check_pins.py` gets a mode without the PC that only counts literals it can't place (tools, every series); (2) `a4_page.py` for edition 3's frozen page against its descriptor, for reading only (editions); (3) build optional patches from scripts for every choice at once, so that an answer of the owner never costs a new series (cards with open questions); (4) the source gate's number and the pins of images in one file of their own, so that patches never carry them (evaluator).
