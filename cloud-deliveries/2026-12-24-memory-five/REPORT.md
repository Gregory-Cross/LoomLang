# Edition 5's limit on live memory: report

## Verdicts

| Part | Result |
|---|---|
| The rule | **Complete, PROPOSED**, for my leans: [PAGE.md](PAGE.md). It takes the count of `memory-page` and adds what was left out |
| The trial | **It runs in the evaluator**, for the first time with "a last call lets its caller go": [trial/1-room.patch](trial/1-room.patch), 124 lines new, 39 gone. Author's evidence; nobody has reviewed it |
| Second counter | Written by a subagent from the page and the pages of editions 3 and 4. **Equal in all 8,139 runs with 47,798 checks**: shelf (30 starts), edition 4's set (701 that reach their entry), 1,500 drawn; each at L enough, at its greatest, one below and half |
| Edition 4 stays | With enough room the record is edition 4's byte for byte, but for the new members, both observers. The sets of editions 4 (1,790 runs) and 3 (434 documents) pass on the changed evaluator |
| Faults | 16 planted in the counter, 5 in the evaluator, each seen by at least one check |
| The theorem | Stated, **not proved**: [THEOREM.md](THEOREM.md). With enough bytes given before the first line, a compiled program never breaks off for room. Measured: at most 227·L + 23,000 bytes, the record's line included. That is a fit, not a bound |
| The owner's page | [OWNER.md](OWNER.md), four questions. A lay reader would choose as I lean, was unsure on 2, and on 4 agreed only to the aim. The page was rewritten after that; **the new form was shown to nobody** |

## What I found that nobody had said

1. **With today's store no fixed factor exists.** Blocks of different lengths that can't move leave holes, and a known bound (from memory, not looked up) makes the need grow with the logarithm of the largest block.
2. **Edition 4 says that a compiled program *may* hand over a last call; edition 5 must say *must*.** Else the stack isn't bounded by the count.
3. **The change to last calls isn't one condition.** With that alone, 5 of 30 shelf starts broke off, because a return cleared the names of the wrong definition. Mended in the patch.
4. **Naming a value can cost room:** 1,656 in place of 879. The best argument against my lean in question 2.
5. A program can't ask what is left; an L that always suffices can be worked out; and the input is free, so its size should be printed beside the number. [FOUND.md](FOUND.md)

## Open

- **For the owner:** the four questions. My leans: a last call lets go; unread names count; names of waiting calls count; the promise about the machine as the aim, built second.
- **For the team, before question 4 can be priced:** which way out of the holes (THEOREM.md, 7), and record lines in pieces. The line is the largest part of the storage.
- A test that notices a compiled program letting go too late. None exists, and with L that fault becomes a wrong refusal.
- A descriptor for the new profile, the lines of MEMBERS, the change of DESIGN 15.13 (it proposes another size for a frame), a reviewer for the patch.
- PAGE.md is written with question 4 answered yes. If only the counting comes first, E5-g.3 is left out; E5-g.2 should stay.

## My honest view: is it worth an edition?

**The counting alone: barely.** The tool of `show-alive` already tells the number without an edition. What the limit adds is that a hoarder is stopped, at the same place for everyone. **With the promise: yes.** It would turn "this
computer gave up" into something known before the start. I would build the counting now, since it is about a quarter of edition 4 and the evaluator's part exists, but only with hand-over demanded and names counted, so that the promise still fits.
I wouldn't call it a memory limit before the promise holds.

## Limits

- **NOT RUN:** any compiled program with L; Lean; Windows and the pinned build with its source gate (the patch changes `program.ml`, so the digests and tables of places must be made anew); `linux-quickstart.py`'s 13 suites on the changed evaluator;
  linked-exact at a refusal for room; holes in the store; `-O2`; shelf programs 07 and 14 compiled.
- The six examples were typed by hand before the evaluator ran them, and all agreed. Three follow examples that I had read. One sentence beside them, on larger inputs, was wrong; the second counter's author found it.
- The author of the second counter had the page alone, but the page's rule for refused lines has only my own check (`trial.py`, C).
- The patch starts from the one in `memory-page`, so the two aren't independent. Amounts of work in FOUND.md are estimates.
- Subagents: one wrote the counter, one read the owner's page. I ran and judged everything else.

Lessons: planting a rule change in the small counter costs a second and tells at once whether a test set can see the difference; in the evaluator it costs a build. And a limit should be judged by the promise it allows, not by how nicely it counts.
New ideas: PROPOSED (1) derive the expected line of a refusal from the full run's line of the same event, as `trial.py` does, for every kind of refusal (test sets); (2) print the size of the input beside the greatest amount (tools, playground); (3) a kept test that compares, check by check, what a compiled program holds with the page's count (compiler, before any limit).
