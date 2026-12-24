# My own list, written before I opened the patch

Written 2026-12-24T01:01:27Z. Until then I had read main at 4f07c55f64c6, its pages and the names and sizes of the delivered files (with the list of files that the patch touches), and nothing else of the delivery.
Everything here is PROPOSED as a requirement. Where a page already says it for a call to the definition itself, the page is named.

Words. A *hand-over*: a definition F ends with a call of G in last place, and G goes on in F's frame. *Creator*: the ordinary call that made the frame. *Group*: definitions that can reach each other by calls in last place.

## A. Which calls

- A1. Exactly the calls whose value is the whole body's value, with nothing left to run (contract 100, DESIGN 10.5). A call in an argument, in the value of a let, in the subject of an analysis or in an operand never is one.
- A2. The test goes by the resolved definition, not by a name.
- A3. A call in last place that leaves the group stays an ordinary call, or the choice to do more is stated. Then depth is counted the same way in the runtime, in the bound on storage and in the report.
- A4. The report that a build gives about each such call matches what it prints (DESIGN 10.5 asks for a check).

## B. Order against the payment

- B1. All arguments are there, in written order, each with its own ticket, before the quote of the call.
- B2. The call is checked against its producers and paid by F's activation, at F's site, with F's visit. The payment is published and its line sent before anything is released.
- B3. A refused or stopped call (before the quote, under the hold, for work) changes no owner: F's frame is whole, and the line shows F.
- B4. A stop after the commit also comes before any release. The number of the new activation is already given then, but no body has it.
- B5. A call in last place takes no frame, so no stop for depth comes there, at any level. An ordinary call from the shared frame still counts the level of the frame.

## C. Release and move

- C1. After the payment F's binders go, inner first, then F's parameters from the last to the first (contract 106). They are F's own numbers of cells, not G's.
- C2. All checks on all moves come before the first move.
- C3. The arguments go to G's parameters in G's order and number. With other arities than F's this may be more cells than F had parameters: a destination can be a cell which is F's temporary and holds a later argument. A move must never overwrite a source that is still to be moved. This is the one new danger against the call to itself, where parameters and temporaries never overlap.
- C4. Each argument keeps its value, ordinal, site, visit and mark. Its holder and activation change, and its payer is F's activation, not G's.
- C5. After the moves every cell of the frame that isn't a parameter of G is empty, also cells that G doesn't have but another member does.
- C6. A shared value (one block, several owners) keeps one owner for each place. Nothing is freed while an argument still names it.
- C7. The set of arguments of this call closes, and only that one. Sets of outer calls stay. The sets of the frame are found by the activation's number, so an open set must not outlive the change of number.

## D. What changes in the frame, and what stays

- D1. Changes: the number of the activation, the commit that bound the parameters, and *which definition runs*.
- D2. Stays: creator, level, the site and visit and ordinal of the creating call, and the place where the value goes.
- D3. Everything that asks the frame for its definition by way of the creating call is now wrong after a hand-over: names of cells in faults, the names of parameters in records, the search for rules. Each such place must ask for the running one.
- D4. The parameters of G are read with `bound_by_commit` = the paying call. Rules search in G's heads, right after the payment, with nothing between.

## E. Afterwards

- E1. A return names the creating call as the payment (EDITION E3-c, "a nested call supplies its caller-site Commit, even through jumps"), also if another member than the called one ends the run.
- E2. A failure of rules (no match) names the last incoming call and the definition that failed, not the creator.
- E3. The answer, the price, the visits, the activations and each line are the evaluator's, byte for byte, except stops for the stack.
- E4. When the top body (the entry) hands over: the value goes to the projection, no `return` is run, and the entry's own cell for the input goes like a parameter.

## F. What a stop between two steps leaves

- F1. After the line and before the first release: F's binders, F's parameters and all arguments. The sweep must cover the whole frame, not the cells of F or G alone.
- F2. Between two releases: a prefix is gone, the rest is swept once. A fault in one of them goes to the way for faults and doesn't sweep.
- F3. Between the last release and the moves, and between two moves: no event, no stop, no check that can fail. A failed check comes before the first move and leaves all arguments in F's cells.
- F4. After the moves and before G's first step: G's parameters alone, owned by the new activation, number and definition already changed together. A sweep here must find each ticket's activation equal to the frame's.
- F5. A stop in G sweeps in the reverse order of the acquisitions of G, and no cell of F is full.
- F6. No memory is asked for in the hand-over. All requests lie before the payment.

## G. Storage and machine

- G1. Cells: the shared frame is at least the largest member. The bound on tickets counts it once, with the ordinary calls of every member as its edges.
- G2. The same for sets, positions and open subjects. The largest of one member's sums isn't enough if the calls of another member start from the shared frame.
- G3. The compiled frame doesn't grow with turns: no array or call left on the stack at the jump, and the stack pointer is the same at each target.
- G4. The size of the machine frame is bounded by the check of the image. If a group makes one larger function, a program that was built before may not be built now. That must be known at build time, and never become a wrong run.
- G5. Different entries into one group (the creator can call any member) reach the right start, also for the member that is the entry of the program.
- G6. A definition which another one calls ordinarily, and which is also in a group, has one meaning on both ways.

## H. The other editions

- H1. A program without such calls gives the same C text as before, or the reason for each difference is known.
- H2. The frozen files of edition 3 don't change. The descriptor's contract, line 102, says "There is no such guarantee for calls between different definitions" and "Report each tail call between distinct definitions in a cycle as ordinary with its depth cost". The first sentence allows the change. The second doesn't fit it.
