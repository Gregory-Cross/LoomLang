# The definition questioned: three choices

Reviewer's report, 2026-12-23. The text reviewed is `text/EDITION.md` (L-a to L-f), a proposal.

**How the numbers were made.** INFERENCE. "Now" is `largest_alive` from the patched evaluator. Each program was also run with exactly that W, C and L (same answer) and with L one smaller (refused by L). The numbers for other rules come from a second counter that I wrote from the text (`lib.py`). Under the present rules it agrees with the evaluator on 25 written programs and 1,500 random ones, all with a finished result. 568 more random programs were refused before entry (sorted in a repeat of the first 300: always an analysis as a direct operand). Not covered: programs by rules (one run on the evaluator only), other endings of the run. Programs are in `programs.py`, tables in `table.txt` and `pairs.txt`.

**Words.** V, R, A = V + R, g, room, jump: as in L-c. w = 64 is the width of the numbers used; x comes from the document and costs 0. *Last read*: the last place in the text of an activation, on the path taken, where a name can still be read. *N* is the smallest limit under which a run finishes. *To fit* is to finish under the given L.

## 1. Choice (a): a name holds its value to the end of its scope

### 1.1 Smallest programs

| | Program | Now | A programmer expects | Under last read |
|---|---|---:|---|---:|
| a1 | `let a = x+1 in (a+1)+1` | **197** = 3w+5 | as without the name | 133 |
| a1' | `((x+1)+1)+1`, the same without a name | 132 = 2w+4 | 132 | 132 |
| a2 | `let a1 = x+1 in let a2 = a1+1 in … `, 4 lets / 16 lets | 263 / **1043** | about 2w | 135 / 147 |
| a3 | value moved: `let a = x+1 in let b = a in b+1` | 134 | 134. No fault: one value, two holders | 134 |
| a4 | `let l = build(20) in rev(l, ())`, rev jumps and adds 1 to each element | **365** | as a4' | 196 |
| a4' | `rev(build(20), ())` | 200 | | 195 |
| a5 | `map(build(20))`, `map(h:t) = (h+1) : map(t)` | **380** | one list, not two | 211 |
| a6 | `case some(x+1) of some(t) → (t+1)+1` | 197 | about 2w. The case itself goes (right), the payload stays (as a1) | 133 |
| a7 | each waiting call holds a dead tuple of 20 fields, n = 100 | **5401** | | 2728 |

*a1 is the minimal one: one let, three sums.* **Giving a name to an intermediate result changes the number by the whole value.** And a2 is ordinary straight-line code: there V reaches C (1024 = 1024), so the new limit says nothing that C didn't say. This is worse than the case the author shows (a7), since nobody would call a2 a strange program.

*a5 has no helper.* The author's remedy ("form t in a helper") doesn't reach a parameter. Any waiting call that was handed the rest of the list holds it until it returns, so the first call holds the old list while the new one is built. The way out is another algorithm, two reversals by jumps: N 200, W 3306 instead of 2797, C 499 instead of 393. For n = 5, 10, 20, 40 the pair (now, last read) is (89, 56), (180, 105), (380, 211), (818, 441).

*What the helper costs in a7.* `g(n) = length((n,…,n))`: N 1619 instead of 5401, W 31740 instead of 31640 (one per call), C the same. Leaving out the name without a helper: 3301.

*A hold that nobody can use.* In a definition by rules the parameters have no readable name (L-f), yet they hold to the end. `f(some(y)) = ()`, `main(x) = f(some(x))`: N = 10; when `()` is formed the dead case still counts 2. Small, but it is pure waste by the text itself.

### 1.2 Alternatives

| | Rule | a1 | a4 | a5 | a7 | Cost now | Cost later |
|---|---|---:|---:|---:|---:|---|---|
| S | end of scope (now) | 197 | 365 | 380 | 5401 | none | see 1.4 |
| R | last read by the text | 133 | 196 | 211 | 2728 | Text: three rows of L-b and one definition. Evaluator: one pass over each definition; releases at last reads, at the start of a branch, at a binding never read (about 15 lines in my counter). Compiled: the same points; a last read becomes a move, one retain and one release fewer. Proofs: V ≤ paid construction and "A doesn't grow between events" stay; "every reference has a place" stays, there are fewer | adding a read can raise N |
| Q | **not in the author's list:** end of scope, but at the Commit of an ordinary call the caller lets go of names that it can't read any more | 197 | 196 | 211 | 2728 | like R, but one release point per call and none inside branches. The Commit is there already | dead names can pile up only in the one running activation, so at most one value per binder of one definition, however deep the run |
| T | **not in the list:** a call in last place to another definition lets go of the names, but its room stays | 197 | 201 | 380 | 5401 | one more release point | doesn't help a5, a7 |
| M | **not in the list:** a second way of reading, `take a`, that ends the name | 133 if written | 196 if written | 211 if written | 2728 if written | a new form, a check that nothing reads after it, a change of every reader of programs | old programs keep their numbers for ever. Burden on the programmer. Values under M: INFERENCE from R, NOT RUN |
| E' | until the activation ends | ≥ S | ≥ S | ≥ S | ≥ S | simplest | worst. NOT RUN |

### 1.3 Two weak points in the author's reasons for S

1. "The text of E3 already names these releases." SOURCE E3-b and E3-c: the sentences quoted cover operands, the subject and a jump. I found no sentence in E3-a to E3-e that says when a let's binder is released if its body simply returns. So for lets, branches and parameters S is a new decision too.
2. "A build may let go earlier" (L-d, last lines) is true but nearly empty under S. INFERENCE: the build must still know V exactly at each check. Let t = (u, u′) be dead by its last read while u has another holder. When that holder ends inside the scope of t, V must still count u. So the build must keep t's ownership of u on the books until the scope ends. Reusing storage at the last read then needs a second set of owners. Under R the book and the storage end at the same point. This makes an optimization much harder, though not impossible; such a price should be shown to the owner.

## 2. Choice (b): a waiting call counts its room

### 2.1 Smallest programs

| | Program | Now | A programmer expects |
|---|---|---:|---|
| b1 | `main(x) = case x of true → x, false → (x, …, x)` with 20 fields, run on true | **22**, one check, nothing formed, W = 3 | 2 to 4 |
| b1' | the same, the tuple in a helper | 4 | |
| b2 | `main(x) = g(x)`, `g(x) = x` | 6 | 3, if a call in last place costs nothing |
| b3 | even/odd in last place, n = 10 / 100 | **75 / 983** | constant |
| b3' | the same as one definition with a flag, n = 100 | 26; W 8314 instead of 8112 | |
| b4 | recursion of depth 100 with a rare branch of 50 places that is never taken | **5932** | about 1100 |
| b4' | that branch in a helper | 1084; same W and C on this run | |
| b5 | recursion of depth 50 with 20 parameters | 2507 | about half: the arguments are counted in the caller's places and again as parameters |

*b1 is minimal: no call at all, two reads and an analysis.* The word "alive" is wrong for it: 22 is what is **reserved**.

*b3.* SOURCE, DESIGN §10.5: the stack promise "excludes calls between definitions" `[decided]`. So a compiled program does grow there, and the number 983 is honest. Of it, names already dead make up 573 (Q gives 410). Only the rest is stack.

### 2.2 Alternatives

| | Rule | b1 | b3, 100 | b4 | b5 | Cost now | Cost later |
|---|---|---:|---:|---:|---:|---|---|
| room | now | 22 | 983 | 5932 | 2507 | none | see 2.3 |
| none | V only | 0 | 576 | 576 | 240 | simplest | a run holds W/2 calls for 0. Breaks the purpose (I agree) |
| one | 1 for each open call | 1 | 678 | 678 | 292 | simple | the text chooses how much one call holds |
| **site** | **not in the list:** the running call counts its room; a waiting call counts 1 + the names and operands that wait at that very call. R* is the *largest* of these sums over the open calls, each taken once as the running one | 22 | 782 | 931 | 1436 | one number per written call besides the room. A frame remembers the old R*. Proof below | the rule is harder to see by eye; and it no longer bounds a machine stack (2.4) |
| all | a last-place call to any definition jumps; the room is replaced | 22 | 18 | 5929 | 2484 | widens "jump" in E3-c and DESIGN §10.5 | every compiler must then do it, or L is false for its stack |
| fill | the author's "every holder as it comes and goes", repaired | 2 to 4, NOT RUN | NOT RUN | NOT RUN | NOT RUN | every read gets a check | long records. But the stated reason against it is not decisive: a rule's choice can be prepaid at the call by adding the largest v |

**Why "site" needs the largest and not just the sum.** If a waiting call counted only what waits, then after a return the caller would count its full room again, and A could grow without any event that can be refused. With R* a return only removes sums from the maximum, so R* never grows at a return. A call grows it by max(0, new sum − R*). So "nothing between two events makes A larger" stays true.

### 2.3 Is the room worth its price?

The room can be off by a factor that the text chooses (b4: 6.4 against site). The helper removes b4 and b1 for free on the runs that don't take the branch. It doesn't remove b5.

### 2.4 The reason to keep it

A compiled definition normally has one frame of fixed size, for all branches. Then `stack bytes ≤ γ·R` holds with one constant γ for the room. For "site" and "one" it fails: in b4 a hundred frames, each large enough for the branch, are really there. If L should one day bound a stack, the room is the honest number. SOURCE, DESIGN list of later work: "a frame size fixed by the reference" `[proposed]`.

## 3. Choice (c): the check while the operands still count

### 3.1 Smallest programs

| | Program | Now | A programmer expects | Without dying operands |
|---|---|---:|---|---:|
| c1 | `(x+1)+1` | **132** = 2w+4 | w+4, if the sum is made in place | 68 |
| c3 | `compare(x+1, 1)` | 70 | 70 | 68 |
| c2 | loop `s(n, s) = s(n−1, s+1)`, three turns, 64-digit s | **142** | about w | **142** |

*c1 is minimal: two sums, no name.* It is also a fair number: in general both numbers do exist for an instant.

**c2 is the finding: changing (c) alone doesn't help the loop at all.** The operand is only a second holder; the parameter s holds the old number until the jump. Last read alone gives 141, the two changes together 79. So (c) can't be judged without (a), and today the reason that a loop needs 2w is (a) *and* (c). The author's table doesn't say this.

Only add, sub, compare and length are touched. A tuple or a case contains its operands, so nothing dies there. In 1,500 random programs only 35 had another N.

### 3.2 Alternatives

| | Rule | c1 | Cost now | Cost later |
|---|---|---:|---|---|
| with | now | 132 | none | see 4 |
| without | check V + R + g − (what dies with the operands) ≤ L | 68 | the evaluator must find what dies before it decides; for length of a large tuple that is a walk through it | the promise "storage never above L" becomes "never above 2·L" |
| both shown | check as now; the fragment also gives the amount after the event | 132, and 68 shown | one member per LiveCheck | none for fitting; records change once |
| two limits | one for the amount between events, one for a single event in flight | 68 and 64 | a fourth grant | more to explain than it is worth |
| workspace too | g also counts the scratch space of an addition | > 132, NOT RUN | a table of scratch sizes fixed by the reference | the way back is safe, the way there isn't |

INFERENCE, the factor two: let N′ be the number without dying operands. At a quote everything dead is gone, so A ≤ N′. The new value counts after its event, so g ≤ N′. Hence N ≤ 2·N′. Checked on all 1,500 random programs; c1: 132 ≤ 136.

## 4. Which change can be made later

**Rule.** Two counts A and A′ for the same run (same events, same W, C). If at every checked event the amount asked for by A′ is at most that asked for by A, each run that fits under A fits under A′: every check that passes, passes again. For the way back one program with N′ < N is a counterexample: give it L = N′. Each "breaks" below was run on the evaluator with that L and was refused.

| Pair | This way is safe | The way back breaks |
|---|---|---|
| S → Q → R | yes: the holders become fewer at every instant | a1 with L = 133; a5 with L = 211 |
| room → site | yes: a waiting call's names and operands have places in its room, so R* ≤ R | b4 with L = 931 |
| room → one, or none | yes: a room is at least 1 | b1 with L = 1 |
| self jumps → all last-place calls jump | yes: names go earlier, rooms are replaced | b2 with L = 3 |
| with → without | yes: something is subtracted | c1 with L = 68 |
| values of the document 0 → counted | **no** | (counting → 0 is safe) |
| equal contents twice → once | yes | `(x+1, x+1)`, by the rule. NOT RUN |
| call free in C → call pays its room in C | **no**: b2 finishes with C = 0 | (paying → free is safe) |

In the random programs N under each milder rule was never above N now. R was strictly smaller in 738 of 1,500, Q in 542, site in 1,460.

**All three choices are at the strict end.** So for *fitting*, each can be relaxed later without harm. That is the best argument for the draft. But fitting isn't all:

1. *Records.* With each pair, `values` or `rooms` of LiveChecks and `largest_alive` change. For runs that fit both times, events, names, W, C, answers stay. Runs that L refused can now go on. So it is always a new edition and new expected records.
2. *Limits people wrote.* They become loose, never too small.
3. *Builds.* **The author's row 1 leaves this out.** A bound "bytes ≤ α·V" proved for a build that releases at the end of a scope is false under R: the build then holds more than is counted. The same for (c), by a factor two, and for room → site with fixed frames. So relaxing is safe for programs and not for a build's memory claim. The first work that depends on it is the compiled runtime's release points. After those are written, (a) is no longer cheap.
4. *Row 2 of the choices says "large" for any change.* For room → site it is no larger than row 1.

## 5. The other seven rows of OWNER-CHOICES

| Row | Judgement |
|---|---|
| 3 "never more than C" | Right to keep the price and give up the claim. Better wording: state the true one, A ≤ C + ρ·W, as *the* claim. "Pays its room in C" also stops programs that finish with C = 0 (b2) |
| 5 order W, C, L | Right. The size of a sum is known only after W; C before L keeps E3's refusals as they are |
| 6 L is missing | Right. What is missing is a tool, not a rule: it prints C + ρ·W, a limit that never refuses |
| 7 document values | Right to count 0, but a list moved from the program into the document becomes free. Better option: also show the size of the document once in the last line. Then a reader can add it, and no L shifts |
| 8 equal values twice | Right |
| 9 largest amount in the last line | Right, but show the two parts V and R at that event as well. b1 shows 22 with nothing alive; one number hides that. In a run refused by L it is the largest amount *granted*, not the amount needed; the text should say so |
| 10 L in a refusal by W or C | Right to leave out |

**Rows that are missing.** (i) Which calls are jumps: only calls to oneself; even/odd grows (b3). It follows from DESIGN §10.5, but the owner should see the price. (ii) That a binding of a rule definition's parameter holds though it is unreadable. (iii) That one place of a frame costs the same as one binary digit. That is consistent with C, where a slot costs 1, but the sum V + R is then not proportional to bytes.

## 6. My lean

**(a) Change, to R, last read by the text; Q if R is too much for this edition.** Reasons: a name shouldn't cost the value (a1); plain straight-line code makes L equal to C (a2); map can't be repaired by a helper (a5); and it is cheap only before the runtime's release points exist. With R, naming an intermediate that is read once costs one place (133 against 132).
*Best argument against:* S → R never hurts a program later, S can be seen by eye, and under R somebody who adds one harmless read, say for a trace, can push a program over its limit far away from that read. Who follows this argument should keep S and write down the trigger: "decide again before the first release point of the compiled runtime is written".

**(b) Keep the room, change the wording.** Say "reserved" for R and "alive" for V, and show both parts in the last line. Name "site" as the known milder rule.
*Best argument against:* b4 and b5 count places that never hold anything, by a factor that the text chooses; the owner prefers exactness, and "site" is exact for the calls that wait. A bound on a machine stack is not claimed by this text at all.

**(c) Keep.** It is the amount that exists, it is at most twice the other number, and alone the change wouldn't help a loop. Add the sentence that (a) and (c) together make the 2w of a loop.
*Best argument against:* a build that owns the number alone can add in place, so for `s := s+1` it never has both; under R and "without" the loop needs 79 instead of 142.

## 7. Questions for the owner (draft)

1. **How long does a name keep its value?** Today's draft: to the end of its scope, so naming a result can raise the memory a program needs by the size of that result. The other rule lets go after the last place where the name can be read. I recommend the other rule, and deciding it before the compiled runtime is written, because later it costs that work again.
2. **What does a waiting call count?** The draft counts all the room that its text could ever need, also for branches that don't run. The milder rule counts only what is really waiting; it is more exact, but can't bound the stack of a compiled program. I recommend the draft's rule, with the word "reserved".
3. **While a new number is made, does the old one still count?** The draft says yes, since for a moment both exist. The other answer allows up to twice the limit for that moment. I recommend yes.
4. **Two definitions that call each other in last place: may they use more memory with each turn?** You decided that only a call to oneself is free on the stack, so in the draft even/odd grows and a loop doesn't. The programmer can join the two definitions into one. I recommend to keep that, and to say it openly.
5. **Should the last line of a record show one number or its parts?** One number hides whether values or waiting calls used the memory. Three numbers (values, reserved room, size of the document) let a reader see it at once. I recommend the parts.
