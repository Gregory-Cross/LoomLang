# Walk

## Ex 1
Prediction (before run): result 5; inputs 2 and 2 bits, result 3 bits; add = 29 work / 3 constr; whole run 32 / 3; grant set 32/3.
## Ex 2
Prediction: 2->6, 6->6, 9->9. Sites: test, x1, s1, compare; then low (literal) for 2, high (local) for 6, 9. Price input 6: 40 work / 2 constr. (also 2: 29/2, 9: 35/2)
Came: 6/6/9; paid 29/2, 40/2, 35/2. All as predicted, 1 try.
## Ex 3
Prediction: 0->0, 1->1, 3->6. Input 3: 4 paid call events (main->sum, then sum(2), sum(1), sum(0)), plus the separate entry of main.
Came: 0, 1, 6; call lines in input 3: main.go, sum.rest x3 = 4; main itself is "entry". As predicted, 1 try. Terminates: n drops by 1 each call and compare equals 0 at n=0.
## Ex 4
Prediction: empty->0, <2,5,2>->9, <1>->1; get visits for <2,5,2>: 3.
Came: 0, 9, 1; 3 get lines in the second run. As predicted, 1 try.
## Ex 5
Prediction: (W31,C3): add asks [29,3], deficit [1,0], paid [3,0]. (32,2): asks [29,3], deficit [0,1], paid [3,0]. (31,2): asks [29,3], deficit [1,1], "work ran out", paid [3,0].
Came: stops work / construction / work at main.sum, deficits [1,0],[0,1],[1,1], paid [3,0] each. As predicted, 1 try. Deficit is what is missing, not paid. "private-event" is not a word in the pages; found it as the second-to-last record line, "kind":"private-event". The same line also shows "requested":[29,null] inside a fragment next to [29,3], not explained.
## Ex 6
Prediction: option.1(7)->7; none->0; 7->0. Without rule 2: plain 7 -> No rule fits (failure), call paid; option.1(7)->7.
Came: 7, 0, 0; without rule 2: 7 -> failure "No rule fits" with paid 3 (call paid); option.1(7) -> 7. Catch-all first (extra copy): option.1(7) -> 0, as the first rule takes anything. 1 try each. Had to rename locals when swapping rules (r0/r1 go by position).
## Ex 7
Prediction: <6,3> truth.1; <6,2> truth.0; <7,3> truth.0. <6,2> false says nothing about 6 being odd: only q=2 was rejected (q=3 works).
## Ex 8
Prediction: <6,2> true, <6,1> false, <7,2> false, <0,0> true.
Came: truth.1 / truth.0 / truth.0, 1 try. Price (not asked) 80/5 each.
Came ex8: true, false, false, true; 1 try.
Proof: (1) n and q are fields 0 and 1 of the input, two whole numbers by assumption. (2) add is exact on whole numbers, so sum = (q+q)+q = 3q. (3) The true literal is reached only in the order.1 branch, i.e. sum = n. (4) So a true answer means n = 3q: q witnesses that n is three times a whole number. On false: only this q fails. On stopped: nothing is concluded.
The check (four cases) told me the outputs were right, but not whether my written proof is.
## Ex 9
Prediction: fixed 16 work, 0 constr. q,n <= b bits; q+q <= b+1; +q <= b+2.
add1 <= 5b+3+4bits(4b+4); add2 <= 5b+7+4bits(4b+6); compare <= 4b+12+4bits(4b+12); construction <= (b+1)+(b+2)+2.
W(b) = 14b+38+4[bits(4b+4)+bits(4b+6)+bits(4b+12)], C(b)=2b+5. b=3: 140 / 11.
Predicted actual pairs: <6,2> 114/8, <7,2> 114/8, <7,7> 128/11.
Came: 114/8 true, 114/8 false, 128/11 false; all within 140/11 and exactly as predicted; 1 try. Three runs don't prove the bound: it covers every pair of b-bit inputs, and the proof is the monotone price formulas.
## Ex 10
Property: n divided by 3 has quotient q, remainder r. Input <n,q,r>, three whole numbers (assumed).
Prediction: <7,2,1> true, 178/13; <7,1,4> false (r too big, though q+q+q+r=7), 45/2; <7,2,2> false, 179/14; <7,2,1> with W=177 (C=13): stopped work at final literal, deficit [1,0], paid 177/13.
Came: true 178/13; false 45/2; false 179/14; stopped work at main.t, 177/13. All as predicted, 1 try.
Proof: (1) n, q, r are the three fields, whole numbers by assumption. (2) true is reached only if compare(r,3) is order.0, so r < 3, and then compare((q+q)+q+r, n) is order.1, so 3q+r = n. (3) Division with remainder is unique, so q and r are the quotient and remainder of n by 3. (4) false: this certificate is wrong (it says nothing else about n); stopped: nothing is known.
Price bound, all three at most b bits: fixed 25; r<3 test <= b+6+4bits(2b+8)+2max(b,2); adds <= 5b+3+4bits(4b+4), 5b+7+4bits(4b+6), 5b+11+4bits(4b+8); last compare <= 4b+13+4bits(4b+10); construction <= 3b+10. At b=3: 227 / 19. Missing premise: the input's shape, and b.

## Per exercise: did the check tell me I was right?
1 yes (result and zero left). 2 results yes; the price had no expected value, only the record confirmed it. 3 results yes; the call count had no expected value. 4 results yes; visit count no. 5 yes for the axes; deficits and totals had no expected values. 6 yes. 7 yes for results; the "why" had no model answer. 8 results yes; four cases cannot check the written proof. 9 only "returns under the bound", which any generous bound passes; nothing tells a sloppy bound from a good one. 10 self-chosen.

## Friction (places I stopped, guessed, or met other words)
- Ex1 header: "change the key if you rename them". "key" is not on the pages; the sheet says of batch and start "together they name the run". Guessed key = batch/start (the runner script shows it).
- Ex2 hint: "the else is a continuation, not an additional operation". "continuation" is not on the pages; the sheet calls it "the last part".
- Ex3: "Count the initial main call separately." The record has no call for main: it is an "entry" step. Also the call from main is at site main.go, a name I chose.
- Ex3: "not an imperative loop or a replacement of the current call". "replacement of the current call" is not explained; I ignored it.
- Ex4 hint: "distinct child sites". "child" is not on the pages; read it as operand sites.
- Ex5: "Read the last private-event line." No page has "private-event". RECORD says "one line for each priced step ... then one line for the ending", so "last private-event line" had to be found by opening the file: second from the end.
- Ex5: "the three stop axes": "axis" is a record word the pages do not use (they say an allowance ran out).
- Ex5: the same record line holds "requested":[29,null] inside a fragment and "requested":[29,3] outside. No page explains the null.
- Ex5: "Then restore the ample allowances." Exercise 1 prescribed exact ones, not ample ones; did nothing.
- Ex6: "ends with failure" (sheet: "`failure`"), the runner prints "No rule fits". MESSAGES table links them, fine after a moment.
- Ex6: variables are named by rule position (r0, r1), so swapping rules means renaming locals. The sheet's table implies it but does not warn.
- Ex7: the let is itself a site, and its name is both the site and the local (main.n). The sheet's one line "B, in which this site's name stands for A" is the only teaching; no page has a let example. Guessed; worked first time.
- Ex7: that the branch of a case_of may itself be a case_of (used in ex10) is not said; WRITE only says where it cannot be. Guessed; worked.
- Pages link to a website; used the local files.
- I made the start files with a small generator script from first.json, not by hand, so I met no refusals and did not exercise the messages page.
- No start was refused; every exercise ran as predicted on the first try.
