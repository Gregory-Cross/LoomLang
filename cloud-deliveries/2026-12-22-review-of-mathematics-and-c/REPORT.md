# Review of four results: three on mathematics, one on printed C

Written 2026-12-23T04:43:23Z.

| Result (commit) | Verdict | Usable now for |
|---|---|---|
| 0270, linear systems with certificates (6183fdb) | **PASS WITH NITS** | both start documents, the checker, and its prices on the reference evaluator |
| 0297, polyominoes by perimeter and cut cells (b2d3a60) | **RETURN** for the six start documents: each has `"grant":{}` and is refused before the first event. Mathematics, tables, certificates and prices hold | the tables n=1..9, the proofs, the certificate lists, the prices n=1..6 |
| 0298, permutations with inv = maj by cycle type (14b6b4e) | **PASS WITH NITS**. One sentence is false | the tables n=1..9, PROGRAM.json, the prices n=1..5 |
| 0223, what the printed C means (a0a94d6) | **PASS WITH NITS** as the partial desk study it calls itself, at its own commit 1ed6404. **Not** a description of the C printed for edition 3 at the base commit | rules for programs of edition 2 without choices; its 20 texts as test data |

**Best candidate for a first public example: 0270.** What it lacks is in the last section.

These verdicts cover only the bytes of the named commits. They are no adoption, no freeze and no conformance claim.

## What is still open

1. **An empty grant: the pages invite a fault.** SOURCE: EDITION.md:11 (E3-a) asks for "a required grant object containing any subset of W and C". PROGRAM-INPUT.md:31 says "An absent member is an absent limit, not zero". PROGRAM-INPUT.md:60 and the evaluator refuse an absent required grant. SOURCE (run): `{}`, W alone and C alone are all refused with `missing-required-grant`. 0297 followed the first two sentences. We pick no winner. For the owner: is an absent axis no limit, or a refusal? The page should then say so in one place.
2. **The conjecture of 0298 is settled here, pending an outside reader.** INFERENCE, computer-assisted: every partition of n >= 1 is the cycle type of a permutation with inv = maj. The proof is in 0298/REVIEW.md. I checked each step by hand and wrote a second program for its finite part. Both were made in this review, so a reader from outside is still needed. Whether it is new is not known.
3. **The literature was not read at the source.** arXiv, OEIS and several publishers' pages were blocked in this session. The readers had search extracts only. No quotation is checked word for word. NOT RUN.
4. **The compiler still refuses rules** ("rules not supported yet"), so there is no printed C for them to judge.
5. NOT RUN anywhere: the Windows build with the pinned compiler, a compiled image of the three mathematical programs, the authors' scripts (read only).

## How this was done

One reader for each result, apart from the others. Each wrote EXPECTED.md from the author's REPORT.md, before opening the author's scripts and tables. I read all four reports and reviews, and ran the decisive claims again with my own programs (`main-reader/`). The evaluator is the Linux build described in `main-reader/README.md`; all 904 bound runs agree.

What I ran myself:
- Starts of 0270 (both), 0297 (n=2) and 0298 (n=0, 3, 4): the exact price returns. For all of these but 0298 with n=0 and n=4, one work less stops on work and one construction less stops on construction. The empty grant is refused (`grants.log`, `grants-0298.log`).
- The joint table of 0297 by a second method, n=1..11: equal to the reader's table, also at the new sizes 10 and 11 (`grow_joint.log`; plant seen).
- The finite check of the theorem in 0298 by a second program: 28,085 measured layers, 0 wrong, the same core of 19 and 32 states, 30 sets, none open (`theorem_second.log`; plant seen).
- All 14 runs of printed C whose records differ from the reference: each first differs at the native stop "stack guard", the known limit of 64 open calls (`differs.log`). The reader had looked at 4 of these starts.

## 0270: linear systems with certificates

**Mathematics.** Right, also for m=0 and n=0. The bound s! M^s, the price bound, all activation caps and all 16 rows of the capacity table were derived or computed again. The report calls nothing new, but it does not say that sections 1 and 5 are textbook facts.

**Numbers.** All 606 systems, 50 false certificates and 14 malformed inputs ran on the evaluator: no difference in result, work, construction or events wherever they are recorded.

| Start | W, C | events | W-1 | C-1 | both |
|---|---|---:|---|---|---|
| 2x = 1, solution | 1502, 101 | 360 | stops on work | stops on construction | stops on construction |
| x = 0, x = 1, contradiction | 2433, 157 | 569 | stops on work | stops on construction | stops on construction |

**What the answer proves.** `truth.1` proves that the input is well formed and that its certificate satisfies its equations. **It checks its whole input.** The reader proved this from the program text. A search of about 17,700 changed or small inputs found no wrong one that is accepted; the double changes were capped at 8,240 of 147,035. Left to the reader:
- that A and b are the system meant;
- *which* alternative holds. Solvable and unsolvable systems both answer `truth.1`; the case number of the certificate in the input tells them apart. Smallest misleading case: 0 = 1 without unknowns is accepted;
- that "solvable" means over the rationals.

`truth.0` and none say nothing about the system. A cut says nothing at all.

**Correct first:** say what `truth.1` means, in one sentence; name the known theorems; say in words that cost grows with the *value* of the smaller factor (4-bit factors 3,389 work, 8-bit factors 49,193); add false certificates with the fault in a late row, since all 50 are 1x1.

## 0297: polyominoes by edge perimeter and cut cells

**The fault.** `grant` in start-1.json to start-6.json, and the sentences "grant {} (absent axis limits)" in section 4 and "current starts deliberately use unrestricted axes" in section 6. *Smallest repair:* write the prices of section 6 as the grants, correct the two sentences, renew the hashes. This repair was tested.

**Mathematics.** No false step. The domain 1..14 is safe but not sharp: the encoding is right up to n=64.

**Numbers.** Equal in every bin for n=1..9; all 13,702 certificates are right. New here: the joint tables for n=10 and n=11.

With the exact price as grant, the starts give the report's table, price and event count:

| n | W | C | events | record |
|--:|--:|--:|--:|--:|
| 1 | 1,681 | 163 | 260 | 1.1 MB |
| 2 | 16,482 | 1,394 | 2,373 | 12.8 MB |
| 3 | 124,540 | 9,686 | 16,827 | 93 MB |
| 4 | 759,904 | 56,011 | 99,680 | 566 MB |
| 5 | 4,296,625 | 304,611 | 553,580 | 3.2 GB |
| 6 | 23,212,037 | 1,594,927 | 2,956,567 | 17.4 GB |

One below stops on the named axis for n=1..4. NOT RUN: one below for n=5 and 6; the linked observer for n=6. The peak of eight open calls holds.

**What the answer proves.** Only that this program gave this histogram. That no shape is missing comes from the proof of the generator, or from the listed shapes and a published total. **It does not check its input:**
- n=0 never answers; it runs until the allowance ends.
- A tuple or a case is accepted and answered with `option.0(⟨⟩)`, which is not a table.
- The smallest natural for which the score is wrong is n=65. There a row of 65 cells scores (130,0) instead of (132,63). No one can run that size.

**Correct also:** the split by perimeter alone has prior tables, which the report does not name. Search extracts point to OEIS A342243 and A008855; open both before citing them. The forecast "n=12 within a day" assumes 1 microsecond per event; the evaluator took about 193.

## 0298: permutations with inv = maj, by cycle type

**Mathematics.** The cuts, the rank method, the recurrence and the separating examples are right. **False:** "no simple direct-sum argument extends those subfamilies" (section 5). With D = inv - maj, putting t after s gives D(s) + D(t) - |s| des(t). So D(s) = 0 and D(t) = |s| des(t) suffice. Smallest example: 1 0 5 2 3 4 has cycle type (2,4) and inv = maj = 4.

**Numbers.** All 96 counts for n=1..9 agree with a program that builds permutations from their cycles. New here: n=10, 11 and 12 have 223,440, 2,100,964 and 21,888,712 matches, and no cycle type is empty.

There were no finished start documents. The report's contract is enough to build them, together with one start of edition 3 for the names in `context`.

| n | W | C | events | record |
|--:|--:|--:|--:|--:|
| 1 | 970 | 84 | 262 | 0.8 MB |
| 2 | 3,196 | 280 | 863 | 2.8 MB |
| 3 | 10,750 | 939 | 2,847 | 9.2 MB |
| 4 | 41,862 | 3,687 | 10,759 | 36 MB |
| 5 | 192,563 | 16,972 | 47,098 | 162 MB |

Both observers, all five sizes: the exact price returns the right table; one below stops on the named axis.

**What the answer proves.** Only that this program gave this table. The full record shows each accepted permutation, so a reader can check "at least" from it. "At most" needs the proof of the program. **It does not check its input:** n=0 is right (190, 18), but the empty tuple, the smallest wrong input, is accepted and answered `option.0(⟨⟩)`. No false table was found.

**Correct first:** the false sentence; the input condition in the contract; the day estimate (at the measured 7,300 events a second a day reaches n=9, not 11).

## 0223: what the printed C means

**At its own commit the rules hold.** The 20 texts written by hand are byte for byte what the real printer prints, at its commit and at the base. The author could not know this. Of 48 citations tested, one is wrong: C638-736 is `form` and `storage`, and places are allocated in C206-310.

**At the base commit these constructs have no rule:**
- choices: `int b;`, `a1_enter`, `b=a1_select(..); if(b<0) goto stop;`, the chain `if(b==0) { .. } else if(b==k) {`, the tables `arms_i`, `choices`, `declared`, `spoiled`, and the unit that only reports;
- shared operands: the table `first`. One site can now have two rows;
- stops: nothing new is printed. The offer carries the stop, so the rule must say what each helper sends before it returns false;
- node rows have 19 columns for edition 3, not 16. `a1_bind` now sends a record line first and can fail there.

**Its reader** accepts no whole real unit: line 1, `#define`, stops it. INFERENCE from reading it, tested by a transcription of its line forms. Alone it takes wrong texts, for example `a1_step(r,&f,7)` in a table of two nodes. Only the comparison with a plan from the source would see that.

**Undefined behaviour.** None found that a printed program can reach. The order inside initializers is open in the standard, but every printed initializer only reads. gcc and clang are silent on all 443 distinct units of the repository. 2,394 runs on Linux with address and undefined-behaviour sanitizers gave no message:

| Compared with the evaluator | runs |
|---|---:|
| same bytes | 2,226 |
| both refuse | 138 |
| native limit of 64 open calls | 14 |
| only the evaluator refuses (MR-schedule: "no priced event at d0.n0") | 4 |
| no offer can be made | 12 |

Two *minimum limits* of the standard can be passed: a name over 4,095 characters, and more than 127 nested blocks (128 or more branches). gcc takes both; clang stops at 256 levels. The clause numbers are from memory; the standard was not fetched.

**Correct first:** say in the title or first line that it covers edition 2 without choices; add the forms above; add four checks to the reader (the node exists and belongs to the function, each cell lies below the frame's size, one `body:`, lines are cut only at "\n").

## Which one first?

**0270.** Its answer needs the least trust: the reader checks a short program that checks an equation, and no list has to be complete. It is the only one of the three that checks its input. The two others answer with a count, and a count needs a proof that nothing is missing.

What is missing for it (PROPOSED):
1. The program in readable form. Today its 18 definitions are 407 numbered sites in JSON; the readable notation stands only inside a Python script.
2. One sentence on what `truth.1` means, and which alternative was proved. Better, in a next version: return the alternative. This changes every price.
3. A smaller first page. 2x = 1 takes 360 events, most of them for signs and for multiplication by counting.
4. One record read line by line, the exact command, and what the run looks like with one unit of work less.
5. The names of the known theorems, checked at their sources.

Second: 0298 with n=4, whose ten permutations can be checked by hand. It needs a finished start document first. If the theorem survives an outside reader, its finite check could be a still better example: a small certificate for a statement about all n.

## Folders

`0223/`, `0270/`, `0297/`, `0298/`: EXPECTED.md, REVIEW.md, scripts and logs of each reader. `main-reader/`: my own checks.

Lessons: run a start document once at its smallest size before delivering it (0.1 seconds would have shown the refused grant); and plant a fault in a finite check to see which premise it does *not* test, as the check of the theorem still says "complete" when one of its laws is wrong.

New ideas: let a program return the statement that it proved, not only "true"; let a count come with its list of cases and its tree of cuts, so that a small reader can check "at most" too; and run all bound starts of the printed C on Linux under sanitizers after each compiler patch, which takes about five minutes.
