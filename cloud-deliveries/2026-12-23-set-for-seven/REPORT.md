# One test set for the seven operations

| What | Verdict |
|---|---|
| **The set** | Done, PROPOSED. **508 documents, 174 of them the small set.** Both are in [set/](set/README.md) with the expected records and a runner |
| **The patched evaluator** | **No difference** from records written from the page alone, on any document of the set or the pieces, except two starts at the evaluator's own size limit |
| **Compiled programs** | **One fault, new:** a program of a4-pair with a ground of its own, such as an undeclared choice, gets no report. The image refuses it with exit 2. One line repairs it: [patches/reports-of-a4.patch](patches/reports-of-a4.patch) |
| **Planted faults** | The set notices all 816 changed evaluators that can be noticed, and all 207 changed compiled sides. It was chosen with these in view, so the fair number is this: of 80 new faults, written by an agent that had seen neither bank nor set, **the small set noticed 72 and the whole set 78**. I then closed those gaps |
| **Edition 3** | None of its 1,301 different start documents in the repository changes under the new evaluator |

**Still open**
- **Owner: the price of `and`, `or`, `xor`** (here R+1). With 2(m+1), 105 documents change, 26 of them in the small set. The set is made again with one command.
- **Owner: the order of a division's three names** (here quotient, remainder, tuple). With the tuple first, 43 records change and no document.
- **Owner: what a division without room says.** No start can bring it about, so nothing in the set depends on it.
- **Another reader** for `reports-of-a4.patch`, for `tools/writer.py`, and for the sentence that I gave to each key.
- **The gate** withholds every run of a4-pair until the table of stored starts `E4-A4` is there. This set could fill it. Even then it withholds some documents for good (part 6).

Statements are INFERENCE from my own runs unless marked. "Evaluator" is main at 97034608 with the patches of INSTALL.md, built on Linux with OCaml 4.14.1.

## 1. What a set must show

[list/LIST.md](list/LIST.md) was written from the page alone and pushed before I opened any piece. It has 180 lines and 14 things that **no start can show**. The main ones: a build's limits, lack of room for the buffer, which digits a program really reads and how often, the steps of a division (only their number is seen), and the words of a refusal.

A script makes 684 checkable keys of it ([list/LATER.md](list/LATER.md)), and each has its sentence of the page. All quotes are checked against the page's text.

## 2. The pieces joined

The pieces hold 2,845 documents.
- **81 say the same as an earlier one but for labels.** 29 of these are the contributor's own two selections.
- **1,410 show the same keys as an earlier one**, with other numbers. That was counted with the first 623 keys.
- **The pieces together show 544 of those 623 keys.** They had almost nothing on analyses as operands, reports before entry, unmatched calls, and widths 62 and 63.

| Set | Documents | How it was chosen |
|---|---:|---|
| first small set | 127 | shows each of the first 623 keys. No smaller choice exists among the 5,069 candidates (exact solver). Pushed before any fault was run |
| small set, second choice | 166 | the same for 684 keys and all faults known by then, again without a smaller choice among the candidates |
| **small set** | **174** | with eight documents for the hold-out faults. It is no longer proved smallest |
| **whole set** | **508** | besides, two documents for each key and fault where there are two, most with one operation, so that a fault can be located |

Why so many, when the contributor needs 14? A run ends only once, so each refusal, stop and report needs a document of its own. The 14 notice 488 of the 816 evaluators and 33 of the 80 new ones.

[set/SET.tsv](set/SET.tsv) gives each document its origin, its key and the page's sentence. 254 come from this delivery, 254 from the pieces.

## 3. Expected answers from two sources

My [writer](tools/writer.py) covers the whole of a4-pair. I froze it before its first comparison, and I hadn't seen the evaluator's source.

| Compared | Runs | Different |
|---|---:|---:|
| contributor's records against the evaluator (dot/0429) | 4,000 | 0 |
| my writer against the evaluator, on all pieces | 5,690 | 4, see below |
| the same on the starts that I added | 4,804 | 0 |
| the same on edition 3's documents, carried over to a4-pair | 2,597 | 2, see below |

**Every difference, and who is right**
- **4 runs, `limit-shl-8e6` and `limit-shl-2e24`:** my writer gives a record, the evaluator says that it forms at most 8,000,000 digits. Neither is wrong. E4-e: "How long a number, how high a price and how long a record may be is the choice of the build". They are not in the set.
- **2 runs, a document with more than 100,000 root paths:** the evaluator is right to refuse (E3-d, the walk bounds). My writer doesn't count them.
- **Wrong documents of edition 3 that my first writer let through:** the evaluator was right each time, by E3-a (names, unknown members, a mark in a choice's name). I corrected the writer.

No record of an admitted document ever differed, except the four at the size limit.

## 4. Planted faults

| Noticed by | Changed evaluators, 816 | Changed compiled sides, 207 | Hold-out, 80 |
|---|---:|---:|---:|
| first small set, by the list alone | 798 | 188 | – |
| second small set | 816 | 207 | 72 |
| whole set at that time | 816 | 207 | 78 |
| after the last additions | 816 | 207 | 80 |

Six more changed evaluators can't be noticed by any start; [faults/evaluator/NOTES.md](faults/evaluator/NOTES.md) gives the reason for each. [faults/NOTICED.tsv](faults/NOTICED.tsv) has every fault. All the kinds that were asked for are among them.

**What the first set missed** shows what a list from the page overlooks:
- An odd quotient that reads differently backwards. 57 ÷ 5 does it, 13 ÷ 5 doesn't.
- Products of ones long enough to need a carry of more than 7 digits.
- S for a divisor of one digit: 1 ÷ 1 gives the same S under the wrong rule, 6 ÷ 1 doesn't.
- A refusal at a second visit, or after construction was already spent. Only there do `visit` and `C` in the evidence differ from the simple guess.

A few changed evaluators are noticed only because they crash.

## 5. When the owner decides otherwise

[tools/choices.json](tools/choices.json) is the one place for each answer. `tools/make.py again` writes the new set and names the documents that change. A start paid to the last unit gets a new grant, so that it still is.

| Other answer | Another grant and record | Another record only | An evaluator built for that answer |
|---|---:|---:|---|
| price 2(m+1) | 95 | 10 | 1,016 of 1,016 runs match |
| tuple first | 0 | 43 | 1,016 of 1,016 runs match |

The set for 2(m+1) still shows all 684 keys. The lists are in [tools/again-price.txt](tools/again-price.txt) and [tools/again-names.txt](tools/again-names.txt).

## 6. Compiled programs on Linux

[compiled/COMPILED.tsv](compiled/COMPILED.tsv) says it for each document.

| Class | Documents | With my patch |
|---|---:|---:|
| an image runs it to its end | 431 | 431 |
| an image only reports | 4 | 17 |
| refused, as by the evaluator | 54 | 54 |
| not at all: a rule that may not match | 3 | 3 |
| not at all: **the fault** | 13 | 0 |
| incomplete: a certified shift with W ≥ 2^63, exit 3 `quote capacity` | 3 | 3 |

**The fault.** `report_only` in `compiler/m2/machine/calls.py` writes the edition as the fixed text "3", and the runtime of a4-pair takes only 4. Smallest start tried: `CF/undeclared`, in the set as `report-undeclared`. The line is on main too, but does harm only with a4-pair. With the patch no run differs from the evaluator (before: 52).

**Under the gate.** A withheld or incomplete run is a failed run, never a match. Of the 2,032 runs (two observers, two build modes):

| Gate | Match | Withheld | Incomplete | No image, or refused by the compiler |
|---|---:|---:|---:|---:|
| today | 0 | 1,952 | – | 80 |
| if the table were there | 1,368 | 572 | 12 | 80 |
| with `optional-three-forms.patch` too | 1,740 | 200 | 12 | 80 |

The last 200 are 36 documents with an analysis as operand, which the gate's judge doesn't take since they have no record, and 14 with a ground of their own ("Match only").

## 7. Edition 3

- **Same answers:** 1,301 documents, 2,602 runs, old evaluator against new. 2,600 runs are equal to the end. `deep` outlasts 100 seconds in both; its first 60 MB are equal for the observer `ordinary`, the rest is NOT RUN.
- **Need not be repeated:** the 25 inherited rows with their prices, analyses, rules, jumps and the bounds. This set assumes that edition 3's set is run beside it.
- **Must be shown again:** the digits read by `add`, `sub` and `compare`, now ranges; the profile's name in the evidence; each ground before entry once, because of the fault above.
- 260 of edition 3's documents notice only 80 of the changed evaluators.

## 8. For a stranger

[set/README.md](set/README.md) says how to run the set against a program in any language, with or without the runner. The runner compares record and exit and never judges the words of a refusal. I tried it with 18 stand-ins: two right ones, one of them with other words in its refusals, and 16 that err in one way each. It judged all 18 rightly ([tools/test_run.txt](tools/test_run.txt)). No real evaluator in another language has been tried.

## NOT RUN

- Windows, the pinned toolchain, the launcher.
- Lack of storage, memory faults (none planted, as asked), time.
- A third price. It needs one line, `STEPS` in `tools/writer.py`.
- The gate with a real table; I asked it with a row made from each start.

Two agents wrote the two fault banks, a third the hold-out. I ran all three banks on the set myself, checked the compiler's fault, and tried its repair.

Lessons: a key such as "S for b = 1" isn't shown by the first start that has b = 1, but by one where the next best rule gives another answer (`list/LATER.md`, `S.sharp`); and score a set on faults written after it was finished, since the others only say that it was fitted to them.
New ideas: (1) use this set as the table `E4-A4` (gate); (2) a check that no edition number stands as fixed text in the emitter (compiler); (3) carry all documents of an edition over to the next profile and compare, which tests the inherited rows at no cost (tests); (4) let each new page come with a writer made from it alone, which finds unclear sentences before an evaluator exists (cards).
