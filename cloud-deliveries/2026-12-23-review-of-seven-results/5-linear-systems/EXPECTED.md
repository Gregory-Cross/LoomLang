# Expected, written after reading only FIRST-EXAMPLE.md

Written before opening the tool, the program, the proof, any log, AGENTS.md or the earlier review, and before running anything.

## What a visitor expects to be able to do

1. Follow the opening example by hand and see why (1,-2,1) settles it.
2. Obtain the files and the evaluator, on their own machine, from links on the page.
3. Run the opening example and see "accepted" somewhere that they can find.
4. Type in their own system and certificate, run it, and read accepted / not accepted.
5. Know what "not accepted" means, and what a run cut short means.
6. Know what they still have to trust.

First doubts, from the page alone:
- The evaluator is only pointed to ("must already exist"). If the linked tutorial does not say how to build it, item 3 fails.
- The page never says where in the output the answer stands, nor shows one line of a record.
- "Download this tutorial folder from its branch": GitHub has no button for a single folder.
- The page gives no way to find a certificate for the visitor's own system.
- "proof of that limitation", "linked-exact", "event", "observer", "debit", "entry event", "slot" are not defined.

## The correct mathematics

A is an m by n integer matrix, b an integer vector of length m.
- Solution certificate: z integer of length n, d a positive integer, Az = db. Then x = z/d solves Ax = b.
- Contradiction certificate: u integer of length m, uA = 0 and ub != 0. Then Ax = b has no solution over any field of characteristic 0.
- Exactly one kind exists for each system: if b lies in the column space over Q, clear denominators; otherwise some rational row vector kills the column space and not b (finite-dimensional duality), again clear denominators. Both together give 0 = uAx d = d ub, false.
- Opening example: determinant 0, rows r1 - 2 r2 + r3 = 0, right side 1 - 2 + 2 = 1. With (1,-2,2) the left sum is (7,8,9).
- x+y=1, x-2y=0: x=2/3, y=1/3.

Special cases:
- m=0: every x is a solution, so (0,...,0),d=1 is a certificate; no contradiction certificate exists. The number of columns cannot be read from an empty list of rows.
- n=0: A x = 0, solvable exactly when b=0; the solution certificate is the empty vector with d=1; the contradiction certificate is any u with ub != 0.
- d=0 must be refused: z=0,d=0 satisfies Az=db for every system. This is the most dangerous case.
- d<0 satisfies the equation but is outside the stated form; refusing it loses nothing.
- u=0 is never a contradiction certificate, since then ub=0.
- Wrong length of z or u must be refused and not cut short or padded.

## The specification I test the checker against

accept "solution"      iff shapes agree, d>0, Az=db
accept "contradiction" iff shapes agree, uA=0, ub!=0
otherwise not accepted. No accepted answer may be false for the system in the start.

## Faults I will plant

- in my oracle: d=0 allowed; ub!=0 dropped; one column of uA skipped. The comparison must then report disagreement.
- in my own start builder: one coefficient changed. The comparison of starts must then report it.
- in the checker, only if it differs from the earlier reviewed program: each guard removed.
- in the test of the page: a wrong certificate with the page's own commands must not give an accepting answer.
