# 0298, permutations with inv = maj by cycle type: independent review

**Verdict: PASS WITH NITS.** The tables, method proofs, program and prices hold. One sentence of section 5 is false. The conjecture is now a theorem with a computer-assisted proof, which itself needs an independent reader.

**Use.** The counts n=1..9, the prices n=1..5 and PROGRAM.json can be relied on for the reference evaluator (Linux build). Not covered: a compiled image, other profiles, literature quotations I could not open.

Labels: runs and proofs below are INFERENCE unless marked. D(w) = inv(w) - maj(w), des(w) = number of descents.

## Correct first
1. REPORT section 5, "no simple direct-sum argument extends those subfamilies": false. D(s+t) = D(s) + D(t) - |s| des(t), so D(s)=0 and D(t)=|s| des(t) suffice.
   Smallest case with two moving cycles outside the report's families: 1 0 5 2 3 4, type (2,4), inv = maj = 4. For every m>=5 the m-cycle (1,...,m-4,m-1,0,m-3,m-2) has inv = m-1 and one descent, at m-3; placed after 1 0 it gives type (2,m).
   Repair: replace the sentence by this rule and the example.
2. REPORT section 5, conjecture. It is true (theorem below, pending review). Repair: cite the theorem, or at least add n=10..12 (no empty class).
3. REPORT section 4, input. "One admitted natural" is a condition on the caller. The program does not check it. Every tuple or case I tried is accepted and answered `option.0(<>)`, exit 0. Repair: say so in the contract. It never returned a false table.
4. REPORT section 4, contract. Say that `start_context` carries only the label of the program, so a record must be kept with its start document. Add the price of n=0: (190,18), 65 events, answer [([],1)].
5. REPORT sections 1 and 4, "NOT RUN" for the evaluator: superseded by the runs here. The native image stays NOT RUN.
6. REPORT section 4, day estimate: it is about events only. The record is about 3.6 kB per event: 163 MB at n=5, 976 MB at n=6. At the 7,300 events/s seen here a day reaches n=9, not 11. Repair: add this line.

## 1. Mathematics
- Interval cuts, rank method, its O(n^5) time and O(n^4) storage, the live bound (n+1)a_n, and F_{m,i}: I derived each before reading further (EXPECTED.md) and found no gap. 46 = sum_{m=0..8}(m+1) + 1 states; my own table also has 46.
- Separators: 03241 has inv 4, 14230 has inv 6, both maj 6 and type (1,1,3). 120 has (2,2), 201 has (2,1). Right.
- Families: (1,...,m-1,0) gives m-1 twice; reversal of 2k labels gives C(2k,2) twice. Right.
- The program argument (walk, remove, insert, bump, nonnegative subtractions) is right on naturals.

### Theorem: every partition of n>=1 is the cycle type of a permutation with inv = maj
Status: INFERENCE, computer-assisted, by this reviewer. PROPOSED for independent review. Finite check: support.py.
1. Fixed points put at the end change neither inv nor maj. The partition 1^n is the identity. So let all parts be >=2.
2. **Layer.** Let w be a word of 0..L-1 with cut a, and t a word of length N>=1. Write the first a letters of w, then t+a, then the rest of w; letters >=a of w get N added. Labels and positions of t match, so the cycle type is type(w) with type(t).
   Let c = number of letters >=a before the cut, A = 2c - (descents of w after the cut, one at the cut included when the first later letter is <a). Then D' = D(t) + A N - a des(t) + C and des' = des(t) + delta, with C and delta fixed by (w,a).
   Reason: each of the c high letters on the left and the c low letters on the right is inverted with all of t. Descents of t move by a, those after t by N. The two joints are descents exactly when the left letter is >=a, and when the right letter is <a.
3. **State.** Put x = N - 2 des and 2D = hN + z. The layer gives x' = x+L-2delta, h' = h+2A-a, z' = z+ax+2C-h'L. This does not involve N. The goal is h=z=0.
4. **Growth by 4.** Let the last cycle hold the least and the greatest label of t. Put a 4-cycle layer (1<=a<=3) round t, then exchange the values v,v+1 where the labels of layer and t meet. This merges the two cycles: length m becomes m+4.
   Only layers where the two positions are not adjacent are used. Then inv changes by exactly 1 (sign fixed by the side) and maj does not change. The merged cycle again holds both extreme labels.
5. **Order of building.** 2-cycles (one or two, then pairs), then one 3-cycle if their number is odd, then pairs of 3-cycles, then each m>=4 as a layer of length 4..7 (1<=a<L) followed by growths. Every partition with parts >=2 is reached.
6. **Finite check.** Let S be the set of states reached by a given build, inside a box (dropping states is safe). Steps are monotone in S.
   There is a core of 19 states for even N and 32 for odd N, each with a goal state, and every step except the single 3-cycle maps the core of one parity onto a set containing the core of the next. So a set containing its core stays good for ever.
   From all 8 starts, only 30 sets had to be explored, the core followed by the single 3-cycle included. Each holds a goal state. None stayed open and no cap was met. QED.
- Evidence: 3 s. Words were built by these steps for all 2,713 partitions of n<=20 and judged directly: 0 bad. The laws of steps 2 and 4 were measured on 29,900 random cases: 0 wrong.
- Plant: a growth that forgets the change of inv gives 425 wrong laws and 25 bad words of 271. It does NOT disturb "CHECK COMPLETE": that line rests on the laws, so read steps 2 and 4 first.

### Literature
- The network refused arxiv.org, oeis.org and the authors' pages. I had search extracts only, so full texts and page numbers are NOT CHECKED.
- Extracts support: Roselle's bibliographic data and Swanson's use of it; Gessel-Reutenauer's scalar product sentence; Shareshian-Wachs' maj/exc on fixed cycle type; Campion Loth et al. "explicit formulas for the first moments"; Baxter-Zeilberger's theorem; Garsia-Gessel's five statistics.
- A207018: title and the terms 1, 2, 4, 10, 28, 116, 576 are supported. The report's start "1,1,2,..." and the terms 3634, 26620 there are NOT CHECKED. My recurrence-free counts confirm the numbers themselves.
- Missing neighbours, seen in extracts: A207018 points to A195924, fixed points of Foata's bijection (each has inv = maj); Fulman on des, maj and cycle type.
- The report calls nothing new. My five searches found neither the refined counts nor the theorem. That is no proof of novelty.

## 2. Numbers
- cycles.c makes each permutation once from canonical cycles. All 96 class counts for n=1..9, the 22-row table in the report, and all prefix, cut and state counts agree (compare.log). The prefix counts come from a merged level-by-level tree. Totals also agree with Roselle's product for n<=7.
- Plants seen: weak descent weight, one point left out of inv (both from n=2 on), one changed table entry.
- 77 seven-cycles, 102 of type (1,6): right.
- Extension: n=10: 223,440 matches, 42 types; n=11: 2,100,964, 56 types; n=12: 21,888,712, 77 types. No type is without a match (cycles.log; 0.5 s, 5 s, 72 s).

## 3. Starts on the evaluator
- The contract suffices, together with one E3 example for the member names of `context`. My first start was admitted unchanged. Start size 20.6 kB.
- Both observers, n=1..5, grant exactly the price: result returned, table right. One less work: stop on work, at the last event. One less construction: stop on construction. 30 runs (starts.log). So the prices are exact on both axes.
- Events, W, C and all ten operation rows equal PRICES.json (rows.log); a price changed by one is seen.

| n | W, C | events | record, ordinary | seconds |
|---|---|---|---|---|
| 1 | 970, 84 | 262 | 0.8 MB | <0.1 |
| 2 | 3,196, 280 | 863 | 2.8 MB | 0.1 |
| 3 | 10,750, 939 | 2,847 | 9.2 MB | 0.4 |
| 4 | 41,862, 3,687 | 10,759 | 35.7 MB | 1.4 |
| 5 | 192,563, 16,972 | 47,098 | 162 MB | 6 |
| 6 (new) | 1,142,245, 100,779 | 269,286 | 976 MB | 37 |

- n=6: 116 matches in 11 types, equal to COUNTS.json; 374 events per permutation, in line with the report's 400.
- Other answers: missing W gives the pre-entry report missing-required-grant; a selected analysis gives structural-selection. Planted program (rank step 0 instead of 1) answers 1 match at n=3 instead of 4.

## 4. What the answer proves
- It proves: this program, on this input, ended within this grant with this table. That the table counts permutations is proved by the text, for naturals only.
- No input check. n=0 is right. Smallest wrong input accepted: the empty tuple, answer `option.0(<>)` after 27 events. Also (0,1), list.0, list.1(<>), order.1 and none itself (inputs.log). Reason: compare returns none on a wrong kind, and the analysis then selects no branch.
- The count cannot be checked from the final projection alone. The full record shows each accepted word, so "at least" can be checked from it. "At most" needs the argument that every cut is right and no branch is missing. The record names the program only by a label.

## 5. As a first public example
- Good: the question fits in one line, the program has 15 short definitions, the answer for n=4 can be checked by hand, and every number is reproducible.
- Weak: 67 kB of numbered sites are unreadable without the source form, which is only in e3_model.py. The report is dense. The record is large.
- Missing: a ready start document, the program in readable form, n=4 worked out with its ten words, the expected answer, and the input condition. I would show n=3 (2,847 events) or n=4, not n=5.

## Not run
Compiled image; private replay by a second evaluator; interruptions; n>=7 on the evaluator; full texts of the literature; the author's scripts (read only); a proof assistant check or second implementation of the theorem's core search.

## Lessons and new ideas
- Lesson: exact price plus one less on each axis settles a modeled price in three short runs.
- Lesson: a finite-state law for inserting a cycle turned a conjecture checked to n=9 into a proof.
- New idea (PROPOSED): give the program the word list for "at least" and the cut tree (306 nodes at n=5) for "at most"; then the record is a certificate a small reader can check.
- New idea (PROPOSED): the theorem's core (51 states) is a better Loom example: a small certificate for a statement about all n.
