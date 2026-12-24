# Part 1: what I expect, before opening A or B

Written 2026-12-24T18:24Z, after reading DESIGN §§15.9–15.13 and 16.6, DECISIONS (memory, integers) and the pages of editions 3 and 4, and nothing on a branch of dot. PROPOSED throughout; the rows it leans on are SOURCE.

## A. The limit on what is alive at one time

**What the page must say.**
1. *What counts.* A value made by the run counts with its construction (§15.11): digits, header, slots. A value of the start never counts. A result ⟨q, r⟩ of a division is **three** blocks, which can die one by one; ⟨0, x⟩ is one.
2. *Who keeps it.* The full list of owners, for every form of a program: parameter, let, branch, variable of a rule, waiting operand, subject, result under way, slot of a living tuple or case, the arguments kept for a failure. Several owners of one block count it once.
3. *When each lets go*, as an order of steps between two paid events, since a limit makes that order visible. A name keeps its value to the end of its scope, used or not. (This is a choice, and it has a rival: up to the last use.)
4. *Frames.* Which calls open one, what it weighs, and that its weight can be read off the text of the definition.
5. *When it is compared.* At which events, with which sum, `>` or `≥`, in which order after work and construction, before or after the result is measured, and what the record says at such a stop. What it says about the third limit when the first or second is short.
6. *What a record shows*, so that somebody can check the number without running the program again.
7. *What a build may do otherwise.* **Edition 4 lets a compiled program hand over a call in last place to another definition, at its own choice, and then the caller's names die early (E4-c).** The number must therefore be that of the rules and not that of the build. The page has to say so, or two right builds stop at different places.
8. *What is not covered*: working space, the record itself, the machine's memory.
9. That a start without the new limit gives the old record to the byte.

**Three cases that would show whether it is right.**
1. *A name nobody reads.* `let y = ⟨x,x⟩ in let z = ⟨x,x⟩ in 0`: the peak has both tuples in it, and so has `let y = … in 0` followed by nothing. With "up to the last use" it has one. An error in the time of dying shows here.
2. *The same sum twice*, f(n, s) in last place and g(n) = n + g(n−1). The first has a peak that doesn't grow with n but for digits, with the old **and** the new arguments in it for an instant; the second grows by one frame and its waiting operands for each step. An error in frames or in the hand-over at a jump shows here.
3. *The peak itself as the limit.* Given P the run ends as it did without a limit; given P−1 it stops at the **first** event that reaches P, pays nothing there, and names the third limit; given P−1 and one work too little at that same event it names work.

## B. Integers

**What the page must say.**
1. *What an integer is*: a new kind of value, or a case of a declared choice with two alternatives; whether −n is written with n or with n−1 behind the sign; one zero, not two.
2. *Whether 5 as a natural and 5 as an integer are the same value*, and what each operation does when it gets one of each: convert, or the answer none.
3. *Each operation*: neg, abs, add, sub, mul, compare, division; whether `sub` still stops at 0 for two naturals (it must: earlier editions are frozen). Also shifts and and/or/xor, or that they aren't there.
4. *Division for all four pairs of signs*: x = y·q + r, 0 ≤ r < |y| is decided. So q isn't rounded down when y < 0, and it isn't cut towards 0 either.
5. *Division by zero*, which is open, for x < 0, x = 0 and x > 0.
6. *Conversion back* to a natural, and what a negative number gives there.
7. *Prices*: whether a sign costs a digit, in work and in construction, and that no price needs digits before it is paid for.
8. *Names* of a computed zero, and how an integer is written in a start and printed in a result.

**Three cases that would show whether it is right.**
1. *Four divisions*: 7 and −7 by 2 and −2. Expected (3,1), (−4,1), (−3,1), (4,1). Rounding down and cutting off each miss at least one.
2. *A zero from two sides*: 3 + (−3), and the natural 0. Is it one value, does a rule or a `compare` see a difference, does "minus zero" exist anywhere?
3. *−7 divided by 0*, and the check a user writes after it, `x = y·q + r and r ≥ 0`. (0, −7) keeps the first half and breaks the second; an answer "undefined" makes every caller look first.

**For both**: a test set isn't good because it is big. Each rule should have a case whose answer changes if this one rule is changed, and I shall count that way.
