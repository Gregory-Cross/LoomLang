# 0237 · Expected answers, written before the report's arguments were read

Read so far: the title and headline of REPORT.md, the 22 start documents of PAPER-STARTS.json (documents only, printed without predictions), and the pages. Not read: predictions, RECORDS.json, contrasts, model.

## What the pages fix (SOURCE; E3 = compiler/m2/editions/E3/EDITION.md, PI = reference/ocaml/PROGRAM-INPUT.md)

- X1 Selection by resolved choice and number, branch by zero-based written position, not by ordinal: E3:67, PI:130, ANALYSIS.md:12.
- X2 Number without a branch runs else, environment unchanged: E3:67, ANALYSIS.md:13. Subject outside the choice (natural, tuple, other choice): bare none, no else, no charge: E3:67, E3:29, PI:130, ANALYSIS.md:14.
- X3 Analysis, let, rule selection, unmatched end: no event, no price: E3:29, E3:38, E3:41-42.
- X4 Prices: entry, literal, local, call 1/0 (E3:46, 39, 40, 26); tuple s+j+1 / j+1 (E3:47); case h+2 / 2 (E3:27); h is the width of a natural, one for a tuple or case (E3:19).
- X5 Quote refused when either axis falls short, work first; failure pays nothing: E3:51. A subject cut chooses nothing and writes one subject-cut per pending analysis, inside out: ANALYSIS.md:11, PI:143.
- X6 Heads in written order, whole vector, restart from rule zero each activation, empty child list wants the empty tuple, tentative substitution discarded: E3:69, PI:147, MATCH.md:11-13.
- X7 Ruled call pays one before heads are tried; refused quote: selection unreached: E3:69, PI:147.
- X8 Failure: nearest failing definition, whole argument vector in parameter order, held []; enclosing later fields and quotes skipped: E3:69, UNMATCHED.md:7-11, 17-19.
- X9 Self call in whole-result position replaces the activation and keeps depth; an ordinary call raises depth: E3:71. A jump is still a paid call (E3:26, 71).
- X10 Bare none as argument: accepted, quote keeps paid_event and origin: E3:65, PI:132.
- X11 Linked sample: selected Commit's debit and the pair right after it; if it never commits zero and the final pair: E3:116, LINKED-EXACT.md:5-6. Ordinary has no sample.

## The 22 starts by hand

One line for each: number | end | paid [W,C] | selected debit, available | priced events in order. An event without a pair costs [1,0]. `x` marks a refused quote with its request.

```
1 | result 7 | 3,0 | 1,0 31,8 | main.entry main.s1 main.s3
2 | result 7 | 3,0 | 1,0 29,8 | main.entry main.s1 main.s3
3 | result 9 | 3,0 | 1,0 31,8 | main.entry main.s1 main.s3
4 | result option.0(⟨⟩) | 2,0 | 1,0 31,8 | main.entry main.s1
5 | result option.0(⟨⟩) | 2,0 | 1,0 31,8 | main.entry main.s1
6 | result option.0(⟨⟩) | 2,0 | 1,0 31,8 | main.entry main.s1
7 | result ⟨b.0(7), 7⟩ | 12,3 | 1,0 31,8 | main.entry main.s1 main.s3 main.s5 main.s6 main.s4:7,3
8 | stop work | 2,0 | 1,0 1,0 | main.entry main.s2 x:main.s1:5,2
9 | result option.0(⟨⟩) | 4,0 | 1,0 31,8 | main.entry main.s2 main.s0 id.s0
10 | result 7 | 4,0 | 1,0 31,8 | main.entry main.s1 main.s0 f.s0
11 | result 7 | 5,0 | 1,0 31,8 | main.entry main.s1 main.s2 main.s0 f.s1
12 | result 7 | 4,0 | 1,0 31,8 | main.entry main.s1 main.s0 f.s1
13 | result 7 | 4,0 | 1,0 31,8 | main.entry main.s1 main.s0 f.s0
14 | result 9 | 4,0 | 1,0 31,8 | main.entry main.s1 main.s0 f.s1
15 | failure f [b.0(7), 9] | 4,0 | 1,0 31,8 | main.entry main.s2 main.s3 main.s1
16 | stop work | 3,0 | 1,0 2,8 | main.entry main.s1 main.s2 x:main.s0:1,0
17 | result 7 | 11,0 | 1,0 31,8 | main.entry main.s1 main.s0 f.s1 f.s3 f.s2 f.s1 f.s3 f.s2 f.s1 f.s4
18 | result 7 | 10,0 | 1,0 31,8 | main.entry main.s1 main.s0 f.s1 f.s3 f.s2 f.s1 f.s3 f.s2 f.s4
19 | result ⟨⟨7⟩⟩ | 19,4 | 1,0 31,8 | main.entry main.s1 main.s0 f.s1 f.s4 f.s3 f.s1 f.s4 f.s3 f.s1 f.s5 f.s2:5,2 f.s2:3,2
20 | failure f [b.0(7)] | 5,0 | 1,0 31,8 | main.entry main.s1 main.s0 f.s1 f.s0
21 | result 7 | 11,0 | 1,0 31,8 | main.entry main.s2 main.s1 f.s1 f.s3 f.s5 f.s4 f.s1 f.s6 main.s0 g.s0
22 | result ⟨7, 9⟩ | 22,3 | 1,0 31,8 | main.entry main.s1 main.s2 main.s0 f.s1 f.s2 f.s0 f.s1 f.s2 f.s0 f.s4 f.s5 f.s3:10,3
```

Structural steps I expect: one enter and one select per finished analysis (17: 3 of each; 19: 3 of each; 21: 2; 7: 2); 8 has enter and subject-cut and no select; let-extension 2 in 18 and 1 in 21; one rule selection per paid ruled call (18: 3, 20: 2, 22: 3), one unreached at the refused call of 16. Start 9 keeps the structural origin main.s1 of the bare none at the call's quote.

## What I expect of the panel as a test (INFERENCE, before looking)

- P1 The panel's grants cut inside every program, so some start should meet every refused event kind.
- P2 Linked selection is `main.entry` in 21 of 22 starts, so the linked observer learns nothing about the total price in them: a fault in a later price is seen only in a private record or at a tight grant. I expect wrong-price plants to escape the public answers of the 22.
- P3 Likely gaps: capacity faults, a wrong price of analysis (one charged unit) under a loose grant, else after an outside *tuple holding a case*, the nesting of cuts (two pending analyses), a tentative binding used from a rejected head when names coincide, simultaneous replacement (swap) at a jump, and work-before-construction order.

## Appended after the first run (the text above is unchanged)

- The evaluator prints fields with a bare comma, `⟨7,9⟩`; I wrote `⟨7, 9⟩` for reading. My check compares after removing that space. Every other hand answer held as written.
