# Three proofs read

- **Program 11: PASS WITH NITS.** A yes means a rotation system with Euler's count in every part with an edge. That the graph can be drawn without crossings is not proved.
- **Program 13: PASS.** A yes means that d is the least distance.
- **Program 09, shorter: PASS WITH NITS.** The four statements and everything under them are the old ones.
- **Program 07: PASS WITH NITS.** Ending and price are right for every input, also for those that aren't numbers.

**Still open**
1. **Which way in? PROPOSED: way A of [INSTALL.md](INSTALL.md)**, eleven patches from `main`. The long proof of 09 then never enters the public history. Way B, the series you asked for, ends in the same files but keeps the long proof in the history.
2. **Owner:** yes or no to each of the five sentences in `public/`.
3. **A reader for my own lines:** the mended pages, the new pins, and two new theorems on 07 (`price_numbers`, `otherwise`). A fresh reader checked the pages before my last mends, not after.
4. NOT RUN: Windows; Lean on today's `main` (`b8747bab`), where the patches apply.

Written 2026-12-24T10:13:14Z. SOURCE, run here, unless marked. Lean 4.34.0 could be downloaded.

## 1. Expected and proved

I pushed [01-expected.md](01-expected.md) before I opened a proof; [02-compared.md](02-compared.md) compares. For 11, 13 and 07 nothing that I expected is missing. The statements on 09 hold only for inputs of the documented form, the only one that `run.py` sends.

## 2. Can a definition be emptied unseen?

Eight tries ([tools/eight.py](tools/eight.py)), each with proofs that build. **Before my pins four went unnoticed, now none** ([before](logs/eight-before.txt), [after](logs/eight-after.txt)).

- 11 and 13, one each: the theorem could be about another program, if a line in the folder also changed how programs or texts are compared. This gap was in the folder's check already. The comparison now names its own tools.
- 07, both: it came without any pins. It has them now.
- "Before" is the audit of the base, with the packager's pins for 11 and 13.

## 3. The build

- From nothing, one thread: passed in 6 min 25 s, with other checks running beside it. 1,724 theorems, only Lean's three axioms, 46 files read again by `leanchecker` ([log](logs/fresh.txt)). Only the two README pages changed after it.
- The folder's faults: 38 of 38 noticed, run in three parts ([log](logs/faults.txt)).
- Every commit of both ways builds without a warning ([A](logs/each-clean.txt), [B](logs/each-series.txt)), with modules kept from earlier builds; only the final tree was built from nothing.

## 4. Drawings, and the price of 07

- **One line said it:** a comment in `Planar/Proved.lean` called the yes "the answer that says: the graph can be drawn without crossings". Mended.
- Two more could mislead. The README's first paragraph said the folder proves "that their yes is right", with 11 as an afterthought. The name `Spherical` is now `EulerTwo`.
- The shelf's table and the page of 11 say what the program is for, not that it is proved.
- 07: 200 drawn inputs, 120 of them not two numbers. The evaluator, Lean's own formula and mine agree on all 200.

## 5. The shorter 09

Same words, same definitions: 7 theorems and 434 constants under them compared. As delivered it gave warnings, which the folder's check refuses; mended.

| Bytes | Long | Short |
|---|---|---|
| `Shelf/Walk` | 179,656 | 128,572 (28% less) |
| the whole folder | 419,776 | 359,179 (14% less) |

The second row includes what I dropped elsewhere (section 7).

## 6. The series and the sentences

Way B has six commits, not the packages' number: the shared lemmas go in with program 13, so that each commit builds all its files. As a stranger I read the packager's five sentences so:

| Sentence | |
|---|---|
| shelf's page | mended: "proved but for one last step" sounded like nearly proved |
| page of 13 | true, unchanged |
| page of 11 | mended: "a classical theorem" didn't say that it isn't proved here |
| front page, 13 | true; now also in a form that needs no other sentence |
| front page, 11 | true; shorter, and "Euler's count" is spelled out |

## 7. Left out

- `Ending.lean` of program 07, a tool for endings of any program (185 lines): no theorem on 07 needs it.
- Unused lemmas in the files on 09, 10 and the shared tools, among them `ProofCompact.lean`. For program 10 that includes one lemma, `main_bad`, on inputs of another shape, which no page mentions.

Lessons: pinning statements isn't enough; the comparison that ties a theorem to its program has to be attacked too.
New ideas: PROPOSED · keep the shelf's loader and comparison in checks/ instead of in the proof folder, so that no proof file can touch them (reference/lean/E3-shelf); state 09's soundness for every input, as 11 and 13 do (reference/lean/E3-shelf).
