# Doubts

**d16 (real doubt, the count changes).** EDITION E3-d: "Count each built-in redeclaration and each declaration repeating an earlier name separately."
- Reading 1: two independent tests. The second `option` (position 1) is a built-in redeclaration and also repeats the earlier declaration at position 0, so it gives two grounds. Total 2 + 3 = 5.
- Reading 2: each faulty declaration gives one ground, the built-in cause taking the place of the duplicate cause. Total 2 + 2 = 4. PROGRAM-INPUT line 62 leans this way: "a declaration that repeats an earlier declaration's name or a built-in's".
- Taken: 5, since EDITION wins and says "separately". The page never says outright that one declaration can give both.

**d20 (ending not in doubt, second fault is).** "Require builtin_pool as a list of reserved catalogue labels, possibly empty." The member is absent: document error. Whether `"declarations":{}` is also an error is unclear. EDITION: "Use ordered declaration pairs for repeats." PROGRAM-INPUT line 32: "an object from choice name to count, or a list of `[name, count]` pairs". Reading 1: an object is legal and pairs are needed only for repeats. Reading 2: only pairs. Taken: reading 1; the answer is the same.

**d02 (small).** "A missing offered mapping gives one handle ground. A dangling mapping is malformed." The dangling handle `g` is not offered. Reading 1: every mapping of the map is checked: document error. Reading 2: only the offered handle's mapping is checked, and the run returns 1 (W 2, C 0). Taken: reading 1, as PROGRAM-INPUT calls the member "the complete admission map".

**d06 (small).** "At each live Add, Sub, Compare and get inspect both operands ... peeling any sequence of let bodies. A resulting analysis gives exit 2 and no records even with zero work." A zero grant is present, so it is no ground; the screen comes first. No second reading found that changes the answer.

**d19 (small).** "Do not look through calls for this test." The operand is a call whose body is an analysis that yields a bare none. PROGRAM-INPUT line 73 speaks of a tool limit for operands that "may end in an unmatched call"; f has a root and calls nothing, so it doesn't apply. Taken: the run goes on, Add takes the wrong-kind row with h(none) = 1.

**d08 (small).** The table asks for `rule-head(definition,rule,parameter_position,payload_depth)`, "rule and payload_depth from zero and parameter_position from one". The repeat stands inside the constructor's child, so I took depth 1 (the constructor itself is depth 0). The page doesn't say in words that a child is one deeper; E3-c's "depth from zero" with descent suggests it.

**d15, d17, d19 (printing).** The pages here only point to REF 5221-46 for the text of a case. I used `option.0(⟨⟩)`, the form in PROGRAM-INPUT line 143, and commas without spaces as in the task.

No doubt found in d01, d03, d04, d05, d07, d09 to d14, d18.
