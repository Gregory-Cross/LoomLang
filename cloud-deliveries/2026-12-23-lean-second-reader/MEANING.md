# Solves, the statements, and the words of THEOREMS.md

SOURCE = seen in a file or a run here; INFERENCE = argued; PROPOSED = for a decision. The names of theorems are those after all four parts.

## 1 · `Solves` beside OWN-WORDS.md

| Asked there | Said by PROOFS.patch | After my part 2 |
|---|---|---|
| 1 every input is let in | yes, `Program.enters` for each | yes |
| 2 never a wrong answer, any grant, **any schedule** | any grant yes; schedules no, `Solves` speaks of runs without one | yes, `Solves.any_run` |
| 3 no other end of its own | yes without a schedule | yes, with one too |
| 4 it does answer | yes | yes |
| 5 one price, exact, less is cut | yes | yes |
| 6 an interruption stops it, also after the last payment | not said | `Solves.any_run`: returned, refused or interrupted |
| 7 observers | not said; the text has no observer in `Runs` | said in the comment of `Solves`; linked-exact refuses more, by the place it samples |

So the definition is right, and I would keep it as it is. `Behaves` and `behaves_iff` say the same thing twice, once with "there is exactly one", once of the
computed outcome; I read both and found no difference.

**Does something satisfy `Solves` that nobody would call a solution?** Yes, four kinds, all proved in `tools/Leaks.lean` (SOURCE):
1. The coding carries the answer: with the input ⟨a, b, gcd(a, b)⟩, "read field 2" solves the greatest common divisor.
2. The task asks too little: the constant 1 solves "a common divisor".
3. All sites have one name: no document says such a program. INFERENCE: harmless, since without a schedule names of sites change neither value nor price; and for
   the five programs the audit compares with a document.
4. For every m there is a program that returns its input and needs at least 2^m units of work. This one *is* a solution. It shows that "solves" says nothing about the price, so the price must stand beside it.

1 and 2 can't be stopped by a definition over any task. I looked at the five uses: inputs are n, ⟨a, b⟩, the tuple of the numbers, and ⟨x, list⟩, none carries an
answer; and the values are n % 2, `Nat.gcd`, `List.sum`, 0 + … + n, `List.idxOf?`.

**Is there a right program that doesn't satisfy it?** Only one that answers by *failing* at a call on purpose (proved for Search on a number). Otherwise none, and that is now
a theorem: `exists_solves_iff` says that some price fits if and only if there is an input, each is let in, and on each some grant makes the program return the value.

## 3 · The statements in Checks.lean and the changed checks

Read line by line. The two claims written out in full are right and use none of the new words. The others stand in terms of `Returns`, which those two pin down. Three holes:

| Not noticed in PROOFS.patch as delivered | Closed by |
|---|---|
| a claim about *no* input passes, when all proofs are mended | an example with an empty set of inputs |
| `Search.fails_whole` only for x = n | the statement, word for word |
| `behaves_of_finished` only without a schedule, though THEOREMS.md says "one finished run, with whatever allowance" | the statement for every schedule, with `cut_iff_short` and `cut_axis` |

Of my ten faults 7 were noticed before and 10 are noticed now (`logs/ten.txt`; the control passes). The gcd claim also stands there now without one word of `Refused.lean` or
`Rules.lean`. The header of README's check 3 is right: a file that nothing imports fails, and so does a second kernel run that is given no file.
Still open: whoever changes a definition, the proofs **and** Checks.lean passes.

## 6 · THEOREMS.md in plain words

I set every entry beside the printed statement. In order of how far a reader without Lean would be led astray:

| Entry | What one takes from it | What is proved | Now |
|---|---|---|---|
| Wrong versions: "one that never ends" | a proof of non-termination; it also contradicts theorem 1 | on ⟨7⟩ the claimed price isn't its price: it is still running with 300 and 30 | says that |
| 1 · A run has exactly one result, "no run goes on for ever" | programs terminate | runs end since a grant is finite; a program that loops is refused with every grant | says that |
| "An admitted program always has a next step" | admitted by the edition; and always a step | the end `malformed` doesn't come; `admitted` leaves out input, operand screen and schedule | new title, and the difference to `enters` |
| Search "in the list l" | the input is a tuple | it is a value of a declared choice `list` | gives the coding |
| Sum, gcd, Search "at an exact price" | a known formula | a recursion that follows the run; no closed form, no bound | says that |
| Rules: "the three programs below" | | five | five |
| `Behaves` can end `malformed` or interrupted | proved in this folder | was proved only outside it | two examples in Checks.lean |

The rest says what is proved. **The one I would point a mathematician to is theorem 1**: the wrong version is a slip, but theorem 1 is the first sentence they read.
