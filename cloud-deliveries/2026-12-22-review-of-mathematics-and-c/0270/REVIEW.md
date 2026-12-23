# 0270 · Linear systems with certificates: review

Written 2026-12-23T04:41:05Z. INFERENCE unless marked.

## Verdict: PASS WITH NITS

The mathematics is right, the numbers are right, and the program runs on the reference evaluator exactly as the paper model says. I found no accepted malformed or wrong input. The corrections below are to the text and the test panel, not to the program.

## Use

- Both start documents can be used now as E3 starts for the reference evaluator, with their recorded prices.
- The checker can be used to check a certificate for a small system with short coefficients.
- Not covered: the native build, an installed checker, or any system above 6x6.

## What to correct first

1. **The answer does not say which alternative holds.** Place: section 2, "accepts only truth.1(empty)", and section 6. Both starts answer truth.1, one for a solvable system and one for an unsolvable one. The smallest misleading input is (1, 0, ((),), (1), certificate.1((1))), the equation 0 = 1. It returns truth.1 at (1030, 67). A reader may take that as "solvable".
   Smallest repair: one sentence saying "truth.1 means the certificate is valid; its case number, in the input, says which alternative it proves; solvable means over Q". PROPOSED for a later version: return the alternative itself. That changes the program and every price, so it is not a small repair.
2. **The known results are not named.** Place: sections 1 and 5. The report claims no novelty, but nothing tells the reader that these are textbook facts. Repair: name the Fredholm alternative (Kronecker-Capelli in rank form), Cramer's rule, and certifying algorithms, and say that nothing in sections 1 and 5 is new. See Q1 on what I could verify.
3. **The cost grows with the value of the smaller factor, not its length.** Place: section 4. It appears only as L = 2^min(a,k) - 1. Repair: say it in words, beside the capacity table. One product of two 8-bit numbers already costs (49193, 6273) for the whole run, against (3389, 301) for 4 bits.
4. **All 50 false certificates are 1x1 systems.** Place: section 6, FALSE.jsonl. A checker that ignored every row after the first would refuse all 50 too. My larger controls (Q2) close the gap for this program. Repair: add false certificates with the fault in a late row and a late column.
5. **"Not run" is out of date.** Place: header, UNSURE, "What is missing". Admission and execution on the reference evaluator are now done (Q3). The other missing items stand.
6. Small. Section 1, "then undo the invertible row operations": nothing has to be undone, since row operations keep the solution set. Section 4: the bound is about 21 times the real work at best on the panel; say it is loose. Broken formula marks ("qquad", ",;") should be cleaned.

## Q1 · The mathematics

- Alternative: correct, also for m = 0 and n = 0. For m = 0 there is always a solution. For n = 0 there is one exactly when b = 0.
- Number bound s! M^s: correct. Every number in the constructed certificates is a minor of size s of [A|b]. The bound grows with s, so min(m, n) may stand for an unknown rank. Checked by own fraction-free determinants (minors.py): all systems of ten small shapes, 3000 random ones up to 5x5, and the 606 of the packet, with 0 faults. The bound is reached often in small ranks. The planted wrong sign was caught.
- Hadamard's s^(s/2) M^s is sharper and held everywhere. It lifts the table a little: 59 to 65 for a = 2, 43 to 46 for a = 4, no change for a = 8 and 16 (E3 arm). Not a fault.
- The author's elimination does not promise certificates within the bound, and the report says so.
- Price rows: they agree with E3-b (SOURCE, EDITION.md table). P(B) equals the largest price found by enumerating all widths for B = 1 to 80. The plant P(B) - 1 failed.
- Width B: each lane has at most t products, the cross sum at most t+1. Correct, with two bits to spare.
- F_d: I derived each cap by hand before opening the program. All hold. All but natok and positive are reached exactly somewhere on the panel, so these caps cannot be lowered in general.
- e_d: my own walk of the program tree gives the same 18 numbers.
- Capacity table: all 16 rows recomputed, and the bound grows strictly for sizes 1 to 300. So "largest size certified by this inequality" is right.
- Literature: the pages I tried to fetch were blocked by this session's network, so I verified no source text. Search summaries, not the sources, report that Lehigh course notes state exactly this alternative, and that Mulders and Storjohann, "Certified Dense Linear System Solving", certify "no solution" by q with qA = 0 and qb nonzero. Check both before citing. I could not confirm a place in Schrijver's book.
- Is the missing citation a fault? For a referee yes, a small one: no false claim is made, but the reader is left to guess.

## Q2 · The numbers

panel.py rebuilt every input and ran it on the evaluator itself, which is a stronger test than a second model.
- 606 of 606 systems: truth.1, with W, C, events, activations and recorded bound equal in every record. The equations were checked directly.
- 50 of 50 false certificates and 14 of 14 shapes: same result and price as recorded, none accepted.
- The proposed Mul arm: its W and C were rebuilt from the real records by exchanging the price of mul and mulLoop for one Mul row. Equal on all 606. The Mul row itself was not run, since E3 has none.
- Largest system: id 41, 5x6, (36043, 3598), 4285 events, 15 MB of records.
- False certificates run for real on larger systems: 359 panel systems with one entry off by one (the 20 dearest and every sixth). 245 became false and were refused; 114 stayed true and were accepted.
- Plant: W off by one in a record was noticed.

## Q3 · The start documents

starts.py and edges.py, both observers. Events and accounts are equal to the author's two traces, event by event. A changed debit in the trace was noticed.

| Start | exact | W-1 | C-1 | both |
|---|---|---|---|---|
| Solution (1502, 101), 360 events | truth.1 | work, at the last event | construction, one event earlier | construction |
| Contradiction (2433, 157), 569 events | truth.1 | work, at the last event | construction, one event earlier | construction |
| Dearest solvable, id 41 | truth.1 | work | construction | construction |
| Dearest unsolvable, id 404 (20336, 1755) | truth.1 | work | construction | construction |

A missing W or C gives a pre-entry report.

## Q4 · What truth.1 proves

It proves that the admitted value is well formed and that its certificate satisfies its equations. Left to the reader:
- that A and b in the pool are the system meant;
- which alternative holds, from the certificate's case number;
- that "solvable" is over Q: 2x = 1 is accepted with d = 2.

truth.0 and none say only that this input is not a valid certificate. They say nothing about the system. A cut says nothing at all.

**It checks its whole input.** Proof from the program text:
1. The only written truth.1 values are literals in natok, positive, eqn, neqn, vecScan, rows, solveRows and zeros. The only written case is signed.0(d). No definition returns part of the input as its answer to check. So truth.1 comes only through these literals.
2. An analysis on a value of another choice, or not a case, gives none, and none opens no truth.1 arm. Compare gives an order case only on two naturals.
3. check passes only if the input has length 5, m and n are naturals, and A has length m. length gives a natural only on a tuple.
4. rows passes only if vecok passes on every row; vecok asks length n and signedok at each place. The same holds for b.
5. signedok passes only signed.0 of a natural or signed.1 of a positive natural. So negative zero is refused.
6. witness passes only a certificate case: a pair with d > 0 and a vector of length n, or a vector of length m. Then the equations are tested. QED

Case numbers beyond the declared count never reach the program: admission refuses them (edges.py).

**Search** (accept.py) against my own strict reading: 8012 single changes of 8 accepted inputs, 8240 double changes of the empty system out of 147035 (CAPPED by time, random order), all 500 systems of size 1x1 with entries -2 to 2, and 995 random small ones. 0 disagreements. The changes include extra and missing fields, wrong tags, values of option, order, truth and of user choices, negative zero, and numbers of 70 and 200 bits. Three planted programs (negative zero allowed, length 5 not tested, d = 0 allowed) were each caught.

The smallest accepted input I know is the empty system (0, 0, (), (), certificate.0((1, ()))), at (451, 34). It is correct and says nothing.

Refusing can be dear: with m = 0 and an empty contradiction, the run counts through all n columns. n = 100 costs (18242, 1513). A short input with a huge n therefore ends in a cut. This is not a wrong answer.

## Q5 · Fit as a first public example

The idea fits very well: finding is hard, checking is short, and both answers carry evidence. The text does not yet fit a newcomer.
- 18 definitions and 407 sites, given only as JSON with site names s000 and up. The readable notation sits inside a Python script. Show the 18 definitions in readable form first.
- 2x = 1 costs 360 events. Much of the program is signed numbers and counting multiplication. A version over the naturals with one fixed 2x2 system would be a gentler first page.
- Missing: a worked reading of one record, the sentence of correction 1, and the exact command to run.

## NOT RUN

Native build and compiler; the Mul arm as a program; systems above 6x6; the remaining 138795 double changes; triple changes; stops by schedule; fetching any literature source.

## Commands

EV is the evaluator, PK the packet folder.
- python3 -B starts.py EV PK
- python3 -B panel.py EV PK 0 230 (then 230 460, 460 670)
- python3 -B accept.py EV PK PART
- python3 -B edges.py EV PK
- python3 -B caps.py PK
- python3 -B minors.py PK

## Lessons and new ideas

- Lesson: a panel of false inputs must put the fault in late rows and columns, not only in 1x1 cases.
- Lesson: all 670 paper runs fit the real evaluator in about two minutes, so "paper only" results can be run at once.
- New idea (PROPOSED): a checker should return the statement it proved, not only yes.
