2026-12-23T10:45:02Z
# EXPECTED (written after PAGE.md, EXAMPLE-START, extract.py's five lines, REPORT's opening and HANDOFF; before TERMS, PRICE, integrate.py and all check scripts, and before looking at any definition of the library)
What must be true
- fromnat, neg, size, add, sub, cmp, mul, div, check and the 15 frac_ names compute the exact answers for all canonical inputs, any size; r of div has 0 <= r < |b|, so q = floor(a/b) for b > 0 and ceil(a/b) for b < 0.
- Every value that is not a canonical integer (natural, tuple, option case, zrow of a non-natural) gives option.0(empty) from the integer names, 0 from check; every non-canonical fraction (unreduced, denominator 0, 0/2, wrong arity, 3-tuple) gives qout.2 or, for frac_read, qout.1 on denominator 0.
- The closure copied by extract.py contains every reached definition, literal and declaration; order and repetition of names do not matter.
- Prices in TERMS/PRICE are met exactly, or are bounds that no run exceeds.
What I expect to be missed
- 3-tuples (n,d,extra): a guard by get alone lets them pass, as get ignores extra fields. A length test is needed.
- frac_checkadd/checkmul with c unreduced: the page asks only "well-kinded and positive"; the gcd certificate covers it.
- frac_harmeach/harmfinal on a zrow or a tuple: may return a number or an unmatched failure.
- refusal values passed on as inputs (option.0(empty) or qout.* into the next call): must refuse again.
- extract.py: names that do not exist; private names requested as public; a user's own graph with the same names (no tool does the merge, so a silent overwrite by dict.update is the user's risk); two pool labels with one value; undeclared choices.
- div with |b| > |a| and negative a; a = exact negative multiple of b; b = -1; ladder's start for unequal widths.
- both signs of zero denominators: frac_read((zrow.1(0),0)).
Price: work grows like width^2 for mul/div, with a constant of some thousands for fractions; gcd dominates frac_read. I expect stated prices to be for a few classes only.
RETURN if: a wrong value for allowed input; a wrong-shaped input to a public name answered by something that reads as a right answer although the page promises refusal; extraction that silently gives a different program; a stated price that a run contradicts.
