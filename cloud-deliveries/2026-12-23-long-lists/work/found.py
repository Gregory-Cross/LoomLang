"""found.py REPOSITORY: writes ../FOUND.md; every quotation is looked up in the line it names, or the script fails."""
import pathlib, sys
R = pathlib.Path(sys.argv[1]); D = "docs/design/DESIGN.md"; E = "compiler/m2/editions/E3/EDITION.md"
Q = [("Tuples", [
 (D, "A tuple $\\langle v_1, \\dots, v_n \\rangle$ is several values in fixed positions; it never changes and is read by position.", ""),
 (D, "The tuple in an expression pays for every slot, including two references to the same child.", ""),
 (E, "| tuple.form | s+j+1 / j+1 |", "the only way to form one: a written number of members"),
 (E, "| get.inside | 2+bits(i) / 0 |", "reading doesn't grow with the length"),
 (E, "The bounds stand in contract 36: 100,000 visits for the offered and literal roots together, with repetitions", "so an input of 100,000 members is too long today, see REPORT"),
]), ("A table that changes: designed, and put aside", [
 (D, "The sequence stays out of the first build, with its design on paper (§17.1, §19.2).", ""),
 (D, "Changing what a position holds changes the sequence, for every holder, and it stays the same sequence", "so it is a state, no value"),
 (D, "A sequence keeps its length", ""),
 (D, "The two completed sketches showed no need, so the sequence stays on paper and out of that build.", ""),
 (D, "A write is charged by the size of its position, as every primitive is charged by the size of its arguments, and a sequence has no last place.", "`[decided]`"),
 (D, "\\gamma_{\\mathtt{read}} = 1, \\qquad \\gamma_{\\mathtt{write}} = 1", "`[proposed]`"),
 (D, "`contents` is charged by the length $\\lvert\\sigma(\\xi)\\rvert$ of the tuple it gives.", "`[proposed]`"),
 (D, "Only a definition with $\\mathrm{sf}(f)$ may carry the memo mark.", "one of the costs of a state"),
 (D, "Every definition that admission and the checking of results run must be state-free (§7.7); work that uses sequences goes to a checker with a record of its own.", "`[proposed]`: so checkers of certificates could not use it"),
 (D, "Before freezing sequence builds, check positional reads against logged demand, a sparse reader, a whole-copy consumer and a stale copy.", "test owed"),
]), ("Mathematics and representation", [
 (D, "The evaluator holds finite sequences, not arrays: a sequence is mathematics, an array a representation of one, which belongs to representation; bytes stay as they are, not decided by this.", "`[decided]`"),
 (D, "linked immutable tuples carry the frames, the state and the trail.", "`[decided]` for the first build"),
]), ("Joining and cutting: only for bytes", [
 (D, "`slice` takes a start and a length:", "`[decided]`, for bytes"),
 (D, "A copy of a byte slice pays for its whole logical payload even when a host can use a view.", "`[proposed]`"),
 ("docs/spec/evaluator/CONCAT.md", "Two obtained bytes values of lengths jx and jy, in written order", "its work is a(x)+a(y)+2(1+jx+jy)"),
]), ("Sharing, reuse and what a price may depend on", [
 (D, "A construction pays on every occurrence, even if its content is already interned, happens to equal an operand, or dies at once.", "`[decided]`"),
 (D, "The cumulative profile never refunds a committed construction.", "`[proposed]`"),
 (D, "Open for later consideration: refunding construction credit when a value dies.", "`[open]`"),
 (D, "No traversal of the unfolding of an already held DAG is needed to price a parent.", "`[proposed]`"),
 (E, "no price, selected branch, matched rule or result of this edition depends on a name.", ""),
 (E, "Every formation has fresh backing.", ""),
 (E, "Reading a header, which gives the number of digits or fields, passing on a reference and letting go of a value add nothing to the price in the table.", ""),
 (E, "One column of digits in one pass counts as one step, with both digits, the carry and the digit written, and so does each such slot and the header of a new tuple or case.", "the way of counting that PUT.md uses"),
]), ("Loops and partly filled values", [
 (D, "for x < e1 from y = e2 do e3", "the counted loop of the grammar; edition 3 has none"),
 ("docs/design/DECISIONS.md", "Consider giving up exactly the places already filled when building a value of many places fails part-way.", "PROPOSED, a reminder"),
])]
out = ["# 1 · What the pages already say", "", "Every line below is SOURCE: the words stand in the named line at commit `4f07c55` (`work/found.py` looks them up). DESIGN is `docs/design/DESIGN.md`, E3 is `compiler/m2/editions/E3/EDITION.md`.", ""]
for head, qs in Q:
    out += [f"## {head}", ""]
    for f, q, note in qs:
        hits = [n for n, l in enumerate((R / f).read_text(encoding="utf-8").split("\n"), 1) if q in l]
        assert hits, (f, q)
        out.append(f"- {f.replace(D, 'DESIGN').replace(E, 'E3')} {hits[0]}: “{q}”" + (f" ({note})" if note else ""))
    out.append("")
out += """## What follows

INFERENCE.

- Settled: tuples never change; a construction pays each time; no price depends on a name; arrays are no concern of the evaluator, only of representation. Whatever comes must keep to this.
- Designed but not in any edition: the *changing sequence*, a state with a name, for which a write costs one step and the size of the position. It answers the hard point of part 5 by giving up values: there is no old tuple, so nobody can hold it. The price of that is a state in every judgment, a trail, names of sequences, and checkers that may not use it.
- Said nowhere: a tuple of a length that isn't written in the program, joining or cutting tuples, a tuple with one member changed as a new value, a table with keys other than positions, and reuse of memory by a build. A search for "in place", "sole holder" and "uniqueness" in DESIGN, `docs/spec` and E3 finds no rule about writing into a value that has one holder.""".split("\n")
pathlib.Path(__file__).resolve().parent.parent.joinpath("FOUND.md").write_text("\n".join(out) + "\n", encoding="utf-8"); print("all quotations found")
