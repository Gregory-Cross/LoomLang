# 0375: ten exercises with worked answers

## Verdict: RETURN

The answers are right. The exercises are not yet: the checks of exercises 7 and 8 pass a program that says yes to a false claim.

Smallest example. In exercise 7 a reader may write `["case_of", "test", "order", [[0, "no"]], "yes"]`, in the form just learned in exercise 2. That program says yes whenever n is *at most* 2q. It gives the asked answer for ⟨6,3⟩, ⟨6,2⟩ and ⟨7,3⟩, and `truth.1(⟨⟩)` for ⟨5,3⟩. In both wrong inputs 2q is less than n; no input has it larger. The same change passes all four inputs of exercise 8 and says yes to ⟨5,2⟩. These are the two exercises about why a yes can be trusted. Two more inputs repair it (SOURCE: box.log, reference evaluator and e3.py).

With `patches/exercises-and-answers.patch` I know of no open fault. The patched pages are mine, so another reader should look at them.

## What can be relied on

- SOURCE: all 34 answers: ending, result, work, construction. Hand formula, e3.py and the reference evaluator agree with each other, and with every price in the tables (prices.log). The recurrences for exercises 3 and 4 and all partial prices in the text are right.
- SOURCE and INFERENCE: the grant 160 / 11 covers all 64 pairs with b = 3. The greatest price there is 128 / 11, so the 11 is exact and the 160 is 32 too high. The formula is right for every b: each price is taken at its greatest width, b + 2. The tighter 156 is right too.
- The bound for the total checker in exercise 10 is right, for its stated shape.
- The four-line proof in exercise 8 and the induction in exercise 10 are right for the stated inputs.
- "A rejected certificate doesn't make the claim false" is right and well shown in exercise 7.

## Findings

1. **Exercises 7 and 8 pass a wrong checker**: above. Add ⟨5,3⟩ and ⟨5,2⟩.
2. **Exercise 4 passes a program that never reads a field.** The length times the length gives 0, 9, 1 for ⟨⟩, ⟨2,5,2⟩, ⟨1⟩. It gives 1 for ⟨5⟩. Add ⟨5⟩ → 5.
3. **Exercise 6 passes the constant 7** for `option.1(7)`. Add `option.1(5)` → 5.
4. **Exercise 9 passes any large grant**, also one with no reason. Both fresh readers said so. Give a yardstick: 16 work for the fixed steps, 128 / 11 as the least possible bound for b = 3, and one input for another b. ⟨64,86⟩ is a dearest one for b = 7: 188 / 19, grant 232 / 19.
5. **Exercise 5 can't be followed from the pages.** "Private-event line", "stop axis" and "digit access" are on no page. "Restore the ample allowances" contradicts exercise 1, which used exact ones. The answer mentions a "Quote fragment"; what a reader sees is a second `"requested":[29,null]` in the same line.
6. **Exercise 3 contradicts Write a program.** The page calls the same form (times.json) a loop; the exercise says "not an imperative loop". "Count the initial main call separately" can be read in two ways: the record shows `entry` for main and four `call` lines.
7. **Exercise 10: the worked example isn't what the exercise asks for.** It wants a certificate, and what a rejection leaves unknown. In the example the claim is computed anew, so a no does settle it. The answer should say so.
8. **Other shapes.** For the checkers of 7, 8 and 10 a yes also comes for a tuple with extra fields: ⟨6,2,0⟩ in exercise 8. The answers limit themselves to the right shape, so nothing is false. Naming the example helps.
9. **Words and links.** Not on the pages: unary, continuation, child site, witness, admitted input, key, debit, handle. "Construction-only refusal" is used for a stop, but *refused* means a start that never ran. "Failure" is `No rule fits` on the screen. The direct evaluator command works, but the pages teach the script. All page links go to one commit of a branch, not to neighbours.
10. **Missing help.** No page has a worked `let`, which exercise 7 needs. The counts in 3 and 4 have no expected number.

The order of learning is good, and nothing else is needed that the pages don't teach. Exercises 2, 3 and part of 10 repeat ideas at the end of Write a program; that does no harm.

## The two fresh readers

Both solved all ten at the first try, with no start refused. One price was missed: 89 / 5 for 80 / 5 in exercise 7, bits(3) taken as 3. (SOURCE: walks/A and walks/B.) Both wrote their programs with a script, so they didn't test what typing JSON by hand is like.

| Friction | Settled by |
|---|---|
| strange words; "ample allowances"; "initial main call"; which command | the patch |
| counts in 3 and 4; no way to judge the bound in 9 | the patch: numbers in the check |
| price in 2; missing amounts in 5; proof in 8 | the patch: the exercise says what to compare or what the proof must name, and the answers have it |
| no worked `let` | the patch, as an example in exercise 7. It belongs in the sheet, under "Names in `local`". If it goes there, drop it from the exercise. |
| the table doesn't show missing amounts | newcomer pages: `read_record.py` could print `deficits` on a stop |
| `requested` stands twice in a record line, once with null | newcomer pages: one sentence in Read a record |
| `r0`, `r1` count positions, so swapped rules need new names | the patch, in a hint; the sheet could say it too |
| a `case_of` or `let` may stand inside a branch or a `let` | newcomer pages: one sentence in Write a program; the patch says it for `let` only |

## The patches (PROPOSED)

- `patches/exercises-and-answers.patch`, against the author's folder: both pages rewritten in the words of the newcomer pages, and five new starts. The author's 34 starts are unchanged. It applies cleanly to a copy of the tree.
- `pages/docs/start/`: the two corrected pages in full. The folder `starts/` goes beside them, as `docs/start/starts/`.
- `patches/newcomer-pages-link-to-them.patch`, for the newcomer pages: one link each in README.md and WRITE.md.

With both in a copy of the clone all 173 relative links resolve (SOURCE: that branch's own link check).

## Coverage

| What | Box | Count | Seen to fail |
|---|---|---|---|
| Author's starts: hand, e3.py, reference, page | all | 34: 29 results, 2 work stops and 1 construction stop in exercise 5, 1 work stop in 10, 1 no rule | hand price + 1: faults |
| The same for the corrected pages | all | 39: 34 results, 4 stops, 1 no rule | a wrong price of mine for ⟨5⟩ was found this way |
| Browser's evaluator, same price | the 39 starts | 39 | not planted |
| Exercise 2 | x 0..2999 | 3,000 | |
| Exercise 3, sum and price | n 0..300 | 301 | |
| Exercise 4, sum and price | length 0..4 over 0,1,2,3,4,7,8 | 2,801 | |
| Exercises 7 and 8: yes exactly for the right q, and the price | n 0..199, q 0..99 | 20,000 each; yes 100 and 67 | wrong programs below |
| Exercise 9, bound | all pairs, b 1..7 | 21,844, no stop | W 127: 8 of 64 stop; C 10: 16 of 64 stop |
| Exercise 9, hand formula, q = 2^b − 1 | b 1..599 | 599 | |
| Exercise 10, bound, answer and price | all fields and n: b = 1, j 0..7; b = 2, j 0..5; b = 3, j 0..3 | 510 + 5,460 + 4,680 | |
| Wrong kinds, each program | numbers, cases, tuples up to length 3, nested | 705 each: always a result; a yes on another shape only with extra fields | |
| Wrong programs against the exercises' own checks | 7 programs, 2 right ones as controls | 5 pass wrongly (7 twice, 8, 6, 4), 2 are caught | |

Belongs into the tests: ⟨5,3⟩, ⟨5,2⟩, ⟨5⟩, `option.1(5)`, ⟨64,86⟩.

Run: `LOOM_EVAL=… python3 prices.py FOLDER`, `box.py FOLDER`, `new_starts.py FOLDER/starts`, `pages_check.py CLONE BUILD`, `node browser.cjs CLONE STARTS`.

## NOT RUN

- The page itself in a browser window; only its evaluator was run.
- Corrected pages with a fresh reader. No human has tried either version.
- The author's scripts, and the archives of the author's five simulated readers. Their times and counts are author evidence.
- A machine-checked proof of any bound: beyond the boxes they rest on the argument by widths.

## Addendum by the lead reviewer

SOURCE. A third fresh reader did all ten from the *corrected* page, without the answers: every result and every predicted price right at the first try, no start refused (walks/C). Two sentences were still unclear, the hint of exercise 9 and the word `fragments` in exercise 5. Both are reworded in the page and in the patch, which still applies; nobody has read those two sentences since. Left to the newcomer pages: what `held` and `payload` mean in the message `No rule fits`.

I reproduced finding 1 by turning the branch round in a fresh reader's program: ⟨6,3⟩ yes, ⟨6,2⟩ no, ⟨7,3⟩ no, and ⟨5,3⟩ yes, which is wrong.

**Verdict of the lead reviewer: PASS WITH NITS**, in place of RETURN. No answer and no price is false, and the page itself says that a check isn't a proof. But the page should be published only with the patch.
