# Expectations, written before the author's report, checks and drawing script were opened

Must be checked
1. Every text in the picture is either copied from the record, computed from it, or worded by the tool. Computed and worded text must say so, or be plainly a label.
2. Prices per event, running totals, grants, the ending, and the result value agree with the record in every run, both observers.
3. Runs that stop: the refused event, the axis, what was asked and what was left; no refused event drawn as paid.
4. Pre-entry reports and early endings (no event at all).
5. Names with `<`, `&`, `"`, control characters, right-to-left marks, long names, long numbers: no broken XML, no silent cut, no overlap.
6. False records. The picture must refuse them, or must not claim that it checked them.

Where a gap is expected
- Text wrapping or shortening of long values and long names.
- Grouping of many events (the 1,000 picture): sums and counts, and what is left out.
- Reports of the linked-exact observer, None results, nested values.
- A record with a changed price that still parses: running totals are easy to print without comparing them.
- The mode for a planned change of names: an unmarked picture could pass for a real one.

Clock: 2026-12-23T12:08:16Z
