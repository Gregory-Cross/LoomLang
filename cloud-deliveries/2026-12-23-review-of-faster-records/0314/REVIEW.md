# 0314, faults in the writer of records: are the 17 documents needed?

**Suggested verdict: PASS WITH NITS** for the measurements, all of which I got again by my own means. **Its proposal to keep the 17 is not supported.** They add nothing beside the 200 start files and the repository's own checks. Without those checks, one document replaces them.

Base e28a039; the author's was e674e45. SOURCE: `a1_records.c`, `a1_case.h` and `a1_order.h` are equal in both. `a1_analysis.h` differs in `arm_source` only; the author's 18 edits there still fit, 0 to 1 lines lower. Everything below is SOURCE (run) unless marked otherwise.

Banks: **T1** 200 start files of edition 3, both observers, whole output against the evaluator. **T2** the repository's ten checks that compare compiled output (e3_offer, e3_shared, e3_stops, a1_order, a1_kinds, a1_offer, a1_form, a1_analysis, a1_jumps, a1_case), run on a planted copy of the tree. **T3** the 52 of 0304 and the 132 of 0320. **17** the author's set.

## Healthy runs

| bank | documents | runs that agree with the evaluator | of them: return / cut / scheduled stop / report / refusal without a record | other runs |
|---|--:|--:|---|---|
| T1 | 200 | 362 | 182 / 172 / 0 / 4 / 4 | not compiled 36; different 2 |
| 52 | 52 | 68 | 18 / 10 / 6 / 28 / 6 | not compiled 30; different 6 |
| 132 | 132 | 178 | 64 / 12 / 10 / 34 / 58 | not compiled 82; different 4 |
| 193 more of 0320 | 193 | 190 | 50 / 32 / 12 / 28 / 68 | not compiled 196 |
| 17 | 17 | 34 | 13 / 10 / 2 / 9 / 0 | not compiled 0 |

The different ones are known and were left out: DC-ordinary (depth guard, 2 runs), three 0281 documents (6) and canonical-is-K0, hash-is-H0 (4), which the image refuses because it knows only the labels K0 and H0. T2 healthy: all ten checks pass on Linux, a1_jumps without its twins, since that part also reads Windows assembly (its twins: NOT RUN). T2 images: 20,006 healthy runs without twins, repeated with the marks and equal once those are taken back.

## The author's claims, again

| claim | mine |
|---|---|
| 145 of 150 key faults are reachable in edition 3 | same; K003 K008 K018 K113 K133 show in no document |
| T1 notices 136 | 136. For the 14 others all of T1 was run with each planted writer |
| the 52 add 7 (K021 K024 K058 K093 K122 K145 K146) | same |
| the new tuple subject adds K034, K070 | same |
| the 17 notice all 145 | same |
| 14 number faults, all noticed by T1 | the 13 that stand in FAULTS.json, and N03, which the author left out: all noticed by T1. N16 stands only in another file: NOT RUN |
| 14 documents are the least for the keys | yes over T1, the 52 and the 17: 14 keys have disjoint sets of witnesses, and an exact search finds a cover of 14 and none of 13. The author's other 20 candidates were not in my search |

Method: one writer with all 150 marks over every document shows where a key is printed (784 runs, each the healthy text once the marks are taken back). Then each of the 176 faults was planted alone: at one witness in each bank, or over the whole bank where no witness was shown.

## The nine that T1 misses

| fault | 52 | 132 | T2, really run with the planted writer |
|---|---|---|---|
| K021 K058 K093 K122 K145 (report on a stored case) | yes | yes | e3_offer, 32 rows each |
| K146 (`batch` of a report) | yes | yes | e3_offer, 12 rows |
| K024 (`cause` of a scheduled stop) | yes | yes | e3_shared, 3094 rows |
| K034 K070 (a tuple as the subject of an analysis) | no | **no** | a1_analysis, 76 rows each |

So T1 with T2 misses none of the 145, and neither does T2 with the 132. T1 with the 132 misses K034 and K070. T2 also sees K003 and K113 in images of edition 2 (a1_kinds, 298 and 76 rows), which no document of edition 3 can show.

## My own faults (own_faults.py, frozen in EXPECTED.md before any run)

Number of documents that notice, and the first one. T2: the first check that notices, with its rows.

| fault | T1 | 52 | 132 | 17 | T2 |
|---|---|---|---|---|---|
| F01 add and sub exchanged in the symbolic deficit | 14 add00-W | 3 | 3 | 2 | e3_shared 24 |
| F02 operands exchanged in the evidence | 10 add13-W | 2 | 2 | 1 | a1_analysis 4 |
| F03 a scheduled stop always says visit 1 | **0** | 2 | 1 | 1 | e3_shared 1218 |
| F04 a sure deficit called undetermined | 2 add00-WC | 0 | 1 | **0** | a1_case 12 |
| F05 wrong position from the third slot on | 4 Fields-C | 0 | 11 | **0** | a1_order 12 |
| F06 a get of a formed part names the tuple | **0** | 0 | **0** | **0** | a1_kinds 2 (edition 2) |
| F07 a built-in part of a printed value without its tag | 1 Gap45 | 1 | 15 | **0** | e3_shared 4 |
| F08 add and sub exchanged in a stop under the hold | **0** | 1 | 1 | **0** | e3_shared 130 |
| F09 cuts from the outermost subject in | **0** | 0 | 1 | **0** | a1_analysis 24 |
| F10 a parameter bound at 1 after a jump of the entry | 3 DC | 2 | **0** | 1 | a1_analysis 20 |
| F11 numbers exchanged in a compare of wrong kinds | 6 Gap15 | 0 | 1 | 1 | a1_order 22 |
| F12 comma by place | 0 | 0 | 0 | 0 | 0 in all ten checks |

- **T2 notices all 11 that can show. The 17 miss six of them** (F04 to F09). A renamed key shows as soon as its line is reached, so 145 of 145 says that each line is reached, and nothing about the condition, the order or the operand in it.
- **F06** is a hole in edition 3: no document of T1, the 52, the 132, the other 193 of 0320 or the 17 fetches a formed part with a get. That agrees with a count over the evaluator's records: every part fetched there has a name of the pool or is the canonical zero.
- **F12** is equal on every run (INFERENCE from the text). The writer passes over the operands before the running one. The frame can't have reached that one before the earlier cells were filled, and they are emptied only at the parent's own commit or jump. So the test for an empty cell is never true, and the two conditions agree. It was frozen as `if (j)`, which gcc refuses (a variable set and never read), and planted as `if (comma || j)`.
- My predictions were wrong for F06 (I expected T1 and T3 to see it) and F09 (I expected T1 to).

## What to add

- 15 of the 17 are already in T1 or the 52. New are only NEW-tuple-subject and SUP-N48. N48 adds nothing: K146 shows in the 52, the 132 and T2.
- Three of the 17 (NoAnalysis, N22, N28) are there only for the author's three faults in one program's own report text. Each of those can show in that one program alone, so it asks for that document by construction. They add no key.
- **Beside T1 and T2: nothing is needed.**
- **Where a bank runs without T2, such as the 132 at the freeze: one document, `add-this-one.json`** (PROPOSED). It is an analysis whose subject is a tuple made of a part that a get took out of another formed tuple. Healthy, it agrees with the evaluator for both observers. It shows F06 at line 8 and K034 and K070 at line 10. T1, the 132 and this one together notice all 145 keys, all number faults and F01 to F11.
- `another-subject-gives-none-without-else`, one of the 193 documents of 0320 outside its set, already shows K034 and K070, but not F06.

## Nits in the author's report

1. It compares with start files only and never with the repository's own checks, which notice all nine that T1 misses. Its proposal "keep the 17-document set" rests on that gap.
2. "Minimum 17" is the least set that covers the faults from nothing. The owner's question is what to add to T1, and there the author's own table gives fewer: the 52 and one document.
3. "None is redundant" holds for NoAnalysis, N22 and N28 only through the three program-specific faults. For the writer alone 14 suffice.
4. N16 was run but isn't in FAULTS.json, and N03 is there but wasn't run.

## Not run

The three faults in a program's report text (G01 to G03), N16, the author's 20 other candidate documents, the twins of a1_analysis, a1_jumps and a1_case under planted writers, Windows and its pinned compiler. For the 136 keys that T1 notices, T2 was not run with each planted writer: the marks show only that T2 prints them, and a printed fault is not always compared (K024 is printed in 4 runs of e3_offer, which that check does not compare).

## Commands

S is a scratch folder with: `dot-deliveries/` (git archive of the author's branch), `d304/` and `d132/` (the delivery folders of dc8b2a64 and 7e886442), `li/` (shared/compiled of the review of stops and refusals), `tree/` (git archive HEAD compiler), and `load.py`, `t2.sh` from `t2/`. REF is the evaluator built by `shared/build_reference.sh`.

    python3 -B healthy.py S REF                       healthy.out
    python3 -B matrix.py S REF marks                  the 150 marks at once
    python3 -B matrix.py S REF 1/1 100000             176 planted writers, 9 minutes; then: python3 -B table.py S x > table.out
    bash S/t2.sh S/tree S/t2/healthy --log            ten checks, healthy
    python3 -B t2marks.py S x CHECK...                then: python3 -B who.py S x > who.out
    python3 -B t2plant.py S x FAULT CHECK...          t2plant.jsonl
    python3 -B one.py S REF F06 add-this-one.json     one document, one fault
