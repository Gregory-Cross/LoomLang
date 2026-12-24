# Watch the peak: report

**It is about showing. No edition limits anything of this yet, and the page and the tool say so.**

| | Question | Verdict |
|---|---|---|
| 1 | Is the tool right? | **Yes, in every number I could check:** two runs by hand before I opened it, five more, and a second count of my own over 667 runs, each step, both ways. Its answers to people had four gaps, mended |
| 2 | Does it tell a user that it needs the start? | **It asked for it, but didn't say why.** With the wrong one of the pair it prints 3 instead of 99, and nothing can notice that. Now the answer and `--help` say so |
| 3 | The words | Four sentences on the page. Two visitors could say what is counted, that it isn't bytes, and that nothing limits it |
| 4 | The playground | The number, its four parts, curve, peak and one switch, at each step. No library, no request beyond its own files. Tried in Chromium: keyboard, 320, 360 and 1100 pixels, dark and light |
| 5 | Browser against tool | Shelf (48 starts), the page's 19 examples, 600 drawn programs: **0 differ**. The peaks that the page shows were read back: 532, 0 differ. It counts 300,000 steps and then says that it stopped |
| 6 | Planted faults | Seven, each seen. The playground's own tests: the same output before and after |
| 7 | Visitors | Two. The first found a real contradiction: 74 calls counted, one listed. Mended |
| 8 | Patches | **PROPOSED: five**, tried on a fresh tree: [INSTALL.md](INSTALL.md) |

[FINDINGS.md](FINDINGS.md) has the details, [OWNER.md](OWNER.md) the question, [pictures/](pictures/) the page: [waiting, 780](pictures/wide.png), [finished, 17](pictures/goes.png), [dark](pictures/dark.png), [narrow](pictures/narrow.png).

## Open

1. **For the owner:** when the last thing a definition does is to call another definition, should it still count as waiting for the answer, or as finished? My lean: finished. The page can go in before the answer.
2. **A reader for my lines.** Nobody but me has read patches 02 to 05.
3. **second-lines 07, 09, 10 and 11 don't fit the base**, with or without my patches: the series of last-reader changed the same places. Without 07 the front page still says that the browser runs edition 3 only.
4. The page doesn't say *which* names the waiting calls keep; both visitors missed it. The tool does, for the peak.
5. The exception "all but the very first call" (19 in place of 17 for program 15) is in the tool only; the page has one switch.
6. Should an open `let` get an item in the record, so that a record alone fixes its peak? A question for a later edition.
7. The last small changes after the second visitor were shown to nobody.
8. **NOT RUN:** Windows, Firefox, Safari, a screen reader, a real phone, the observer `linked-exact` on the page's count.

The base was built with the stand-in for the freeze and all of the owner's ten patches, as last-reader's `--rehearse` makes it.

Lessons: a second way of counting on the same screen finds what no test does: the list of what waits and the count contradicted each other, and only a visitor put them side by side.
New ideas: PROPOSED (1) at the peak, list the names that waiting calls keep, by definition (playground); (2) keep the starts of drawn programs with the tool's answers as a small fixed set, so that the browser check needs no evaluator (tests); (3) let one script try all waiting deliveries on one tree each day, which would have shown at once that second-lines 07 to 11 no longer fit (team's tools).
