# What I expect, before opening A and B

Written 2026-12-24T21:30:13Z. Until now I have read the card, the names of the two branches and their last commits, the third reader's list and report, last-form's report, and on main the sheet of edition 3 and the page of `E3-shelf`. No file of A or B is open. All of it is INFERENCE.

## The library for negative numbers (A)

**In whose program?** That is the whole question. A visitor copies some definitions into a program of their own. A theorem about the library's file, or about one program that contains it, says nothing about the visitor's. For the page to be true it must say:

1. *For every program P* in which the library's definitions stand, **wherever** they stand and whatever stands beside them. In the Lean text a call goes to a position, so the theorem needs either a map of positions or a program extended at its end, and the page must say which of the two a visitor has.
2. The choices that the library uses are declared alike in P (name and number of cases). A definition of the visitor's with one of the library's names is excluded, or refused by the evaluator.
3. For all arguments that stand for whole numbers. What *stands for* means must be a definition, and it must say what of zero: is there −0? If a number has two forms, "equal" must be proved for the number, not the form, and a program that compares forms by itself must be warned.
4. What comes out stands for a + b, a − b, a · b, the order: Lean's own `Int`, not a home-made one. And the result has the proper form again, so that calls can be nested.
5. With *whatever* arguments (not only literals): the theorem speaks of a call on values, and the arguments' own runs come before it.
6. Price: a formula, or only "some price"? If the page names prices, there must be a formula or a bound, or the page must say "measured". On values that are no numbers of the library: said or left out openly.
7. Division, if there is one: towards zero, down, or Euclid's? The remainder's sign. By zero.

**My mistakes there:** a theorem about the closed library alone; sub proved through add with a flipped −0; the order of two negatives turned round; the price for an example given as if for all; "any program" on the page while the theorem wants the definitions at the front, in the order of the file.

## The exercise on proving (A)

A reader who does what the page says, with the files that it names, must get to a proof that Lean accepts and that the page's own check accepts; and a wrong or unfinished one (`sorry`, a weaker statement, an axiom) must be refused. **My mistakes:** the solution needs a lemma that the page doesn't name; the check accepts a changed statement; the path works only in the author's folder.

## Two sentences on prices (A)

True for edition 3 and 4 both, or each named. Prices follow numbers of digits, not numbers. Mistake: "always" where a border case (0, equal lengths, none) differs.

## The allowance for program 21 (A)

`Colours/Allowance.lean`: for each graph with n points, m edges and k colours, *this* allowance is enough. To be useful: both allowances, work and construction; a bound that a visitor can work out before the run; a bound for "no" answers and for malformed certificates too, or the page says for which. It must not be only "there is an allowance". Mistakes: the bound holds for good colourings only; the size of the numbers (labels may be huge) left out; the price of entering, 1, left out; "enough" said for the run through `run.py`, whose largest allowance is smaller (needs h).

## A comparison taken away (A)

The page must not refer to it any more, and no other page, count or test either. The patch excludes or changes the third reader's **e** (two comparisons to copy). Mistake: with e = no there is nothing to take away and the patch falls.

## The theorems on renaming and extending (B)

**What may change:** names of definitions, of sites, of parameters, variables and pool entries, of the program's labels; the order of definitions, if positions are mapped with it; further definitions that aren't called. **What may not:** the form of the bodies, the values of the literals, the operations, the order of rules and of branches, the number of parameters, and which sites are *shared* (a child used twice). Choices: their names occur in the values, so a renamed choice changes the answer; it must then be the answer *with the choice renamed*, or it is forbidden. The built-in three can't be renamed at all.

**What must stay the same:** the answer; the price in work *and* construction; the ending (result, stop, failure) for every allowance; also under a schedule. A stop names a site: with new names the record differs, so "the same run" is true up to names only. If the theorem speaks of values that a run returns and not of stops, the page may not say "does the same".

**Extending:** new definitions at the end, new choices. A call that went nowhere before could now find something. Admission: an extended program can be *refused* although the old one entered (a bad new definition, a name twice, an input case not known before now let in). So "enters" must be a condition or an own statement.

**My mistakes there:** `Alike` defined so weakly that programs with other prices are alike (literals of the same digit count; get with another position), or so strongly that the visitor's program never meets it; alike only through the entry, not for all definitions called; a relation that forgets declared choices, the arity, the else branch or the number of rules; a map of positions that isn't one to one (harmless if bodies agree, but then say so). 'For use' may hide a condition that no visitor can check without Lean.

## The script that compiles (B)

It says SAME if a compiled run and the evaluator's agree. **A false SAME is the worst.** It could come from: comparing two files left from an earlier run; comparing one file with itself; both empty; a crash of both; a compile that failed and an old program that stayed; a comparison cut at a length; output of only the answer while the paid sums differ; stops for different reasons with the same exit number; the evaluator run with another input or allowance. I shall try each of these.

## The one list

The numbers most in danger: lists that every patch changes. These are the theorem list with its fingerprints, the number of files and of faults of `E4-shelf`, the count of `check_pages.py`, the shelf's catalogue and its digest in `run.py`, the plan's digests. Two deliveries made side by side both write "132 files", and both are wrong when joined.
