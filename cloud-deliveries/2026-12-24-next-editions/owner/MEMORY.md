# For the owner: a limit on how much is held at one time

**What you get.** Until now a run has two allowances: how many steps it may do, and how much it may build in total. The third says how much it may hold *at one moment*. A run that needs more stops there, says so, and pays nothing for the refused step. A run that needs less ends exactly as before. Each run also tells its greatest amount.

**What the number is.** It adds up four things: the digits and list places the run has made and still holds, 1 for each call that isn't finished, 1 for each name that a waiting call still keeps, and what the next step asks for. It isn't a number of bytes, and what the user typed in doesn't count.

*Example.* Adding up the list 2, 5, 2 needs 24: five unfinished calls, 10 names kept by those that wait, numbers of 7 digits together, and 2 for a comparison.

## Yours to choose

**1. A program whose last act is to hand over to another.** Three definitions pass a number along, digit by digit, to find its remainder by 3. Each has nothing left to do once it has called the next. Does it still count as waiting?
- *Yes* (the draft): 96 digits need **780**.
- *No*: **19**, however the machine does it inside.

My lean: **no**. A definition that hands over to itself already counts as finished, and nobody could explain the difference to a visitor. If we choose wrongly: "yes" now and "no" later changes the number of every such run, so it needs a new edition, and until then such programs can't run on long inputs under a sensible limit.

**2. A name that nobody reads any more.** "Let t be the list (x); then call i with x." Nobody reads t again.
- *It counts until the end of its passage* (the draft): 6.
- *It is dropped*: 3.

My lean: **it counts**. One can then see from the text what is held. Over the larger examples dropping would save about a third at most. If wrong: a kinder rule can come later, but the numbers change.

**3. Do the names of waiting calls count at all?** The proof that a number is prime (example 8) needs 113 with them and 39 without.

My lean: **they count**. Else a program could hide a thousand things in waiting calls. The price is that most of the number consists of names, so the display must show its parts. If wrong: as in 2.

**4. If several allowances run out at the same step.** Work is named first, then building, then this one. For the first two you decided that the second lack is noted too. For the third the draft notes nothing.

My lean: **leave it so**. A longer run with more work tells it anyway. If wrong: one more entry in a later edition.

**5. How an answer with repeated parts is written.** ((7), (7)): write (7) twice, or once and point to it twice? Pointing keeps an answer short that would otherwise double with each layer: after 30 layers there are a billion copies.

My lean: **point**. It is a bit harder to read. If wrong: a reader of records has to learn a second form. It could also be left out here, for it has nothing to do with the limit.

## Before you decide

The rules of counting are sound: 30 new examples, worked out by hand, agree with the author's two calculations, and each of twelve deliberate mistakes is noticed by some example. Not ready are the exact form of the report of a stop and one line of the draft that contradicts edition 4. Both are small. **Nothing that runs Loom programs has this limit yet.**
