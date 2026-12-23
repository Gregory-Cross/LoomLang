# Parts 2 to 7

INFERENCE from my own runs and reading, unless marked. "The evaluator" is main at 4f07c55f with the four patches of `seven-in-todays-evaluator` and `combined-final.patch` of dot/0472, built on Linux with OCaml 4.14.1. The last patch has no pins yet, so the build refuses it ("raw source mismatch"). I set the pin of `program.ml` and skipped the staged one, in a scratch copy only.

## 2. An evaluator from the page alone

[own/e4.py](own/e4.py), Python, 557 lines: reader, grounds, screen, all 41 rows, whole records. **I pushed it before I opened the evaluator, a report or a finding.** It has not been changed since.

| Compared: exit and every byte | Runs | Different |
|---|---:|---:|
| the 508 documents, both observers | 1,016 | 0 |
| 12,000 drawn starts, both observers ([own/draw.py](own/draw.py), seeds 1 to 4) | 24,000 | 0 |
| 3,000 drawn starts with ruled definitions and bare nones ([own/rules.py](own/rules.py), seed 5) | 6,000 | 0 |
| 305 documents on the reader, names, live sites and uses ([own/reader.py](own/reader.py)) | 610 | 0 |

No difference, so no sentence had to decide one. What the 24,000 runs contain, events of the seven operations:

| | paid | short of work | certified | short of construction | stop at `hold` | stop at `commit` |
|---|---:|---:|---:|---:|---:|---:|
| two numbers | 3,425 | 3,104 | 3,690 | 2,312 | 184 | 296 |
| **a wrong kind** | **7,178** | **3,118** | – | – | **382** | **702** |

**Seen to fail.** 24 faults in the rules, 8 of them in the certified stop and 5 in the wrong kinds, each noticed ([own/plant.txt](own/plant.txt)). 15 faults in the reader, live sites and uses, each noticed ([own/plant-reader.txt](own/plant-reader.txt)). In the first round one fault changed nothing that a record can show and three broke my program, so I replaced those four. The fault "65 open brackets" was noticed only after I had added a probe. The evaluator with `sharper-S-evaluator.patch` differs from my unchanged one on exactly the two documents that OWNER.md names.

**Also carried out:** the schedule of DIVISION, digit by digit, for all 43,436 divisions of numbers below 256 with a ≥ b. Result, widths, digits read, N and the skipped actions are as the theorem says. S holds every c and is exact for all ten rows but `divmod.funded` with b ≥ 2, counted for all widths up to 6, for `shl` up to 5 ([own/sets.txt](own/sets.txt)).

**Not shown by this:** page, evaluator and I could still share a mistake where the page is the only source. Where a record shows a range, no run shows that a build's result doesn't depend on other digits (E4-b, "What a build may read"): NOT RUN.

## 3. The five places

| Place | Edition 3's page | Evaluator | Clarification or new rule |
|---|---|---|---|
| White space | agrees. The input page frozen with E3 says it in words (its line 18) | agrees: space, tab, LF, CR at each of six places; VT, FF, NBSP, NEL, NUL, BOM refused | **clarification** |
| The name `entry` | agrees: E3-a reserves the *occurrence* and forbids the parameter | agrees, all five kinds of name | **clarification** |
| Live site | agrees with E3-d and with contract 132, and with line 70 of the input page | agrees in 34 documents | **clarification**. "Each with another name" can never matter: a repeated variable is a ground, and grounds come first |
| Use of a value | agrees: the roots of E3-a (offered, literals, `builtin_pool`) | agrees in 9 documents | **clarification** |
| End of an incomplete run | **contradicts, twice** | **contradicts once** | **new rules. Both must change** |

**The incomplete run.** E4-e says: "Its exit is neither 0 nor 2. No comparison counts an incomplete run, neither as agreement nor as a difference."

1. *The exit.* SOURCE, `reference/ocaml/PROGRAM-INPUT.md` line 232, in the bytes frozen with E3: "When storage runs out, the process can also end before the driver chooses its code, with 3, with 2 as for a refused document". Seen: 13 divided by 3 with 8 MB of memory, and a division of 60,000 digits with 16 MB, both end with exit 2 and no line ([own/storage.txt](own/storage.txt)). The same page calls lack of storage "incomplete". So the reference evaluator would break the edition on the day of its freeze.
2. *The comparison.* An image that writes a wrong second line and then meets a limit would never count as a difference. SOURCE: the comparer that E3 binds says otherwise (`a1_compare.py`, `resource_stop`: "established mismatch" if a line is broken, else "incomplete"), and so does `compiler/m2/CONFORMANCE.md`: "An established violation that no continuation could remove takes precedence over incompleteness". AGENTS.md puts agreement of a compiled run with the reference above all else. If the author's sentence is really wanted, it is the owner's to decide.

The order of a limit on the result agrees with the evaluator in all eleven runs of [own/limits.txt](own/limits.txt): after refusals, `before-quote` and `hold`, before `commit`.

**A sixth place.** "At most 64 arrays and objects are open at one place." SOURCE: the input page calls this "a provisional tool limit". E3 took it over by reference; here it becomes a sentence of the edition, and DIFFERENCES.md doesn't list it. It only binds nested patterns, at 28 constructors. PROPOSED: keep it, since a later edition can loosen it at no cost, but tell the owner.

## 4. The questions to the owner

| | Fair? | Checked |
|---|---|---|
| Q1 | Yes. It would help to show prices, not only steps: `or` of 1024 with 1024 digits costs 4149, with the older count 5174; `and` of 1024 with 1 costs 1076 against 3124 | 105 documents: right, by my own evaluator |
| Q2 | Yes | 43 documents: right |
| Q3 | **Not whole.** Two things are missing: the same start can end as a refusal for construction in one build and as incomplete in another, because the buffer is asked for first; and the exit (part 3) | no start can show it |
| Sharper range | Yes. The cost is stated, but the Lean text and the compiled side must move together with the page | 2 documents: right |
| Short division | Yes. The "NOT RUN" can be filled: **19** of the 508 documents change | own count |
| *Not asked* | `review-of-prices` has a second small point: 0 shifted left by a long amount asks for a price as high as for any number. Its lean is to leave it. It can't be put later either, so the owner should at least see it | |

**SHARPER-S.md, the proof.** Followed step by step: lower end, K = 1, K = 2, K ≥ 3, the middle numbers and the upper end are right. The one step without a reason is "d ≥ t+1", which needs d ≤ 2t−1; that holds since t ≥ 2. My program decides each pair of widths by a divided witness or an excluding bound. **All 2,016 pairs with 64 ≥ a ≥ b ≥ 2: the set is max(5, a−b+4) to a+4, except for 7 at widths 3 and 2. None undecided.** Today's 5..R is not exact for 1,892 of them.

**Would I take it before the freeze? Yes**, under one condition: evaluator, compiled side, test set and Lean text change in the same round. Today's sentence is true ("S only encloses c"), so this improves the page and mends nothing. If the round can't be had, freeze without it. I wouldn't write the exception (3, 2) into the rule: one number is not worth a special case in four places.

**The short division:** yes too. It also removes a contradiction, for E4-b says "γ counts the steps" and DIVISION section 3 says the price of this row is more than its steps.

## 5. MEMBERS.md against real records

[own/members.py](own/members.py) reads the tables and walks the evaluator's records by them: 43,273 lines, 538 members in 65 sections ([own/members.txt](own/members.txt)).
- **Record to table:** no stranger, no missing member, no wrong form, no wrong order.
- **Table to record:** every member of every table was seen. Every member with a "When" was seen both there and missing.
- **The conditions:** 40 of the 48 were put as tests of their own, and all agree at each object. The other eight concern bare nones and open formations. They follow only from the equal bytes of part 2.
- **Seen to fail:** 6 of 6 faults planted in the tables.
- Reports before entry are checked for their six fixed members only. Their extras are covered by the equal bytes.
- One empty cell: `reference` in `slot_origins`.

## 6. Two blind readers

Two subagents, each with `page/` and edition 3's page alone; that they opened nothing else rests on their word. Eight starts each, sixteen whole records, between them two wrong kinds, computed zeros, two certified stops, three interruptions and one ruled call. **All 16 equal the evaluator's, byte for byte** ([readers/](readers/)). They used a small script to format lines.

They found no contradiction that changes a byte. Their doubts worth a change: the certified stop is spread over five places, and no example shows D as 0..0; "W is what is left" stands only in "Words"; E4-e's list for `before-quote` leaves out `pending_loops`; whether an incomplete run whose lines differ counts (reader A; it led me to part 3, point 2).

## 7. FREEZE.md

**Missing from the nine:**
1. **A last look at the last bytes.** OWNER.patch, the sharper range and this review all change the page after its review. AGENTS.md: a review covers only its exact snapshot. Somebody who isn't the author has to compare the frozen bytes with the reviewed ones and check the digests that the page names for MEMBERS, DIVISION and the descriptor.
2. **The input page.** The patches of point 5 change `reference/ocaml/PROGRAM-INPUT.md`. From then on the file behind the page's link has another digest than the page names. The page or the check list must say how to get the frozen bytes: `git show c1f40aeb40467b6e77f950908966bce31647fa67`. Tried: it gives the SHA-256 of the page.
3. **The exit when storage runs out**, if the owner prefers the author's sentence: then the evaluator must change first.

**The one I would doubt first: point 5**, the evaluator on main. FREEZE.md binds two Windows images by digest. For the last patch there are no pins, the build stops at them, and neither image has run on Windows. All agreement here and in the author's report was measured on another build.

Point 8 can take documents from `own/reader.py`.
