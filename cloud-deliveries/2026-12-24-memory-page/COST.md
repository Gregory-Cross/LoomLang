# What the edition will cost

SOURCE: lines counted in the first draft's patches, in the series of edition 4 and in a merge made here. The rest is INFERENCE.

| Part | Size | Why |
|---|---|---|
| Page | 13 KB, plus about 15 lines in MEMBERS and one row in the register | mended page |
| Evaluator | 200 changed lines in `program.ml` | `limit-on-final-e4.patch`. The first draft's patch fitted the final edition 4 with **one** conflict of ten lines. It then needed one repair, about 10 lines: the accesses of the answer stood in another order than the page says (176 of 544 drawn answers) |
| Its tables of places and digests | about 3,200 lines, made by a tool | all but 200 lines of the 17,779 in the first draft's patch are this |
| Compiled programs | about 185 lines, 120 more for the list, 410 for tests | the first draft's estimate, NOT TRIED |
| Test set | edition 4 has 843 documents, 6,400 lines. For this one 100 to 200 more, each at L enough and one short | by the shape of edition 4's set |
| Lean | 661 lines for edition 3 (first draft). For edition 4 a division forms three values, so one theorem (`plan_cells`) must speak of a sum | edition 4's own Lean part is 9,400 lines, beside which this can stand |
| Tools that read answers | not begun | the reader of records, the quick start, `examples/run.py`, the comparers, the playground |

**Answer 2B besides:** in the evaluator the caller must let go before a call of another definition in last place, as it does at a jump: 20 to 60 lines, NOT TRIED. In Lean one condition in `follow`. In compiled programs the hand-over of edition 4 exists, but the build chooses the places and the first frame has none. The two sums must follow the page all the same. If a build doesn't hand over, it holds more than L says.

**The risk is the compiled programs.** Not for the size. Today a compiled program may let go of a value too late and every test passes: the first draft planted it, and 51 of 51 programs gave the same bytes. With the limit the same delay is a wrong stop. So the test that compares every check of drawn programs with the reference must come first, before any line of the feature. `tools/gen.py` and `tools/compare.py` here can be its beginning. Second risk: the tools that read answers, if question 3 is answered A, since nobody has listed them all.
