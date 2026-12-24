# Three packages read: the loop page, the second set, program 14

**Verdicts.** Each patch is against 841eb91f13d22a39ee7c0df37af62a899f774bc8; the series also applies to fb5279fe9430a8fc9dd6a509db2f124a75b52080, today's main. How to install: [INSTALL.md](INSTALL.md). Digests: [DIGESTS.sha256](DIGESTS.sha256).

| Patch | Verdict |
|---|---|
| `1-loop-page.patch` | **Install.** Three new readers were right on the first run. One sentence was false and one number was off; both are mended, and seven other places are clearer. |
| `2-second-set.patch` | **Install.** Every result and price is right by the page. The runner could pass an emptied set if somebody also renewed its digest; now it can't. (2^130 − 1) + 1 is right and added. The public runner is written anew, inside this folder. |
| `3-table.patch` | **Install, in the new form.** The tree with four branches costs 77,498 work at n = 256, against 504,456 for the received program on the same input. |
| `4-front-pages.patch` | **PROPOSED. The owner decides.** Four places contradicted the freeze. |

No byte of `compiler/` or `reference/` changes.

**Still open**

1. What I wrote is read by nobody else: `public.py`, `playground.js`, the new tests, program 14 with its line in `run.py`, and the mended sentences. No new reader has tried the mended loop page.
2. **Dot's folder (c) isn't in the series.** `public.py` takes its place.
3. The owner's yes for patch 4.
4. NOT RUN: Windows, PowerShell and macOS; compiled programs; human readers (all readers were models); a machine proof for program 14; `check_pins.py` to its end (INCOMPLETE on Linux because of `gcc.exe`, also on the untouched commit).

What stands below is SOURCE (run here on Linux: OCaml 4.14.1, Rust 1.97.0, Python 3.13, Node 22) unless marked.

## 1 The loop page

Each reader had the page, its small examples and a run command. The pages RUN and WRITE lay ready in case they got stuck; nobody opened them.

| Reader's loop | Right on the first run | Refusals | What made them guess or read twice |
|---|---|---|---|
| largest number of a list | yes | 0 | "It can't be an operand": what is "It"? What does `get` give inside the list? |
| is the list in order? | yes | 0 | that a site is used once; how to write i − 1; `[[2, "more"]]` |
| how often is a number in a list? | yes | 0 | how `main` names a part of the input (`let`); which numbers make a round dearer |

- **False:** a loop from i = 1 that asks "is i equal to n?" was said to run on for the empty list. The second reader built it for neighbours: it ended with `option.0(⟨⟩)` for 70 work. The same mistake in a sum does run on. The page now says both.
- **Off:** the record of the loop that waits has 102 million bytes, not 97, with the names of sites that the page itself uses.
- All other numbers hold: `check_pages.py` types the commands, `tools/loops.py` runs the rest (18 starts, among them each refusal named on the page).
- The third reader guessed about 7,500 work for 40 entries; it was 5,150. The page now gives the cost of a round at four lengths.

## 2 The second set

**Answers.** I wrote a small evaluator from the page of the edition alone (`tools/page.py`, 100 lines) and fixed its answers by digest before I compared. It agrees with the set on result, ending, amounts paid, sample and balance in all 138 runs, not only for twenty programs. Limits: the first three rows of the answers had been on my screen before; the records themselves, line by line, come from the reference only.

**Damage.** What the received runner said, and what it says now:

| Damage | Received | Now |
|---|---|---|
| file missing or changed, line too many, set emptied | `SET ERROR` | `SET ERROR` |
| emptied, a line too few, too many or twice, and the digest in `run.py` renewed | `PASS: 0 of 0 runs match` and exit 0 for the empty set; `PASS: 10 of 10` with five lines left (these two tried) | `SET ERROR`: the number of programs is in the runner, and no name may stand twice |

**(2^130 − 1) + 1 by hand.** a = 130, b = 1, m = 130, p = bits(2·133) = 9. Work a + b + (m + 1) + 4p + 2(m + 1) = 130 + 1 + 131 + 36 + 262 = 560, and 3 for entry and two reads: 563. The sum 2^130 has 131 digits, so construction is 131. The reference pays the same. With a carry lost at digit 128 planted in the reference, the **frozen set passes** (434 of 434), the other 69 programs pass, and only the new one fails.

## 3 The public runner

**As delivered it is right in what it compares, but I don't take it.**

- It holds 144 answers of the older version of the set, by the older names, so on the set of patch 2 it fails. With the older names restored by digest, the Rust evaluator got 138 matches and no difference; the other 6 runs are of the three documents that the set no longer has.
- With only one program left in its file of answers it says 2 of 2 and ends with exit 0, since it takes the number from that file.
- Its good end is `PUBLIC MATCH` with exit 0. A script that looks at the exit takes that for a pass.
- It brings a third evaluator, a file of faults, an extractor and descriptions of output formats: seven files.

`public.py` (52 lines) uses the answers and the checks of `run.py`. It never says `PASS` and never ends with 0: all the same is `ANSWERS ONLY … RECORDS NOT COMPARED` with exit 4.

| Evaluator | Result |
|---|---|
| Rust, `contrib/evaluator-rust` | 140 of 140 the same |
| Playground, by `playground.js` | 140 of 140 the same |

So there is **no difference to decide**.

A stranger got the folder and two evaluators, one with a planted wrong price and another name for `end`. They found both faults, and said rightly that the good one may not claim to pass the tests of edition 3. Four sentences of the README are mended after them.

## 4 Program 14

Same input for all: n changes and n reads, each in mixed order. Work / construction:

| n | received | way, 2 branches | way, 4 | way, 8 |
|---|---|---|---|---|
| 4 | 2,454 / 275 | 650 / 56 | **560 / 48** | 716 / 68 |
| 16 | 15,574 / 1,644 | 3,358 / 351 | **2,969 / 309** | 4,149 / 445 |
| 64 | 90,117 / 8,731 | 17,374 / 1,974 | **15,559 / 1,765** | 17,563 / 1,956 |
| 256 | 504,456 / 43,580 | 86,451 / 10,335 | **77,498 / 9,287** | 94,869 / 11,082 |
| 1024 | 2,628,495 / 208,890 | 415,253 / 51,239 | **371,413 / 46,087** | 478,140 / 57,357 |

Prices from the Rust evaluator; for the received program up to 64 and for mine up to 256 also from the reference, the same. Three branches cost less than four at no size but were near at 16 (3,293) and 64 (16,170); five and sixteen were dearer everywhere.

- The report's 422,224 is of a sister program that takes its changes as a chain. The program in its patch takes a tuple and costs 504,456.
- The outsider's 78,187 is of the size that I get. I haven't seen that program.
- **Most of the gain is the way, not the four branches** (504,456 to 86,451, then to 77,498). And part of it is moved, not saved: `run.py` finds the base-4 digits of a position outside of Loom, where nobody counts. The README says so.
- A way of the wrong length fits no rule, so the run ends in a failure and never in a wrong number: all 32 combinations tried.
- 2,000 random tables agree with a Python table, 200 of them on the reference too. Four planted faults were seen in 42 to 297 of 300 tables.
- The README has the form of the others and the proof idea: an induction on the length of the way.

## 5 The front pages (PROPOSED)

| Place | Said | Proposed |
|---|---|---|
| README.md, line 7 | "any rule may still change" | the rules and prices of edition 3 are frozen; another meaning or price would be a new edition |
| README.md, line 54 | edition 3: "Drafts." | a line of its own: frozen, which doesn't mean that evaluator or compiler is proved or accepted. `docs/spec` stays "Drafts" |
| docs/start/SHEET.md, line 5 | "a draft: any rule or price may still change" | frozen |
| docs/start/CHECK-A-RECORD.md, line 7 | "proposed located records" | the heading as it is in the edition |

I searched README.md, `docs/start`, `docs/about`, `examples`, `playground` and `contrib` for words such as draft, change, provisional and proposed, and read the hits. The others speak of DESIGN.md, `docs/spec` or the earlier milestone, which aren't frozen.

## 6 Tests on the final tree (2a81247bf6ff521d1ea3a1d85514c3746150385e)

| Test | Result |
|---|---|
| `check_pages.py`, with the 13 suites | 96 as printed, 0 not |
| `examples/run.py all` | 28 lines, 28 MATCH |
| `second-set/run.py` on the reference | PASS, 140 of 140 |
| `second-set/test_runner.py` | 15 tests, OK |
| frozen set, plain and renamed | PASS; PASS, renamed |
| `check_pins.py` | INCOMPLETE, as on the untouched commit |

Seen to fail: `check_pages.py` with three wrong numbers planted; `test_runner.py` without the count, and with exit 0 in `public.py`. On today's main I tried that the patches apply and give the tree named in INSTALL.md; of the tests only that of `record-diff` ran there, and it passes.

Lessons: a digest in a runner guards against damage, not against somebody who renews it for a broken set; the number of cases belongs beside it. And a fault planted in a shared number library also spoils the reading of the input, so plant it in the priced step.
New ideas: the frozen set passes an evaluator that loses a carry at digit 128, so the next edition's set should have a sum with one carry through more than 128 digits; the shelf's older programs compare positions in loops, and free matching on a chain of cases could make them cheaper too.
