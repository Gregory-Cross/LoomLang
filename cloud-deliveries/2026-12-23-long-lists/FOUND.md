# 1 · What the pages already say

Every line below is SOURCE: the words stand in the named line at commit `4f07c55` (`work/found.py` looks them up). DESIGN is `docs/design/DESIGN.md`, E3 is `compiler/m2/editions/E3/EDITION.md`.

## Tuples

- DESIGN 2019: “A tuple $\langle v_1, \dots, v_n \rangle$ is several values in fixed positions; it never changes and is read by position.”
- DESIGN 1967: “The tuple in an expression pays for every slot, including two references to the same child.”
- E3 53: “| tuple.form | s+j+1 / j+1 |” (the only way to form one: a written number of members)
- E3 39: “| get.inside | 2+bits(i) / 0 |” (reading doesn't grow with the length)
- E3 118: “The bounds stand in contract 36: 100,000 visits for the offered and literal roots together, with repetitions” (so an input of 100,000 members is too long today, see REPORT)

## A table that changes: designed, and put aside

- DESIGN 2019: “The sequence stays out of the first build, with its design on paper (§17.1, §19.2).”
- DESIGN 2102: “Changing what a position holds changes the sequence, for every holder, and it stays the same sequence” (so it is a state, no value)
- DESIGN 2102: “A sequence keeps its length”
- DESIGN 2102: “The two completed sketches showed no need, so the sequence stays on paper and out of that build.”
- DESIGN 2142: “A write is charged by the size of its position, as every primitive is charged by the size of its arguments, and a sequence has no last place.” (`[decided]`)
- DESIGN 2144: “\gamma_{\mathtt{read}} = 1, \qquad \gamma_{\mathtt{write}} = 1” (`[proposed]`)
- DESIGN 2146: “`contents` is charged by the length $\lvert\sigma(\xi)\rvert$ of the tuple it gives.” (`[proposed]`)
- DESIGN 2122: “Only a definition with $\mathrm{sf}(f)$ may carry the memo mark.” (one of the costs of a state)
- DESIGN 2122: “Every definition that admission and the checking of results run must be state-free (§7.7); work that uses sequences goes to a checker with a record of its own.” (`[proposed]`: so checkers of certificates could not use it)
- DESIGN 3006: “Before freezing sequence builds, check positional reads against logged demand, a sparse reader, a whole-copy consumer and a stale copy.” (test owed)

## Mathematics and representation

- DESIGN 1865: “The evaluator holds finite sequences, not arrays: a sequence is mathematics, an array a representation of one, which belongs to representation; bytes stay as they are, not decided by this.” (`[decided]`)
- DESIGN 1865: “linked immutable tuples carry the frames, the state and the trail.” (`[decided]` for the first build)

## Joining and cutting: only for bytes

- DESIGN 1942: “`slice` takes a start and a length:” (`[decided]`, for bytes)
- DESIGN 1967: “A copy of a byte slice pays for its whole logical payload even when a host can use a view.” (`[proposed]`)
- docs/spec/evaluator/CONCAT.md 55: “Two obtained bytes values of lengths jx and jy, in written order” (its work is a(x)+a(y)+2(1+jx+jy))

## Sharing, reuse and what a price may depend on

- DESIGN 1967: “A construction pays on every occurrence, even if its content is already interned, happens to equal an operand, or dies at once.” (`[decided]`)
- DESIGN 2013: “The cumulative profile never refunds a committed construction.” (`[proposed]`)
- DESIGN 2013: “Open for later consideration: refunding construction credit when a value dies.” (`[open]`)
- DESIGN 1967: “No traversal of the unfolding of an already held DAG is needed to price a parent.” (`[proposed]`)
- E3 69: “no price, selected branch, matched rule or result of this edition depends on a name.”
- E3 61: “Every formation has fresh backing.”
- E3 25: “Reading a header, which gives the number of digits or fields, passing on a reference and letting go of a value add nothing to the price in the table.”
- E3 25: “One column of digits in one pass counts as one step, with both digits, the carry and the digit written, and so does each such slot and the header of a new tuple or case.” (the way of counting that PUT.md uses)

## Loops and partly filled values

- DESIGN 1857: “for x < e1 from y = e2 do e3” (the counted loop of the grammar; edition 3 has none)
- docs/design/DECISIONS.md 774: “Consider giving up exactly the places already filled when building a value of many places fails part-way.” (PROPOSED, a reminder)

## What follows

INFERENCE.

- Settled: tuples never change; a construction pays each time; no price depends on a name; arrays are no concern of the evaluator, only of representation. Whatever comes must keep to this.
- Designed but not in any edition: the *changing sequence*, a state with a name, for which a write costs one step and the size of the position. It answers the hard point of part 5 by giving up values: there is no old tuple, so nobody can hold it. The price of that is a state in every judgment, a trail, names of sequences, and checkers that may not use it.
- Said nowhere: a tuple of a length that isn't written in the program, joining or cutting tuples, a tuple with one member changed as a new value, a table with keys other than positions, and reuse of memory by a build. A search for "in place", "sole holder" and "uniqueness" in DESIGN, `docs/spec` and E3 finds no rule about writing into a value that has one holder.
