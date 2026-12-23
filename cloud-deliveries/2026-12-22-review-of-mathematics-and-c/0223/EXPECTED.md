# 0223: what I expect, written before opening anything but REPORT.md

Written 2026-12-23T04:17:13Z (from the clock). Read so far: the brief and REPORT.md only.

## What I will check, and what I expect
1. The author never read a real printed unit. I expect the reader to refuse whole real units (headers, includes,
   stop skeleton, digest tables, root wrapper), so 20/20 shows only that two hand models by one author agree.
   Control: print real units from a scratch copy; test the reader's line patterns, read from its text, by my own short check.
2. The meaning table says "one rule per form", but its rows are runtime helpers, not C forms. I expect no rule for:
   block scope of a jump target, reinitialisation of a declared object that a jump passes again, compound literals,
   the ternary operator, address and dereference, casts, conversions of bool to status, preprocessor lines.
3. At the base commit choices, analyses, branch jumps, shared operands and chosen stops exist. I expect the report's
   sentence "E3 is refused" to be out of date, and new words (choice row, tag test, branch goto) to have no rule.
4. "The pass-list initializers read immutable values, so their order is immaterial": C11 6.7.9p23 says the evaluations
   in an initializer list are indeterminately sequenced. The claim is right only if the expressions have no effects.
   If a printed initializer calls a function with effects, the claim is wrong. I will look at every initializer.
5. Descending unsigned loop `for (i = n; i-- > 0;)`: my derivation: the test compares the old value; it runs n-1..0;
   the last test makes i wrap to the maximum (C11 6.2.5p9: defined, no overflow), and i is not used after. Right,
   if the loop variable is unsigned; if n = 0 the body never runs.
6. `goto body` backwards: C11 6.8.6.1p1 forbids only a jump INTO the scope of a variably modified object. A backward
   jump past an ordinary declaration in the same block does not end the object's lifetime (6.2.4p5-6); passing the
   declaration again runs its initializer again, and without an initializer the value becomes indeterminate (6.2.4p6).
   So I must see whether the label stands before or after the cell declarations.
7. Zero places: `T a[0]` and `T a[n] = {}` are constraint violations in C11 (6.7.6.2p1; 6.7.9 syntax). I will look at a
   program with no local cells, no arguments, no literal, and an empty tuple.
8. Limits (C11 5.2.4.1): 127 nested blocks, 511 block identifiers, 4095 characters in a string literal after joining,
   4095 characters in a logical line, 1023 members, 31 significant characters of an external name. Long source names and
   deep programs can pass them. These are minimum limits of the standard, not of the compiler used.
9. Octal escapes: at most three digits are taken (6.4.4.4). A two-digit escape followed by a digit character changes
   the string. Three-digit escapes are safe; I expect three digits.
10. The missing-terminator refusals prove only that a line pattern has a `;`. I expect the reader to accept some wrong
    text: for instance a changed stop edge, a changed release order or a changed table field it stores but does not test.
11. Counts: 20 programs, 87 node rows, 410 actions. I expect them to be reproducible from the data by a recount.

## Pass criteria
A rule is RIGHT if it agrees with the C11 clause and with every real unit; INCOMPLETE if it omits a printed form or a
condition; WRONG if a real unit or a clause contradicts it; OUT OF DATE if it was right at 1ed6404 and is not at the base.
My tokenizer must be seen to fail on a planted unknown form, my line-number check on a planted wrong citation, my
recount on a removed row.
The verdict is about the result inside its stated bounds (a PARTIAL prototype); a declared omission is not itself a fault.
