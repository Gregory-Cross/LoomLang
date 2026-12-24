# A question for the owner: "Jump only to self"

SOURCE is read at the place named, INFERENCE is mine, PROPOSED is for a decision.

## The question in plain words

A program can go round in a circle in two ways. One definition calls itself as its last act, or two definitions call each other as their last act. Today a compiled program does the first in one place in memory, for ever. The second takes a new place for each turn, and after 64 the program stops with "stack guard". The change makes the second as good as the first. No answer, no price and no line of the record is different.

The page of edition 3 is frozen, and it says that this is done **only** for a definition that calls itself. **May compiled programs of edition 3 do it for others too, although the page says "only"?**

## What the sentence binds

**My reading (INFERENCE): it binds how a program is run, and so the compiled programs. It binds no record.**

| Where | What it says (SOURCE) | What follows |
|---|---|---|
| EDITION.md, line 85 | "Jump only to self in whole-result position … release nested binders then parameters in reverse, check all moves before the first write, replace activation and keep depth. Ordinary calls increase depth." | These are steps in a machine: cells, moves, frames. A record has none of them |
| EDITION.md, line 150 | "A jump leaves no mark in the record." | A record can't show who kept to the sentence |
| EDITION.md, line 178 | The reference has no limit on frames. The compiled limit "belongs to the compiled program and is no rule of this edition" | More room for calls breaks no rule |
| Frozen contract, line 100 (in descriptor.json) | says when a call is a *self tail call*, and "No build can change the classification" | The change keeps it. It adds a second kind and renames nothing |
| **Frozen contract, line 102** | "Every other call adds one [to the depth]." "There is no such guarantee for calls between different definitions." "**Report each tail call between distinct definitions in a cycle as ordinary with its depth cost.**" | The first and the third don't fit the change. **The report of the change names only line 85 and DESIGN.md, not this one** |
| DESIGN.md, 10.5 | the promise "excludes calls between definitions" `[decided]`; the depth and the report `[proposed]` | Doing more than one promises is allowed. The text about the report must follow |
| FREEZE.md | "A program of edition 3 keeps its answer, price and record." It doesn't claim "that compiled programs are correct" | Kept in all runs that I made |
| FREEZE.md | "Any other change, also a note, needs the owner's yes and a new record of the freeze, in a new file." | So there is a way for a clarification, without one changed byte |

One thing does show, and the report says that none does: the **output of a compiled program that needs more than 64 frames**. Before, it ended with a stop for the stack. Now it goes on to the evaluator's end. That stop was never an agreement (line 178), so nothing that counted is lost.

## The options

| | What happens | Cost now | Cost later |
|---|---|---|---|
| **A. A clarification beside the page** | A new file says: the two places speak of what a build must do and of its limit. A build may do more where no record shows it. Edition 3 and later get the change | your yes and one record. No frozen byte changes. The compiled programs of edition 3 are to be measured anew: their runtime changes, also where the program's own text doesn't | none. One way in the compiler |
| **B. Edition 4 and later only** | Edition 3 stays as built today. [patches/1-last-place-edition-4-only-on-nine.patch](patches/1-last-place-edition-4-only-on-nine.patch) does it, and it is tested | nearly none: the patch is made | the compiler keeps two ways, each to be tested as long as edition 3 lives. Loops between definitions in edition 3 still stop at 64, or deeper with patch 5 of edition 4 |
| **C. Not at all** | Authors write such loops as one definition with a number for the state | none | each author pays, and state machines are the usual case for this |
| D. A new text of edition 3 | – | breaks the freeze | not to be considered: A does the same without that |

**My lean: B now, with the sentence for edition 4 below.** Edition 3 was frozen on this very day, two frozen places speak against the change, and nobody waits for it there: six of the 13 examples in the repository have 2 to 33 such calls, but in none of them do they form a circle, so none of them needs more than a few places in memory for it. B costs little, because the way for older editions exists anyway. **A** is the better one as soon as somebody needs such a loop in edition 3. It can be decided then, and it is a smaller patch than B. What would turn me to A today: if you see edition 3 as the one that people will write programs for.

## Edition 4 needs a sentence now

**Yes, whatever is decided for edition 3** (SOURCE). Edition 4's page takes over E3-a to E3-e "with exactly the changes of the next table" (its line 34), names "jumps" among what holds (line 200), and its descriptor takes edition 3's contract as its base. So with the freeze of edition 4 both places would be frozen a second time. Today it is one row in a table, and no digest anywhere names the page's bytes yet. After the freeze it is question A again.

PROPOSED row, as [patches/3-sentence-for-edition-4.patch](patches/3-sentence-for-edition-4.patch):

> E3-c · "Jump only to self in whole-result position" and "Ordinary calls increase depth.", with "Every other call adds one." and "Report each tail call between distinct definitions in a cycle as ordinary with its depth cost." of the contract (line 102) · a compiled program **may** also hand over a call of another definition in such a position: it pays and releases as at a jump, checks every move before the first, and the definition called takes the place of the frame and its depth. The value goes to the call that waits, under that call's Commit. The build names each such call. No record shows whether it was handed over.

"May", not "must": a must would be a promise about the stack, and the decided text in DESIGN.md 10.5 leaves these calls out. Whoever wants the promise decides it there, after the measurements on the PC.

"The build names each such call" isn't done yet: the manifest lists the functions that jump (`jumps`), but not the calls that are handed over. Contract 102 and DESIGN.md 10.5 ask for such a report. Either the manifest gets the list, or these words go from the row.
