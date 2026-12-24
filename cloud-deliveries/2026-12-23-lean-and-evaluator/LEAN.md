# The Lean folder, read

SOURCE unless marked. Read line by line: `Steps.lean`, `edition3.py`, `Beside.lean`, `testset.py`, README, THEOREMS, the old INSTALL. For what they rest on also `Price.lean`, `Digits.lean`, `DivisionRange.lean`, `Audit.lean`, `Statements.lean`, `build.py`, `later.py`, `faults.py`.

## Do the theorems say what the words say?

I had Lean print 29 statements that README and THEOREMS name ([tools/look.lean](tools/look.lean)), read the others in their files, and held each beside its sentence. **They agree, with one mistake, which is in the words:**

**R isn't "the greatest width that the result can have".** So said README (work, part 2), THEOREMS item 13, OPERATIONS and the comment of `bitwise_steps_enough`. My count over all operands of up to 6 digits: `xor` of two numbers of the same width a > 1 gives at most a−1 digits, and R is a; a product with a one-digit factor has at most max(a,b) digits, and R is a+b; 3 digits by 2 never cost 7. The page says only that R is never less than the construction. The theorem was right all along: it takes min(a,b) and max(a,b) and not that phrase. Mended in four places.

## Is one true for a trivial reason?

**None found.** What I looked for:

| Danger | Looked at |
|---|---|
| a premise that never holds | `short_steps_enough` needs a < b: 6 and 9. `bitwise_steps_enough` needs membership in a list of three: each is used in the proof. `division_event` needs a row that forms three values: `Checks4` has one |
| a definition that is constant | `shortSteps 3` has 7 entries, `places` gives 2, 1, 0, and `fromPlaces 6` of them gives 6. `sizePass 4 6` is 5, 4, 3, 2; `sizePass 0 3` is 2, 1, 0 |
| a count that is only a definition | **partly, and the text says so.** That the list has a+4 entries is counted, but which steps stand in it was written down by hand from the page. What is proved is that they do the job and that none stands there twice |
| "each step forms one cell" | proved as a number: as many steps as the construction. That a step forms *its* cell is the reading of the list, not a theorem. The words "Each step forms one cell" stand in the comment, not in THEOREMS |

A theorem with a premise that never holds, planted by me, builds, and only check 7 sees it.

## Axioms

None of the 2,179 theorems rests on more than `propext`, `Classical.choice`, `Quot.sound`. Of the 17 that I asked one by one, these need no `Classical.choice`: `run_exactly_one`, `Edition3.same_runs`, `Edition3.same_record`, `Edition3.same_entry`, `sizePass_places`, `short_places`. The kernel went through the 44 files a second time.

## Built from nothing

On 4f07c55 with the nine patches (tree `5840335…`): build 189 s, all nine checks pass. The mended folder passes them too ([logs/lean.txt](logs/lean.txt)).

## Eight faults of mine

| Fault | Noticed by |
|---|---|
| 1. a left shift pays one step less | 3, 5, 9 |
| 2. a product says that it reads the whole left operand | 5, 9 |
| 3. `short_steps_enough` gets a premise that never holds | **7 alone** |
| 4. the list of steps in another order | 3 |
| 5. a proof by `decide +native`, a word that `build.py` doesn't search for | **3 alone**, its audit |
| 6. a theorem of edition 3 is lost here, while a new one has its counterpart | **nobody.** Check 8 compared the *number* 484. Mended: it compares names, and sees it |
| 7. **in a check:** `testset.py` no longer compares | none of the nine; `faults.py` does |
| 8. **in a check:** the audit no longer looks at axioms | none of the nine. `faults.py` neither: by reading, none of its 46 faults brought an axiom. **Mended:** with the new fault it says `BAD`. The audit looks twice, and with only one look blinded the other still sees the fault |

Of 7 and 8 the first lesson is that the nine checks don't watch each other. `faults.py` has to be run after every change of a check.

## What I changed

`nits.patch`, seven files: the words on R in README, THEOREMS, OPERATIONS and `Steps.lean`; `Beside.lean` and `beside.txt` by name; two more faults in `faults.py`, 48 now. No definition, statement or proof changed: check 7 passes with the old `statements.txt`.

**The page of installation** was for Git Bash. The new one is for PowerShell 5.1.

## Left as it is

- `testset.py` passes with any set of 100 documents or more. The set has its own digests, so I left it.
- `edition3.py` knows a `borrow` only at the start of a line. All are written so.
- `Statements.lean` keeps digests of 32 bits. Enough against accidents.
