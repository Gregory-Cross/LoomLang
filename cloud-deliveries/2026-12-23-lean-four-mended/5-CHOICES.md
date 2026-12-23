# 5. The owner's open choices, and what each costs in the Lean text

I planted the other answer in a built copy and read what broke (`tools/choices.py`, [logs/choices.txt](logs/choices.txt)). Lean stops at the first broken file of a chain, so I went on by hand where that hid something. The text is written as the page is: Q1, Q2, Q3 yes, the last two not taken. The differences in stored answers count both observers. New stored answers need the evaluator with the same choice; those are NOT RUN. In no case does a statement about all programs change its words, but for the order of names.

| Choice | Yes | No | Work for the other answer |
|---|---|---|---|
| **Q1**, steps of `and`, `or`, `xor` R+1 | as it is | `bitSteps`, **and `andQuote`**, which must give m and not R. Then `Halves.fullPrice`, `Halves.solves`, the examples of `Checks4.lean` with those prices, one row of OPERATIONS.md. 108 differences in the stored answers | small: definitions two lines, one proof |
| **Q2**, order quotient, remainder, tuple | as it is | see below. 22 differences in the stored answers | middling: the definitions are two places, but five files of proofs follow |
| **Q3**, no room for the buffer ends the run as incomplete | as it is; Lean says nothing of it | a new way to end between work and construction | large, and a question before it: see below |
| **Sharper range** of a refused division | `lo` in `divmodQuote`; one lemma more (`div_width_low`) and three lines in `divmod_range`. 3 differences in the stored answers, all in the range shown | as it is | **done**: `sharper/range.patch`, on top of `patch/E4.patch` |
| **Short division** at R steps | one factor in `divmodQuote`; one example of `Checks4.lean` (55 becomes 49); one row of OPERATIONS.md. 18 differences in the stored answers | as it is | very small: no theorem breaks |

**Q2 in detail.** I exchanged quotient and remainder. Changed: `Effect.commit` and `Act.made` in `Names/Run.lean`; the proofs of `new_step` (`Faithful`), `books_step` (`Paid`), `old_step` (`Old`); the statement of `division_event`, and three places of `Checks4.lean`. Still broken when I stopped: three `simp` lines in `commit_toOld` (`Translate`). So I say what it takes, not that it is finished; whatever imports `Translate` was not built. An order with the tuple *first* is harder: the earlier rule for names looks a tuple up by the names of its parts, so these must be there before it.

**Q3 in detail.** A run in Lean is a function of program, input, allowance and schedule. "No room" is none of these. A yes needs nothing. A no would need a new input, for instance a third kind of allowance or one more instant in `After`. Then these take a new case: `After`, `npay` and `pay`, the schedules in `Decode.lean`, `nstepLazy`, the printing. `After` is shared with edition 3 today and would have to stand twice, with a map between them in `Edition3/Same`, `Entry` and `Record`. INFERENCE from reading; NOT RUN.

## The sharper range, proved

`sharper/Sharper.lean`, a file of its own that nothing imports. [logs/sharper.txt](logs/sharper.txt): it builds on Lean's three axioms, and with a lower end one higher it fails.

- `div_exact`: for widths a ≥ b ≥ 2 the constructions that occur are **exactly** the numbers from max(5, a−b+4) to a+4, but for a = 3, b = 2, where 7 doesn't occur. This is the claim of SHARPER-S.md, and its proof is right; the Lean proof follows the same cases.
- `sharper_range`: each such division keeps within `sharperLo` and a + 4, b = 1 included.
- `sharper_attained`: both ends occur, but for the upper one at 3 and 2.

`Sharper.lean` and `range.patch` both have the lemma `div_width_low`. If both go in, take it out of `Sharper.lean`. For the owner this means that the sharper range costs the Lean text next to nothing, and the last doubt about its proof is gone.
