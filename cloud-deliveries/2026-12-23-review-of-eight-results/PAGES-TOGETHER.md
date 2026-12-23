# The pages together

Compared: the pages meant for a newcomer in 0345, 0350, 0351, 0346 (`FIRST-GROUP.md`), 0340 (`PAGE.md`), the pictures of 0347, and the README as 0343 would change it. SOURCE unless marked.

## Do they say the same thing?

No page contradicts another about the rules of edition 3. I found four differences in words and habits that will confuse a stranger.

1. **Three meanings of "refuse".** Settle this first.

   | Page | What "refused" means there | What the evaluator does |
   |---|---|---|
   | 0350, 0351 | the document is not admitted | exit 2, or a `pre-entry` report |
   | 0347 (patched picture) | an event could not be paid | a stop, exit 0 |
   | 0346, 0340 | the checker program answered no | an ordinary result, exit 0 |

   PROPOSED: *refused* for a document or start that never enters; *stopped* for a grant that ran out; *rejected* for a certificate that a checker program answers with no.
2. **Four ways to run a start.** 0345 has a script but no way to run one's own start; 0350 and 0346 give two different shell lines with `program-stdin`; 0351 gives none; 0340 points to `COMMANDS.md`. PROPOSED: one command everywhere, `linux-quickstart.py BUILD run START.json`, from the corrected 0345. I ran seven starts with it: the ones of 0350 and 0351, both of 0346 and three of 0340. All seven ended as their pages say.
3. **Names for the two prices.** "W / C", "work and new logical construction cells", "work units, construction cells", "Pairs are work, construction". PROPOSED: *work* and *construction*, with W and C introduced once, and *grant* for what the caller allows. README says "budget"; one sentence there can tie the two words together.
4. **"Fixture", "document", "start", "resolved program"** for the same thing. PROPOSED: *start*, as in `PROGRAM-INPUT.md`.

## What is said twice?

- **Not the pinned Windows build:** in 0345, 0350, 0346 and 0340. It belongs in 0345; the others need a link and no more.
- **A stop is a proper ending:** README, 0350, 0346, 0351. Keep it in the README and in 0350.
- **Exit codes and pre-entry reports:** 0350 and 0351. Keep the table in 0350; the sheet needs one line.
- **Why a K0 or H0 stands in a start:** nowhere before this review. It belongs in the sheet, once.
- **A healthy start:** 0350 and 0351 each print one. That is useful, because each page then stands alone.
- **Linux build:** 0345 and `playground/test/build_reference.py` (see 0345, finding 4).

None of the pages links to another. Each was written as if it were the only one.

## In which order should a newcomer read them?

PROPOSED:

1. README with the changes of 0343: what this is, and a real program.
2. The playground in the browser: step through a run. Nothing to install.
3. 0345: build the evaluator and run a start.
4. 0350: what the messages say, when the first start of one's own fails. This comes before the sheet, because failing comes first.
5. 0351: the sheet, for somebody who now writes programs. It is a reference, not an introduction.
6. 0346, then 0340: two worked examples of a checker that trusts nobody. 0346 first, because its mathematics is easier.
7. 0347: pictures inside the pages above, not a page to read.
8. 0349: for a reader from the field who asks how this differs from known work. Not on the newcomer's road.

The gap between 3 and 5 is real: nothing teaches how to write a first start by hand. PROPOSED: one page that builds one start member by member. The playground's examples could serve as its material.
