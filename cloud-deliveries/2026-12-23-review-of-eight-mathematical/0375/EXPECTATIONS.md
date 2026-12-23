# 0375: what I expect, before opening ANSWERS.md, answers.py and starts/

Written 2026-12-23T12:08:37Z. I had read the brief, the five newcomer pages and EXERCISES.md, nothing else of the author's.

## Must be checked

1. Every price, by the sheet's formula and by a run. Mine for exercise 1: 1 + 1 + 1 + (2 + 2 + 9 + 16) = 32 work, 3 construction.
2. Exercise 5: the last request, both deficits, the paid pair (3, 0), and which axis is named when both fall short.
3. Exercise 9: the bound for all b, not only b = 3. The p term jumps when a + b + 2 crosses a power of two; the compare pays 2m more only at equal widths; the construction of the last sum needs b + 2 bits. A grant for b = 3 must cover all 64 pairs.
4. Every "for every input" sentence on all inputs of a box, also on inputs that aren't of the promised shape: a number, a short or long tuple, a case, nested values. Expected gap: a checker that answers true on an input outside its promise, since n and q both none (option.0) may compare as none and not as equal, and since extra fields are not seen.
5. Totality: recursion on n − 1 that starts from a non-number may not end. compare of none gives none, and `case_of` on none gives none, so I expect none and not a loop.

## Where I expect a gap in the exercises

- Exercise 7: both wrong inputs, (6,2) and (7,3), have 2q < n. A program that says true for "n is at most 2q" passes every check. The same in exercise 8 with (6,1) and (7,2). This would be the most serious fault: the check of the exercise on certificates accepts a checker that accepts false claims.
- Exercise 6: only one option.1 input, so "return the literal 7" passes.
- Exercise 2: only one input above 6.
- Exercise 5 says "restore the ample allowances", but exercise 1 used exact ones.
- "Private event", "admitted", "continuation", "digit access": words that the pages don't teach.
- A direct evaluator command where the pages give a script; long links to a branch.
