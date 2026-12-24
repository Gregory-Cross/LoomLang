# What I would want of each, before opening them

Written before I opened a file of 0641, 0644, 0646 or 0647. I had seen their file names and commit lines ("Canonical fractions: ten exact source proofs, 249 exact runs; deferred sum cheaper"), main, and the README files of `reference/lean/E3-shelf` and program 13. All of it is PROPOSED.

## A. Fractions

**Value.** A fraction is written ⟨p, q⟩, p a signed number of the library and q a natural. *Canonical*: q ≥ 1, gcd(|p|, q) = 1, p itself in the one form the library allows (0 has one sign), and so 0 is ⟨0, 1⟩ only.

A1. *One form.* Two canonical values that mean the same rational number are the same value; each rational number has one. Without both halves "equal" can't be tested by comparing values.

A2. *Operations.* For each operation f and **every** pair of canonical values: a call returns; the value is canonical; it means f of the two rationals. The program is the text that a user has, by name and by whole content. The meaning goes into Lean's `Rat` or into cross products of whole numbers, with q > 0 stated.

A3. *Divide.* Divisor 0: a named answer that isn't a fraction (none, or a case). It has to be different from a wrong input's answer, or the text has to say that it isn't.

A4. *Making one from two whole numbers.* All p and q, also q = 0 and q < 0. q = 0 gives the named answer.

A5. *Whole part and rest.* p/q = w + r with 0 ≤ r < 1: floor, not truncation; for −7/2 that is −4 and 1/2.

A6. *Comparison.* Less, equal, greater in the order of the rationals, in the library's order of ordinals 0, 1, 2.

A7. *Price.* An exact price for each call, as a function of the values and independent of the caller, with "an allowance suffices exactly if it covers it". It should say how it grows. A formula that runs the recursion again is a price but gives no feeling for it.

**Where a statement can be true and mislead.**

1. It assumes canonical inputs and the page doesn't say so: a user writes 2/4 by hand and gets a wrong or unreduced answer without a warning. I shall try 2/4, 0/5, −0, 1/0 as inputs of every operation.
2. It holds for the entry of a demonstration program and not for a caller that copies the definitions, since names, positions or pool entries differ.
3. "If a run returns v" without "it returns": true of a program that never ends.
4. "Means the same rational" with a meaning function where x/0 = 0 (as in Lean's `Rat`): then 1/0 "is" 0 and a theorem without q > 0 looks fine.
5. The gcd takes subtractions one at a time: right, and useless for 1/1000000. The number of steps should be of the order of the number of digits.
6. The numbers in Lean are pairs or lists that are translated into values by a function which is itself wrong; the program in Lean is a copy that differs from the JSON.
7. The price is for a call but leaves out the reading of arguments or the entry; or it is an upper bound and is called exact.
8. Uniqueness is proved of the results of one function and not of the definition of "canonical".

## B. An allowance for program 13

**B1.** For every n, G, d, witness, lower of the form that the page of program 13 describes: with N a function of the *question and certificate* that is computed without running the program, a run with an allowance W ≥ N.W and C ≥ N.C ends in a value, never in "work ran out" or "construction ran out". The formula in the theorem is the formula that the command line uses.

**B2.** What is assumed of the input should be a shape that a small program can test, and that `examples/run.py` does test, not that the certificate is right. A wrong certificate must also come to an end within the allowance: then "ran out" says nothing about the claim, and "truth.0" does.

**B3. The common file.** For a program P and a table of bounds, one for each definition: if each definition's body, with calls priced by the table, costs at most the table's entry, then every run from the entry costs at most the entry's bound. For recursion it needs a measure that falls. What has to be *proved* of a program and must not be assumed: that the recursion ends; that the values met at each site are no larger than the sizes used; that the bounds of the definitions called hold.

**Where a statement can be true and mislead.**

1. "Suffices whenever the program returns at some price": then the end of the recursion was assumed.
2. It assumes widths ("all numbers in the run have at most b digits") as a premise on the run, not on the input.
3. It covers only accepted certificates: a user with a wrong one gets "ran out" and doesn't know why.
4. It bounds the work and leaves out the construction.
5. The bound is so large that it can't be entered or says nothing: I would call more than 10 times the price on a real certificate poor, and shall look for the worst ratio.
6. The proof is of a formula in Lean, and the command computes another one in Python.
7. The word "turns a program's text into a bound" promises any program. I expect that the reader does straight code and that loops need a proof by hand. Then the sentence must say so.
8. Nonsense of the right form: numbers with thousands of digits in the certificate, rows too long or too short, tuples nested where a number is expected. "Right form" has to be a definition that I can test.

**How I'll check.** The programs: from JSON to Lean's `Program` by a translator of my own, compared by the kernel. The prices: the reference evaluator built here. Faults: a price, a missing case, a bound one too small, another program under the same name. Pass is: each planted fault stops the build or the check, for the reason it was planted for.
