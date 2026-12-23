# The edition with multiplication, division and bitwise operations: second text

**Verdict: PROPOSED, ready for the last review.** From this text two careful readers write the same record. In three rounds, six readers who saw only the text and the pages wrote 60 records by hand, and every one equals the program's byte for byte. All eight repairs of the review, its smaller points and the four decisions are in the text. The exact price of division is proved and counted.

**Still open**
- The last review itself. Everything here is the author's evidence, also where subagents did the work.
- A choice for the owner that the decisions may already contain: digits are shown as ranges and `interned` is gone **for all operations of the new profile**, also for `add`, `sub` and `compare`. If ranges were meant for the seven new ones only, three rows of the member table change back (part 2, choice 1).
- The descriptor with its digest is not made. [descriptor-rows.json](descriptor-rows.json) lists only what it adds.
- The emission of a product with a zero factor takes one word of each operand, while its ranges name the whole scan of the page. The text allows this ("it may do without some of them"). Who wants ranges that are observed exactly must change `nat_mul` or the row.
- **NOT RUN:** any compiled Loom program; the reference evaluator with any of the new rows; the pinned Windows compiler; clang's address checker; time measurements. The project's evaluator was built here with OCaml 4.14 and small additions, not with its pinned tools.

## 1. The parts

| Task | Where |
|---|---|
| 1. The text | [EDITION.md](EDITION.md), [EXAMPLE.md](EXAMPLE.md), [descriptor-rows.json](descriptor-rows.json) |
| 2. Changed sentences, old and new | [pages/CHANGED-SENTENCES.md](pages/CHANGED-SENTENCES.md): 26 changes on 7 pages |
| 3. The price of division | [division/DIVISION-PRICE.md](division/DIVISION-PRICE.md) |
| 4. The table of members | [MEMBERS.md](MEMBERS.md); for scripts `members/members.json` |
| 5. Cases | `cases/checks.json` (267 starts), `cases/records/` (112 whole records of 56 starts, both observers) |
| 6. The readers | `readers/`, with every record and their notes |
| 7. C functions | [runtime/README.md](runtime/README.md), `check-c/` |
| 8. Order of building | [BUILD-ORDER.md](BUILD-ORDER.md) |

## 2. The repairs, and where I chose otherwise

| Fault of the review | In this text |
|---|---|
| 1. Names | As proposed. The spelling stays `["formed",k]`: E3 has it, and the profile tells which rule holds |
| 2. The zero test | As proposed: a mark in the header. The record calls it `zero-mark` |
| 3. Reads of the emission | As proposed, and further: see choice 1 |
| 4. `p` of the shifts | Defined in table E4-b |
| 5. Sweeps of a division | As proposed: `compare` down, then `subtract` up if the quotient is not 0 |
| 6. The certified stop | As proposed. An end is `{"minus":…,"plus":…,"power":…}`, always, also if the number is small, so that a writer needs no threshold |
| 7. Right shift without a size pass | A member `header_size` in the quote, where the fact is known. Not in a later phase, since a refused run would then not show it |
| 8. Members by row | The table, for all lines and rows and not only the new ones |

**Choices of my own** (PROPOSED)
1. **Ranges for every row of the profile.** The review asked for them for the seven. Decision 1 says "a record", and `shl` makes long numbers easily. By the first draft, a sum of two numbers of about 35,000 digits would otherwise still break the size of a record. Other answers: the seven only; or the old sums keep single digits up to some length.
2. **`primitive` names the row only if the event commits**, for all seven. E3 differs here between its own operations. One rule is easier to follow. `add` and `sub` keep E3's exception.
3. **Limits of a build** are the build's choice and are named by the build. The functions name theirs exactly in `runtime/a4_nat.h`.
4. **The set S of a division stays 5..R**, as on the page. The text says that it is an enclosure. The exact set would need a proof for each pair of widths.
5. **The changed sentences hold for a4-pair.** The old ones stay for the earlier trials, whose kept records use them.

## 3. What was checked

| Claim | Judge | Result |
|---|---|---|
| What E4 takes over from E3 is written rightly | the project's reference evaluator, byte for byte, with E3's own forms: all 246 start files of E3 and 12,000 random starts, both observers | 24,442 runs agree, 4 are refused by both. 46 have a pre-entry ground that this program does not judge |
| Prices, S, D, names, ranges, payments of the new rows | a second reading with other means, by the same author: all pairs of operands below 16 for each of ten operations at four grants, and 1,500 random starts | 23,480 runs agree |
| | the first draft's answers, made from the pages with another program | 226 of 245 the same; 19 differ only by the new price of division |
| Every record has exactly the members of the table | `members/check_records.py` | all records above; every row of the table was met |
| The checks notice faults | 28 faults planted in the program | 28 noticed |
| The count of a division is exact | the schedule carried out action by action: 43,436 pairs with n < 2^8 and 12,192 pairs up to 64 digits; formulas for all widths up to 300 | all hold; 26 planted faults noticed |
| The C functions | Python's integers: 977,520 questions in each of four builds, 446,704 with 32 bits, two more builds that stop at any wrap in a price | no difference; 87 planted faults, 85 noticed, 2 proved to change nothing |

I read the proof of the division price and the changes in the C text line by line, and followed the algebra myself. The rest of the C text is the draft's, which the review had passed.

- **A control that paid.** The first run of the planted faults also "noticed" the unchanged program. Two faults had been counted as noticed for no reason: the check never asked whether S is exact, nor which allowance a stop names. Both questions are now asked.
- **The corrected cases of division.** SOURCE · CASES-DIVMOD-COMPARE has five starts that change, G23 to G27, and only in their work. The review's list was right. In the review, one remark holds only in part: the draft's price tends to 4/3 of the exact one only if the quotient and the divisor both grow long.

## 4. The readers

Each round had two fresh subagents with the text, the pages and ten bare starts. They never saw the program, its records or each other.

| Round | Starts | Equal to the program's | What they found unclear, and what I did |
|---|---|---|---|
| 1 | refusals, certified stop, computed zero, nested operation | 20 of 20 | 12 sentences, among them: which L; `K` and `L` of `divmod.zero`; how a tuple is printed; whether S uses the zero mark. All mended |
| 2 | far shift refused, stop after payment, analysis, rules, installed constants | 20 of 20 | whose `activation` a line of a rule shows, and 8 smaller ones. All mended |
| 3 | matched rule, bare none, branch, refused call, shared division, wrong kind | 20 of 20 | whose `activation` a rule's binding has; the depth of the payload's reference; which `child` a pending frame names while an analysis runs inside it; and 6 smaller ones. All are mended. **These last mendings have not been read by a fresh reader** |

INFERENCE · Agreement of readers shows that the text can be read in one way by them. It does not show that every sentence is needed or that a person reads as they do. All six are the same kind of model as the author, so a shared habit of reading could hide a gap. In rounds 2 and 3 the readers named places, all in lines taken over from E3, where another reader might have written other bytes, although nobody did. The last review should look first at the paragraphs on rules in MEMBERS.md, which were mended after round 3.

## 5. Run again

```
python3 -B members/render.py --check ; python3 -B pages/changes.py --check
cd cases ; python3 -B make_cases.py --check ; python3 -B check_random.py ; python3 -B plant_faults.py SCRATCH
python3 -B check_against_reference.py EVALUATOR 6000 ; python3 -B check_against_draft.py DRAFT_FOLDER
cd ../readers ; python3 -B compare.py round*
```

SCRATCH is an empty folder outside the repository, EVALUATOR a build of `reference/ocaml`, DRAFT_FOLDER the first draft from its branch. The checks of `division/` and `check-c/` are described there. The planted faults take about 100 seconds, everything else at most half a minute.

Lessons: run every planted-fault check on the unchanged program too, and refuse "noticed" without a reason; here that control showed two empty verdicts (`cases/plant_faults.py`). Equal answers of readers are not enough: ask each one where another might have read otherwise, since all the last faults of this text were found that way and none by a difference (`readers/*/NOTES.md`).

New ideas: (1) let the comparers of the project read `members/members.json`, so that text, reference and image are held to one table (editions); (2) write the same table for E3, since E3's own page points to line numbers of a file that the repository doesn't have (editions); (3) use `cases/random_starts.py` against the reference and the image, since it found forms that no kept start reaches, such as a wrong kind stopped under its hold (method); (4) nine decimal digits for each pass in `m1_nat_decimal`, an idea of the first draft, before `shl` is in use (runtime).
