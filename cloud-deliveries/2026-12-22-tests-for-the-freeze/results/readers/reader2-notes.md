# Doubts, from the pages alone

All sentences are from EDITION.md unless another page is named. "Taken" is the reading behind answers.jsonl.

**d18, the only doubt that could easily change an answer.** "Count each branch number after its first occurrence, and each resolved range fault independently."
- A: the range fault counts at each written position, so 2 range faults + 1 duplicate = 3 grounds.
- B: the range fault belongs to the number, so a repeated number 2 gives 1 range fault + 1 duplicate = 2 grounds.
- Taken: A. "independently" and the extra `position` for this row favour it. The page nowhere says outright that a duplicate is range-checked again.

**d20.** "Reject admission_mode, rule_mode, guard_mode, reading, loop, divmod, guards, nullary calls and answer adapters." against "A program asking for a missing operation receives E3-d."
- A: document error. B: a located missing-operation-row report at d.x with operation divmod.
- Taken: A. The table's missing-operation-row line has loci only for analysis and rule-selection, and the prim form is "for add, sub and compare".

**d04, d05, d20.** "Use ordered declaration pairs for repeats." The documents write `"declarations":{}`.
- A: the object form remains legal (PROGRAM-INPUT: "an object from choice name to count, or a list of `[name, count]` pairs"). B: only the list is legal, which is a document error by itself.
- Taken: A. All three are document errors under both readings, so these documents can't separate them.

**d01.** "Check stored range independently of program agreement even under an erroneous outer case. No unrooted choice ground."
- A: an unrooted pool case of choice a/3, where the program declares a/2, is no ground. B: every pool case is checked against the declarations.
- Taken: A. The second sentence is terse: it can be read as a statement of fact, but "for each root path" later supports A.

**d08.** "Linked-exact counts a zero visit independently of the occurrence. An absent definition or site is unknown. ... A valid site need never be reached."
- A: a site in a rule body that no run can select is a valid selection, sampled as (0,0) with final availability. B: such a site is unknown because it isn't live.
- Taken: A.

**d13, d17.** "Within reached definitions visit the plain tree or all rule bodies through the first all-variable head inclusive" and "at each live length inspect its operand".
- A: an uncalled definition (d13) and a body after the first all-variable head (d17) aren't screened. B: every written definition is screened, as with grounds.
- Taken: A, which the text states clearly. Little doubt.

**d12.** "For a choice resolved to count zero, an analysis with no branch and no else is covered". Clear for admission. A natural subject then gives structural none with no event, so the result is the full text `option.0(⟨⟩)`. "Render tuples and cases as full text" does not mention an abbreviation `none`. Taken: no abbreviation (d06, d16 too).

**d03.** "Otherwise hold (w,0), measure exact c read-only even at C=0. If short, report (0,c−C) deficits and release without debit."
- The table's price is a pair, and "Check pairs before holding" could suggest a pair check. Either way the axis is construction, since work fits exactly (29 of 29).
- Available after the end: (29,0), the released hold counted back. The alternative is availability during the hold (0,0). Taken: (29,0), since LINKED-EXACT.md says "final available pair after applicable cleanup".

**d06.** GET.md: "Any other case has no argument contribution in this descriptor" against EDITION "h for natural width or one on every tuple and every case". Taken: EDITION, so a case operand contributes 1.

**d09.** "Use the root label as reference, the faulty label as catalogue_reference, the inclusive label list as path and the stored count as count."
- Inclusive could mean root and faulty label both listed (["c","c"]) or the one node once (["c"]) when they coincide. Taken: ["c"].
- The table lists `alternative` as an extra for either cause, so it is included although the ordinal is not the fault.

**d02.** "count one missing row at each written analysis and one at each ruled definition, even when unused." Clear: 2 grounds. No doubt.

**d11.** "An empty child list requires empty tuple payload." Clear: c1 and c2 fall to rule 1. No doubt.

**d16.** "Repeated primitive positions evaluate anew." Clear: i1 and r are each paid twice. No doubt.

No doubt: d07, d10, d14, d15, d19.
