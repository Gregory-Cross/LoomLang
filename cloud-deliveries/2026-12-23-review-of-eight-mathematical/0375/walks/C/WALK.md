# Walk

Reading the pages: nothing stopped me in a way that blocked the exercises. Words or sentences met and not explained: in RECORD.md "Today's record also has a member `interned`, which will go." (`interned` is explained nowhere). The "About to change" box there is hard to use for a newcomer. No start was refused, so MESSAGES.md was never needed.
I wrote the starts with a small Python helper that loads first.json and replaces members (including `selection`), not by editing each file by hand. No browser was used.

## Exercise 1
Predicted (before run): addition 2+2+3*3+4*bits(12)=4+9+16 = 29 work, 3 construction; whole run [32, 3]; result 5; last row leaves [0,0].
Came: 5, paid 32/3, last row leaves [0, 0]. Same as predicted. Tries: 1.
Stops/doubts: none.
Check told me I was right: yes.

## Exercise 2
Predicted (before run): input 6 -> 6, 40 work / 2 construction (entry 1, two reads 1+1, compare 36/2, branch 1).
Input 2 -> 6, 29/2 (compare 25); table has main.small, lacks main.big. Input 9 -> 9, 35/2 (compare 31); table (also for 6) has main.big, lacks main.small. case_of has no row.
Came: 6 (40/2), 6 for input 2 (29/2), 9 (35/2); rows as predicted. Tries: 1.
Stops/doubts: none. (The line numbers jump, 1 then 3; RECORD.md explains why.)
Check told me: results and which sites appear, yes. The price of input 6 only by running; the page states no figure.

## Exercise 3
Predicted (before run): 0->0, 1->1, 3->6; input 3 has four `call` rows (one in main, three in sum).
Why it ends: each call passes n-1; n is a whole number, so it reaches 0, where compare gives order.1 and no further call is made.
Came: 0, 1, 6; four `call` rows for input 3. Tries: 1.
Stops/doubts: none.
Check told me: yes.

## Exercise 4
Predicted (before run): <> -> 0, <2,5,2> -> 9, <1> -> 1, <5> -> 5; <2,5,2> table has three `get` rows.
Noted before running: get is written ["get", T, I], two members, not one list as in prim (taken from the sheet table).
Came: 0, 9, 1, 5; three `get` rows. Tries: 1.
Stops/doubts: none.
Check told me: yes.

## Exercise 5
Predicted (before run): W=31: work named, addition asks [29,3], deficits [1,0], paid in all [3,0].
C=2: construction named, asks [29,3], deficits [0,1], paid [3,0]. Both -1: work named, asks [29,3], deficits [1,1], paid [3,0]. Restored: 5.
Came: work / construction / work named; requested [29,3]; deficits [1,0], [0,1], [1,1]; paid 3/0 each; restored: 5 at 32/3. Tries: 1.
Stops: "compare its members `requested` and `deficits`, outside `fragments`, with what you wrote." The pages never say what `fragments` is; I just looked at the members of the line itself.
Check told me: yes.

## Exercise 6
Predicted (before run): option.1(7)->7, option.1(5)->5, option.0(<>)->0, 7->0. With rule 2 removed, plain 7: "No rule fits", call paid.
Second rule first: `var` takes anything, so every input gives 0 and the other rule is never used (I guess the start is still accepted). In that order the variables are pick.r1.v.
Came: 7, 5, 0, 0; with rule 2 removed "No rule fits", paid 3/0 and the call row is there; second rule first: accepted, gives 0. Tries: 1.
Stops: the message read `No rule fits: {"held": [], "payload": {"arguments": [7], "definition": "pick"}}`. `held` and `payload` are not explained; it did not block me.
Check told me: yes for the listed cases; for "What would happen if the second rule stood first?" only running it told me.

## Exercise 7
Predicted (before run): <6,3> -> truth.1; <6,2>, <7,3>, <5,3> -> truth.0. 6 is not odd because <6,2> was rejected: only that certificate failed (3 is accepted).
Guess: the body of a let may be another let and then a case_of; names are main.n and main.q (site names of the lets). The input entry is called "input" and so is the admission member.
Came: truth.1, truth.0, truth.0, truth.0, each 80/5. Tries: 1.
Stops/doubts: none that lasted. The hint sentence "A second `let` can stand where `twice` stands here." was what I needed.
Check told me: results yes; the question about 6 being odd has no check on the page.

## Exercise 8
Predicted (before run): <6,2>, <0,0> -> truth.1; <6,1>, <7,2>, <5,2> -> truth.0.
Proof. The two lets read field 0 as n and field 1 as q. The program adds q+q, then adds q, which for whole numbers is 3q, and compares that with n. truth.1 is produced only in the branch numbered 1 of the case_of, taken only for order.1 (equal), so a yes means n = 3q.
Where whole numbers are used: add is the sum only for numbers. If q is not one, add gives none, compare gives none, and case_of on something that is not an `order` gives none (sheet), so no yes. If n is not one, compare gives none likewise. Extra fields would be ignored.
After truth.0: n is not 3 times THIS q; nothing about whether n is a multiple of 3. After a stop: nothing about the claim.
Came: as predicted (<6,2> 114/8, <0,0> 88/4, <6,1> 93/6, <7,2> and <5,2> 114/8). Tries: 1.
Stops: to finish the proof I had to find on the sheet "If the subject isn't a case of the named choice, the answer is none." Without it one would think a non-number falls to the last branch.
Check told me: results yes; the proof no.

## Exercise 9
Predicted (before run): every number has at most b+2 digits; p = bits(4b+12).
Work <= 16 + 2*(5b+13+4p) + (4b+12+4p) = 14b + 54 + 12p. Construction <= (b+1) + (b+2) + 2 = 2b+5.
Why: the sheet's prices only grow when a or b grow, q+q has <= b+1 digits and 3q <= b+2, the 2m extra of compare is at most 2(b+2), and only the two adds and the compare build anything. b=3: W=156, C=11. b=7: W=224, C=19.
Costs predicted: <6,2> and <7,2>: 114/8; <7,7>: 128/11; <64,86>: 188/19.
Four runs do not prove it: there are infinitely many inputs and values of b; runs only sample them.
Came: <6,2> 114/8, <7,2> 114/8, <7,7> 128/11, <64,86> 188/19; no run stopped. All as predicted. Tries: 1.
Stops: the hint "You may use b + 2 for every number." If used for the two sums' own lengths too, construction is 2b+6 = 12 at b = 3, while the check says "160 and 11 is good enough". I used b+1 for q+q (the sentence before the hint allows it) and got 11.
Check told me: partly. It confirms the values at b = 3; it cannot tell me the formula is right for all b.

## Exercise 10
Claim: q and r are quotient and remainder of n by 3. Input <n,q,r>, three whole numbers; certificate q, r. Yes iff q+q+q+r = n and r < 3.
Predicted (before run), work/construction: <7,2,1> truth.1 178/13; <7,1,1> (too small) truth.0 139/9; <7,3,1> (too large) truth.0 152/13; <7,1,4> (sum right, r too large) truth.0 171/11; <7,2,1> with W=177: work runs out at main.yes, paid 177.
Proof of yes: truth.1 is formed only at main.yes, reached only if the first compare is equal (q+q+q+r = n) and then the second is "less" (r < 3). With whole numbers that is exactly division with remainder by 3, which has only one such pair. Input must be a tuple with at least three fields, each a whole number; a non-number makes add give none, so compare and case_of give none, never yes; extra fields are ignored. (r a non-number: sum is none, so no yes.)
After truth.0: this pair q,r is wrong; it says nothing new about n. After a stop: nothing.
Bound for numbers of at most b bits: work <= 23b+96+12*bits(4b+12)+8*bits(4b+16), construction <= 3b+10. For b=3: 265 and 19 (used as grants).
Came: 178/13 truth.1; 139/9, 152/13, 171/11 truth.0; with W = 177 stopped at main.yes, paid 177/13. All as predicted. Tries: 1.
Stops/doubts: a branch of `case_of` is itself a `case_of` here; no page says so or forbids it (only operands of prim, length, get are forbidden), and it ran.
Check told me: no outside check; only my own predictions and proof. My bound was tried at b = 3 only.

## Sentences of the exercises found wrong
None. Every stated result, row count and figure that I could run agreed (32/[0,0], the four `call` rows, three `get` rows, 16 other work, <7,7> at 128/11, 160/11 sufficient). The b+2 hint under exercise 9 is not wrong but can lead to 12 where the check names 11. The link to ANSWERS.md leads to a page that was left out on purpose.
