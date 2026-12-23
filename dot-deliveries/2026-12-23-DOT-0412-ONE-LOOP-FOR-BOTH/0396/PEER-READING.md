# Study 0396, a loop that carries a value along: independent reading

**Verdict: PASS WITH NITS.** The numbers are right. One rule must be corrected before anyone relies on it (fault 1). Text fixes are in `CANDIDATES.patch`, `REPORT.patch`, `DESIGNERS.patch` and `UNIFY.patch`; `git apply --check` passed for each in a scratch copy. A delivered folder is not edited (AGENTS.md), so they belong in an `-R1` copy with new bindings.

## What I ran
SOURCE: the study's listings and programs, E3-b prices, DESIGN §§15.4–15.13 and 16.6, `docs/spec/evaluator/LOOP.md` and `TURN.md`. Hand formulas for sum 4 and fib 5 were written and run first (`hand.py`). Prices below are work/construction, or work/construction/events.
- `prices.py`: on the reference evaluator all six self-call programs give the study's result, work, construction and event count, and each event has the same price in my model. My model gives the study's numbers for the 12 loop programs. Sum 4: self 531/45/114, count 376/41/76, condition 527/45/110. Fib 5: 691/60/159, 506/57/113, 686/60/154. The hand formulas agree on all six.
- `bound.py`: 1,400 runs over many inputs, no wrong result, the bound of PROOF-BOUNDS.md never broken. At most 34% of its event ceiling was used. INFERENCE: its proof is right; I found no counterexample.
- `stops.py`: order, stops and peaks. `unify.py`: one form. Each check script has a planted fault that it caught.
- NOT RUN: loops with a paid turn on the reference evaluator (no E3 profile has a loop), full records, interruptions by the host, compiled code, the study's own scripts.

## 1. When things happen
- INFERENCE: the count is read once, before the seed. The old reference loop does the same (`stops.txt`: entry, count, seed, turn). A count of 0 gives the seed, with no turn. A turn is paid before its body, a self call after its arguments.
- A run can stop at the count, the seed, a turn or inside a body. The paid part stays and no half-made value comes out. A count of 2^100 with 3 work stops at the first turn and stores nothing. If no rule fits in the first body, the run fails with 7/1 paid. Nested loops work.
- What is alive stays small in all three forms: with 1,024 turns the peaks are 16 to 21 cells. The study doesn't say when the count is let go. (The open question on this in §15.13 is newer than its base.)

## 2. Is a price ever too low?
INFERENCE: no. Every expression pays at least 1, so a turn of an endless condition loop or self call costs at least 3. Nothing repeats for free. The turn price 1+bits(i) / bits(i) covers the digits of the index. The test i<n and the step of the private counter are free but bounded by LOOP.md L04. The study neither says this nor names that page.

## 3. Faults
1. **CANDIDATES.md line 11, REPORT.md line 9, `loops.py` (the `for.wrong` row): a count that is not a natural costs (h(n)+1, 0).** DESIGN §16.6 (Q-ForNone, proposed) and LOOP.md L02 charge nothing. Smallest case: count ⟨⟩, seed 7, 4 work. DESIGN returns none with 3 paid; the study stops. Its control `count-wrong` should say 3/0, not 5/0. The departure isn't announced.
2. CANDIDATES.md lines 10 and 12 and REPORT.md line 6 call the turn price a proposal and still open. It is the trial price already chosen in TURN.md, to the digit.
3. DESIGNERS.md lines 4 and 12, REPORT.md line 24: the condition loop C saves one work per turn against the self call A. This comes only from an argument `limit` that A passes and never uses. Without it A and C have the same work, construction and events on all six programs (sum 526/45/109, fib 685/60/153; A on the reference evaluator). So the condition loop saves nothing.
4. DESIGNERS.md: §15.5 counts only `for`. A definition with an endless `while` would pass as total. A condition loop needs one more clause there.
5. UNIFY.md lines 3–7: seed, next, reserve and emit are optional one by one. Then `for i<2 reserve row do` has empty slots, and a seed without `next` has no next value. The allowed mixes must be written.

Also: sum in the study carries a countdown that a counted loop doesn't need. Written plainly, sum 4 costs 395/30/48 by self call (reference) and 203/23/25 by count, so the study understates the count. Euclid is cheaper by self call (360/21) than by condition loop (401/27), because a call carries several names and a loop one tuple.

## 4. One form or two?
- UNIFY.md is right that one form can do both. It costs four optional parts, a rule for the mixes, an order inside a turn and a final pair.
- PROPOSED, simpler: **one body and one value per turn.** With a seed, the body sees the last value. The result is either the last value or the row of all turn values. No seed with “last” is refused. This gives the carrying loop, the plain row and the running row. Prefix sums for n=3 cost 100/12 (the state is the last entry); the study's form costs 109/15 and returns state and row as a pair. The price: when the entry differs from the next value, a second pass is needed. A Fibonacci row of 5 costs 362/60 against 315/48.
- Neither form gives an early stop or an unbounded search. A filter needs a counting pass and a search per entry. The self call of E3 already does what every carrying or condition loop does.
- SOURCE, E3-b: a tuple has the fields written in the text. INFERENCE: no E3 program can form a row whose length is known only at run time. So the row adds something new; the carrying loop adds an index, a lower price and a proof that it ends. UNIFY.md doesn't say this.

**My view:** one form with one body, and no condition loop.
