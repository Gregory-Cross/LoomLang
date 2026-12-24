# The open rows of the source gate

SOURCE: the repository's own gate, unchanged, with OCaml **5.5.2** on Linux, the version that it asks for. Numbers in [results/gate.txt](results/gate.txt). The rows 18, 2,418, 2,888 and 2,975 of the author, counted with 5.3, are right. No guard is open after any step, on main or on edition 4. With main's gate files, steps 1 and 2 give 35 open guards and exit 1, as the author says.

**Most rows aren't new questions.** The gate reports a row again when a line near it changed. To see what is really new I compared the full lists of all rows, by kind and text:

| Step | Rows carried, step alone | Rows with a new text | gone | All rows, before → after |
|---|---:|---:|---:|---|
| 1 | 18 | 1 | 0 | 14,324 → 14,325 |
| 2 | 2,400 | 570 | 259 | 14,325 → 14,636 |
| 3 | 470 | 6 | 6 | 14,636 → 14,636 |
| 4 | 148 | 12 | 7 | 14,636 → 14,641 |

| Kind | What it says | What is behind it here |
|---|---|---|
| `reporter-callee-access`, `-pattern`, `reporter-only-binding-access` | a line of the probe is written by a function that reads something | Step 2: 560 rows. Every line of the probe goes through `add_string` and `to_decimal`; these now read one more variable (`from`) and match on the number of limbs. The rows count the calls, not new reads of a program's data. Step 3: 4, the same outcome found in a table |
| `unclassified-condition` | an `if` that the gate can't sort | Step 1: `a.strict_stop`, a mark of the account |
| `uncovered-primitive`, `-short-circuit-operand` | a comparison that the probe doesn't report | Step 3: the lookup, whose value the probe still reports. Step 4: `tuple_name <> ""` and `rows tuple_name = []`; and the bound of the faults, which was there before in a function |
| `uncovered-pattern-arm`, `-selector`, `-test` | a case that the probe doesn't report | Step 4: the letters `~` and `/` of a place in a message, as before in other form. Step 2: the number of limbs |
| `uncovered-comparison-helper-call` | a comparison inside a function of ours | Steps 1 and 2: moved lines |
| `reporter-access` | the probe reads something for its own line | Step 4: the line for the final message, which now has the profile's name too |

**Does one need an answer now?** One small one: step 4 compares the name of the profile without a line of the probe. The comment beside it calls the older read there "a silent discriminator", so this fits what stands there. PROPOSED: the owner accepts these four rows with that reason, and nothing else has to be decided before the installation. The large number of step 2 should be said to be what it is: one repeated path, not 2,400 doubts.
