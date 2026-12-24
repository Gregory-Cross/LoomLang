# What I expect, before opening the three deliveries

Written with these seen: the names of the files in the three deliveries, the pages of main, the reports of `third-reader` and `fractions-read` (which says of 0650 only that it has a bound for 09 and a smaller one for 13). None of the three deliveries was opened. PROPOSED, all of it: it is what I would ask for, not what is there.

## A. Linear inequalities with evidence

**The claim as a visitor could use it.** You have rows a·x ≤ b, a·x < b, a·x = b with fractions as coefficients.

| Answer | What it must mean | Evidence |
|---|---|---|
| there is a solution | the point named satisfies each row, exactly | the point |
| there is none | no point of fractions (nor of real numbers) satisfies all rows | one multiplier for each row: at least 0 for ≤ and <, any sign for =. Added up, all coefficients become 0, and the right side is < 0, **or it is 0 and some row with < has a multiplier > 0** |
| c·x can't be larger than v, and v is reached | v is the largest value of c·x over all points that satisfy the rows | a point with c·x = v, and multipliers whose sum has the coefficients c and a right side ≤ v |

**Borders that I will try.** No variables: 0 ≤ −1 is a contradiction by itself, 0 ≤ 0 and an empty list of rows have a solution (the empty point), 0 < 0 has none. No rows: always a solution; a best value exists only for c = 0. A multiplier below 0 on ≤ must be refused, on = allowed. The sum 0 ≤ 0 proves nothing, 0 < 0 does. All multipliers 0 prove nothing. Lists that are too short or too long; a denominator 0; "minus 0"; fractions that aren't in lowest terms. With strict rows a best value need not be reached: x < 1 has no largest x, and the program must not say that 1 is the best.

**What it must not be taken for.**

- A solver. It checks evidence that somebody else found. "Not shown" says nothing about the system.
- An answer on whole numbers: 2x = 1 has a solution here.
- "No best value": an unbounded problem, or a bound that isn't reached, is a third and fourth case. If there is no evidence for them, the page must say so.
- A statement on rounded numbers. 0.1 must be typed as 1/10.
- Completeness (that evidence always exists) is Farkas' lemma. It is a second theorem. If it isn't proved for the program, the page may name the classical theorem, but not say "proved here".

**The theorem.** For every input at all, not only a well-typed one: if a run returns the yes, then the input *has* the form of a question, and the statement holds of the numbers *in the input*. A theorem that begins "for a system S, encoded as a value" is weaker: it is silent when the user's file isn't such an encoding. And it must speak of the program file that the user runs, compared whole.

## B. The proofs of 14, 12, 09 and 11 for edition 4

**The claim as a visitor could use it.** "What is proved of these programs by the rules of edition 3 is proved by those of edition 4 too." It is the same theorem only if three things hold: the program compared is the shelf's file, as an edition 4 start holds it; `Run`, `Value` and `Price` are those of `reference/lean/E4`, not of `E3` under a new name; and the statement has the same hypotheses word for word. Prices may differ between the editions, so a price theorem can't simply be carried over.

**What it must not be taken for.** Not a new theorem in mathematics. Not that a run in edition 4 costs the same. Not that every start of edition 3 is one of edition 4. For 11 still not the drawing itself, only the rotation system with Euler's count.

**Borrowing.** A script that reads the files of edition 3's folder makes one folder depend on another. If somebody mends a comment in `E3-shelf`, E4's check either fails (noise) or silently proves something else (worse). Expected: borrowed bytes have to be pinned by digest, so it fails. My guess before looking: copy, because an edition is meant to stand on its own, and state in one table where each copy came from. What would change my mind: if E3's folder is really fixed for good, then a borrowed file can't drift, and 5,000 lines less is worth something.

## C. How much is always enough

**The claim as a visitor could use it.** "Compute this formula from sizes that you can read off the input. With this allowance the run ends in an answer and is never refused for want of allowance, whether the certificate is right or wrong."

**What I want to see.**

- The hypotheses are conditions on the *form* of the input that a visitor, or a ten-line script, can check. None may say "the certificate is right".
- For 09 all three kinds of certificate, or the page says which. Costs may be large: the formula needs the number of digits, and sums along a path grow (n − 1 costs add log n digits).
- A certificate that names an edge that isn't there, a path that is too long, lists of the wrong length: does the bound cover them, or are they outside the form?
- For 13: a smaller bound is better only if it asks for no more, and only if a visitor can still work it out. Between a formula of one line that is a fifth larger and one of eleven lines, the page should have the short one.
- How far above the true price? Below twice is good. Above ten times is useless where grants are limited, for a user would rather try.

**What it must not be taken for.** Not seconds, not memory, not the length of the record: `run.py` may still stop at its own limit. Not the least allowance. Not a promise that the certificate is right.

## What would change a verdict

*Leave*: a statement that is false or empty; a theorem on another program than the user's; a bound that a run breaks. *Mend*: a true theorem with a page that says more than it, or with hypotheses that the page hides. *Take*: statement, program and page agree, and my planted faults are noticed.
