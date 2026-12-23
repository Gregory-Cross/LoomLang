# One loop, two results
You want to make a row of mathematical objects and to carry a value through a computation.
The same counted loop can do both.
    for i < n from s = seed do body yield last OR row
With last it gives the final value. With row it records every body result.
A row may omit the seed; a last result must have one.

Example: prefix sums of [2,1,4].
Start at zero; each turn adds the indexed input to the previous value.
row returns [2,3,7], last returns 7.
The new incremental row model spent W132/C17 (full program).
The old recursive E3 program made a chain representing the same sequence, W356/C31.
This is not the same Loom value: E3 cannot form arbitrary flat tuples of run-time length.

My lean: pay for the row one slot at a time.
Pay one header, then each turn's index, body, and one slot when obtained.
The upfront alternative needs the count's exact value to quote all n+1 slots.
That value must be read by an earlier paid event; otherwise the quote reads for free.
Both have the same funded cell count; different stopped prefixes.

Best argument against: reserving up front rejects an unaffordable row before doing body work.
Incremental can waste many paid turns and still return no row.
A half-row is private in both; no refund, no partial result.
Keep the count live until end; wrong kind returns none after seed without a new charge.
Do not add a condition loop yet. Recursive search already stops early.
For [8,3,7,3,9] looking for 7, recursion W286/C18; counted W381/C46.
The last two turns alone cost W79/C15 after finding the answer.
It is a real cost, but not reason enough to change totality now.

All nine tasks agreed in two author models; recursive E3 subset also matched historical Linux.
New loop forms, current build, full record structure and live-memory proof are NOT RUN/open.
Choose I if expression and paid local progress matter most; U if early refusal matters most.
