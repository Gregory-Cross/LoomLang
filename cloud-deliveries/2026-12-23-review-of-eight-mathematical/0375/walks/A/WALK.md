# Walk through the ten exercises

Files: `exNN_*.json` (starts), `rec_*.jsonl` (records), `predictions.txt` (written before the runs), `mk.py` (writes the starts).
"Tries" counts starts that had to be corrected. The starts were written in one go by a small script, and all predictions before the first run. Nothing was refused. So I never met the messages page in use. A person typing JSON by hand would meet it more.

## Before exercise 1
- "All tasks use the draft a3b-pair profile, plain starts copied from first.json." "plain start" isn't on the pages; I guessed "an ordinary start file".
- "Use either the route in Run it or the Linux reference record for final prices." I had to read it twice: the second is also a route in Run it.
- The direct command writes `./evaluator` and `my.json`; it says nothing of where the evaluator is (the folder that `build` made). It prints no summary, only the record.
- "Read each record before overwriting it." No name scheme or copy command is given; with about 30 runs that is tedious.
- "sample ample allowances W10000/C1000" was enough everywhere.

## 1. Say the price first
Predicted: 3 + 2: a = b = m = 2, p = bits(12) = 4, 29/3; whole run 32/3; result 5. Came: exactly that, nothing left. Tries: 1.
Friction: "predict ... the bits of inputs/result, the actual price": "actual" for a predicted price is odd. "3" also has to replace "five" (or stand beside it); not a problem.
Check: strong. Zero on both allowances proves the price, not only the answer.

## 2. Only one branch
Predicted: input 6: 40/2; also 2: 29/2 and 9: 35/2. Came: the same; results 6, 6, 9. Tries: 1.
In each run: entry, two reads, one compare, one read. Same count, other prices.
Friction: "Given: a unary main": "unary" isn't on the pages (one parameter). "the else is a continuation, not an additional operation": "continuation" is new; the sheet says "last part". "Count which sites run": count or name? For input 6 the pool already has the value, so the input is `six` itself; the pages say it, the exercise doesn't recall it.
Check: results only. No price is given for input 6, and it doesn't say that the record's total is the judge. Input 6 also gives 6 from the wrong branch; only the record shows which one ran.

## 3. A loop with a base
Predicted: 0, 1, 6; four calls paid for input 3. Came: the same (30/2, 107/6, 276/18). Tries: 1.
It ends because n falls by 1 per call and 0 is the base.
Friction: "Count the initial main call separately." Unclear: the `entry` line, or the `call` at main.go? I read: 1 from main + 3 from sum = 4 `call` lines, and `entry` isn't a call. The expected number isn't given, so I can't tell whether I counted as meant. "an ordinary returning call" is explained only by what it is not. In the record all the additions come at the end; the text prepares for that, good.
times.json is nearly the answer, so this is easy.
Check: results yes; the count no.

## 4. Go through a tuple
Predicted: 0, 9, 1; three gets. Came: the same (33/3, 325/30, 118/8). Tries: 1.
The two fields 2 are read at positions 0 and 2.
Friction: "Use the existing empty tuple if present." There is none in first.json; the form `["tuple", []]` is on no page that I had read as such ("names of pool entries, perhaps none"); I guessed it, and it worked. For ⟨1⟩ the field must be the pool name `one` that the loop already uses. "distinct child sites": "child" isn't a word of the pages (they say "parts").
Check: results yes. The count 3 isn't stated. "9" comes out right also if a loop starts at the other end.

## 5. A proper stopped ending
Predicted: last request 29/3 each time; missing [1,0], [0,1], [1,1]; paid 3/0 each. Came: the same. Tries: 1.
Friction, the most of all:
- "Read the last private-event line." The words are on no page. They are the value of `kind`; the line is the last but one. The table script doesn't print the missing amounts, so I had to open a very long line and search for `deficits`.
- "in this example construction is known even if work stops before digit access." I didn't understand it. "digit access" is on no page. The guess: normally the length of the result isn't known without reading digits. It leaves open what `deficits` would hold in another example. RECORD.md shows only one stop.
- "Then restore the ample allowances." Which ones? Exercise 1 had exact ones; I took 10000/1000.
- "three stop axes": "axis" isn't on the pages. The record has it as a member.
- "deficits are missing amounts, not debits": "debit" only occurs on the pages as a member name.
Check: good for the order of the stops (the runner prints it); the missing amounts aren't in the check.

## 6. First matching rule
Predicted: 7, 0, 0 at 4/0; without the second rule plain 7 ends "No rule fits" with 3/0 paid. Came: the same. Tries: 1. I also ran the catch-all first: option.1(7) gives 0.
Why: rules are tried in order and `var` takes anything, so the first always wins.
Friction: "plain 7 ends with failure": the runner prints "No rule fits:". The sheet does link the two, in one sentence. "none → 0": none is `["case","option",2,0,"empty"]` in the pool; I had to put it together from the table and "None is option.0(⟨⟩)". "remove any site only that rule used" helped.
The copy keeps `selection` on a site that no longer exists; the pages say that this is allowed, and it is.
Check: complete.

## 7. A certificate, not a search
Predicted: true, false, false; I also wrote 89/5 for ⟨6,3⟩. Came: true, false, false; 80/5. PRICE MISS (not asked for): I took q = 3 as three bits; it has two, so q+q costs 29, not 38. The slip that the sheet warns of ("not the numbers themselves"). Tries: 1.
Why the middle one says nothing about 6: only q = 2 failed; q = 3 works.
Friction:
- "Use pool values truth.1(empty) and truth.0(empty)": this mixes the way results are written with a pool name. The pool form needs the count: `["case","truth",2,1,"empty"]`.
- "using two lets": no page has a worked let (no-solution.json, 573 lines, does hold some; no page points there for it). I had to join "B, in which this site's name stands for A" with `d.s` in another table, and guess that the second let is the B of the first, and that a `case_of` may stand there. A small example would end the doubt.
- "returning a pool literal is cheaper than constructing an equal case" is true (1 against 1 + h + 2 and 2 construction), but looks like a condition.
Check: results yes. That lets were used isn't checked.

## 8. Why a yes is right
Predicted: true 114/8, false, false 114/8, true. Came: the same (also 93/6 for ⟨6,1⟩, 88/4 for ⟨0,0⟩). Tries: 1.
Proof: (1) n and q are the fields at 0 and 1, both whole numbers by assumption. (2) The adds are exact, so s = (q+q)+q = 3q. (3) true is returned only in the branch for order.1, so s = n. (4) So n = 3q for this q: a yes is right.
False: this q isn't a third of n; nothing about other q. Stopped: nothing at all.
Friction: "Check that the comparison only returns true on equality": the comparison returns `order.1`, not true; the program returns true. "admitted input" and "witness" aren't defined ("certificate" was used up to here; they seem to be the same).
⟨0,0⟩ needs `["zero","zero"]`; one entry `zero` serves as index, n and q.
Check: results yes; nothing to compare the proof with. No model proof, so I don't know whether mine is what was wanted.

## 9. Give a bound before running
Fixed: entry 1, two gets 5 each, four reads, one literal = 16. The adds: 5b + 3 + 4·bits(4b+4) and 5b + 7 + 4·bits(4b+6); the comparison: 4b + 6 + 4·bits(4b+8).
Bound: W(b) = 14b + 32 + 12·bits(4b+8), C(b) = 2b + 5. For b = 3: 134/11.
Predicted: 114/8, 114/8, 128/11. Came: the same, all three returned under 134/11. Tries: 1.
Three examples prove nothing for the other 61 inputs with b = 3, nor for other b; the bound needs the argument by widths. (I did compare it with the sheet's formulas for all inputs with b = 1 to 7: it holds.)
Friction:
- The big step of the set: from single prices to a formula with bits() inside. No page has an example of a bound.
- The extra 2m of the comparison needs the case "same number of bits"; there m ≤ b, because n has at most b. The hint "Use the larger bound for all" avoids that at a small cost.
- "local input + literal index + get" is 5 each. The sum 16 is never given to check against.
- "Give any justified finite pair of allowances as a formula of b": a pair isn't a formula; two formulas are meant.
Check: weak. A normal ending under a far too big or an unjustified bound looks just the same. A sample answer is needed.

## 10. Write a checker of your own
Mine: input ⟨t, m, k⟩, "m is the largest field of t, and it stands at k". Numbers only. main compares field k with m, then `walk` goes through all positions and answers false at the first field above m.
Predicted, t = ⟨2,5,2⟩: (5,1) true at 382/29; (6,1) false; (2,0) false; (5,3) none, not false; (5,1) with W 100 stops. Came: all the same, 382/29 exactly; the stop at walk.test2 after 97/6. Tries: 1.
Proof: when walk is called with i, all fields before i are ≤ m. True at i = 0; each new call comes only after field i ≤ m. The yes comes only at i = length. So all fields are ≤ m, and m is one of them, by the first test.
Rejected: this pair m, k is wrong; the maximum stays unknown. None: the shape is wrong or k is outside. Stopped: nothing.
Bound, L fields and m of at most b bits, k of at most c bits, l = bits(L):
W ≤ 24 + c + K + 3 + (L+1)(5l + 7 + 4P) + L(6l + 13 + K + 4P), with K = 4b + 4 + 4·bits(4b+4), P = bits(4l+4); C ≤ 2 + (2L+1)(l+2).
Here (L = b = 3, c = 1): 427/30, against 382/29 paid.
Friction: "explicit meaning of yes, wrong witnesses you can design, affordable inputs and a short paper proof" is a dense sentence for a first own program. Nothing says that a wrong position gives a third answer (none), neither true nor false: "Say what you don't know if a certificate is rejected or allowances run out" names only two. The sheet does have the facts; it takes thought to join them. "or note the missing premise": premise of what?
Check: only my own expectation. No sample, no list to tick off.

## Overall
- The sheet was enough to say every price I tried beforehand, to the last unit, but for my own slip in 7.
- Where I leaned on prior practice with programs: recursion, let, invariants. A person who reads "a little Python" would likely stop at 5 (words), 7 (let) and 9 (the bound).
- Words used but not on the pages: unary, plain start, continuation, child site, axis, private-event, digit access, witness, admitted input, returning call.
