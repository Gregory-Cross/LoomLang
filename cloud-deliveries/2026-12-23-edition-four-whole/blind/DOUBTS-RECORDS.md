# Doubts of the blind reader

## Real gaps
None that touches one of the ten starts. I found no contradiction between the pages in the parts I used.
I read E4/EDITION, MEMBERS, E3/EDITION and E4/descriptor in full, DIVISION up to the middle of its proof, and
neither E3/descriptor.json nor PROGRAM-INPUT.md beyond their hashes, because no rule for these starts sent me there.
Paths that no start reaches (calls, rules, analyses, linked-exact) I read but did not try out.

## Places that only slowed me down

1. **MEMBERS, `requested` of a private-event:** "`[w,c]`, also if the event is refused for construction or stopped at `hold`. On a refused WorkCheck of a sized row: ..."
   Readings: (a) [w,c] in every case not listed after it; (b) the list is meant to be complete, and a work refusal at PairCheck (start three) is forgotten.
   Took (a): E4-b says "`requested` in the event's line is [w,c]" and names only the sized rows as different.
   Proposed: "`[w,c]`, also if the event is refused at a PairCheck, for construction, or stopped at `hold`."

2. **E4-b, "Digits read":** "from min(t,v)−1 down to c−1, `column`, where t is min(a,b) for `and` and m for the others; none if min(t,v) < c"
   One reading only, but c is there the measured width, so in start five operand 2 (width 3, c = 4) has no size range while the Stage would have had one. I had to work it through.
   Proposed: add an example: "12 `xor` 5: size pass operand 1, 3 to 3, and nothing for operand 2; emission operand 1, 0 to 3, and operand 2, 0 to 2."

3. **E3-d, the locus:** "In the table K(a,b) means {"kind":"K","a":a,"b":b} with the actual names and values." and "export(export)"
   Readings: K stands for the word before the bracket, or the kind is literally "K". And whether the value is the member name or the content of `context.export`.
   Took {"export":"b","kind":"export"}; "Use context.export" a few lines later settles the value.
   Proposed, in MEMBERS under `report`: "Example: a start without W has `"locus":{"export":"b","kind":"export"}`." There is no example of a pre-entry line at all.

4. **E4-c, Names:** "It is option.0, and its payload is the empty tuple by its name in this start"
   For start seven the none is `["builtin","none"]` while its slot is the pool label `"x"`. One reading, but a mixed pair is unexpected and it is shown only in the projection's accesses.
   Proposed: add "So with an offered ⟨⟩ under the label x, the slot of `["builtin","none"]` is `"x"`."

5. **E4-a, Values of these members:** "No two labels hold equal contents, in whatever spelling, and no value contains itself."
   Decides start nine (x and y are both 3). It is clear, but stands in the middle of a long paragraph and is easily passed over, since the start otherwise looks like a stop at `hold`.
   Proposed: a line of its own, with "even if one of the two is never used".

6. **E4-b with MEMBERS, `p` of `divmod.zero`:** "shown but not used". Clear, but `e4_price` of this row then has R, T, gamma and p while K and L are missing; three table rows have to be put together to see it.
   Proposed: one written-out `e4_price` for a division by zero.

## Checked and found right
- The two printed examples of E4-i come out byte for byte from my reading (the division line and the fragments of the certified shift).
- The printed hashes of the five files in table E4-a agree with the files supplied.
- The set S of table E4-b agrees with a count over all x, y < 64 for all nine sized operations. The one exception that the page names (7 at a = 3, b = 2) is the only one there.
- The example prices in E4-b and WORDS that I recomputed by hand agree.
