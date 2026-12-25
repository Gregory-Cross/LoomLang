# What I decided, and why

SOURCE: read or run here, unless marked.

## 1. Equations (algebra-read's 23) or inequalities (three-for-math's 24): 24 alone

- 24 has a sign `=`, so each question of the other is one of its own. Tried: the other's example, four points and a parabola. With the last point (3, 11) 24 says that there is none, with (3, 10) that there is one, and `find.py` finds the evidence for both.
- It is proved for the same: each yes right for every input, and evidence for one of the two in every case.
- By three-for-math's count it costs 2 to 7 % more work. Two programs for one question would cost a visitor more.
- Kept from the other: the parabola, as 24's fourth input, and the line in RUN.md that leads from the old question about equations to the shelf.

## 2. Program 12: the old program, with its third answer explained and proved

- Both deliveries are right about different programs. algebra-read adds a second one for edition 4 (any prime, any degree). three-for-math shows that the proof of the old one holds for edition 4.
- The second program shows a visitor little: by its own report both end at degree 3 or 4 through `run.py`, since the record grows too long.
- What is new for a visitor, "it has factors", the **old** program answers already; no page said so. Its proof (`Product.lean`) is about the old program. Taken, with the new page and the two new inputs.
- One theorem was missing for the page to be true for both editions: the third answer on edition 4. I added it (`Older12.productRun`, ten lines, carried over like its neighbours).

## 3. The allowance of 13: three-for-math's formula

The two work formulas differ in one factor only: (n + 2)(2^m + 2m + 4) here, (n + 3)(2^m + 3m + 4) there. So this one is always smaller, up to 43 % by its report. Both hold for right and wrong certificates of the same form.

## 4. `series/17` or the judge: the judge

It covers 17's case, and 17 has holes that proof-check shows. The judge was made before `23-names`. That one brings a check of its own (`Carried.lean`), which the judge's patch would have thrown out; both are in now.

## 5. Numbers

21 colours, 22 circuits, **23** a refutation, **24** inequalities, **25** never negative. Each number is given once. If a program gets a no, its number stays free, since the proofs and other pages name it. Only one program had to move (never negative, from 24 to 25), and one was dropped. The theorems of edition 4 had two items 46 and two 48; they run from 1 to 53 now, and 23 and 25 have their items.

## 6. The shelf: ten to meet, the rest on a second page

A visitor meets **ten** programs on the first page. *Begin with three* (01, 19, 08), then questions in everyday words:

| Order | Question | Program |
|---|---|---|
| 1 | Is this number a prime? | 08, 16 |
| 2 | How many primes are below N? | 19 |
| 3 | Is there no cheaper way from here to there? | 09 |
| 4 | Is this meal the cheapest that has all I need? | 24 |
| 5 | How many colours does this map need? | 21 |
| 6 | Is this expression never negative? | 25 |
| 7 | Do these two circuits always say the same? | 22 |
| 8 | Can all these conditions be met at once? | 23 |

The order goes from questions that everybody has met to those that need a new word. The other fifteen are on the second page, `ALL.md`, with these ten: 02 to 07 and 15, one thing of the language each; 10 to 14, 17, 18 and 20, for people who know the subject.

**Is 23 worth a place?** I had expected to let it wait. It reads the files of real solvers, and its page shows what 21 can't. So it goes in, last in the row, and it is the first to leave out.

Twenty-five is the end. PROPOSED: the next program takes the place of one.

## 7. Letters

k, l, u, v and others stood for different things in up to three deliveries. Questions have numbers now, programs their own. Nothing else has a name of its own.

## 8. What I had expected and what came

| Before ([01-BEFORE.md](01-BEFORE.md)) | Then |
|---|---|
| most work with the judge's lists | no: lists of fingerprints merge by themselves. Three files clashed |
| `a-two-editions` won't fit main | it fitted. What didn't was the check of the pages: main got a page on the run sheet |
| two files or lemmas of one name | one: `stands_iff`, a helper in the audit, made by two sessions |
| 35 minutes for the proofs | see [REPORT.md](REPORT.md) |
| edition 4 in main means frozen | not when I began: its `FREEZE.md` came three hours later, in `24500252`, and the list goes on there unchanged |
