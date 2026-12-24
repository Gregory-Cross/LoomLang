# Expected and found

Written 2026-12-24T11:25:49Z, after reading. SOURCE unless marked. "Expected" is [01-expected.md](01-expected.md).

## A. Program 12

| Expected | Delivered | In my package |
|---|---|---|
| soundness for every input, schedule, allowance, no assumption on the certificate | yes, `ordinaryEitherYes` | `irreducibleRun`, same strength |
| polynomials with *rational* coefficients | whole coefficients with a common denominator: a·b = d·e·f | lists of Lean's `Rat`; the step between the two is proved |
| irreducible: not a constant, and every product has a constant factor | `IrreducibleQ f := ¬ RationalFactor f`: "no two factors of positive degree". **By this word alone 5 and 0 are irreducible.** The theorem says beside it that the list has two places or more and ends in 1, so the theorem is right and the word is wrong | `Irreducible f := ¬ Constant f ∧ ∀ g h, IsProduct f g h → Constant g ∨ Constant h` |
| leading coefficients other than 1 | allowed in the factors | allowed in f too; `Irreducible.scaled`, example 3x² + 6 |
| zeros at the end | degree is that of the highest coefficient that isn't 0, so they do no harm | the same; examples [6, 0, 3, 0] and [5, 0] |
| both shelf inputs as controls, with prices | run, but not in the package | `returns1`, `returns2`, by the kernel |
| right certificates get the yes | yes, both ways, with a unique price: more than I had asked | kept (`yes_iff_good`, `accepts`) |
| the edition lets the inputs in | missing | `enters_poly` |

## B. Edition 4

| Expected | Delivered |
|---|---|
| run of edition 4, not of 3 | yes: `LoomE4.Runs` |
| `primeRun` word for word that of edition 3 | yes. After `LoomE4` → `LoomE3` the statement is the same text. `Proved.lean` differs in an `open` line, the places of two definitions in the program, one comment and the two prices |
| Pell in the same way | **stronger** than edition 3's: it holds for every input, that of edition 3 only for inputs of the documented form |
| the programs, and where they come from | in `data/`; the same bytes as in the public delivery 0568. The shelf itself has no edition 4 programs |
| accepting | yes, for both |
| not expected | `same_yes`: editions 3 and 4 give the yes to the same inputs |

## C. The cost limit

| Expected | Delivered |
|---|---|
| a run exists and ends with its own answer, given the formula's allowance | yes, `whole`: *there is* a run, only one, and its result is a returned value; paid ≤ formula. For every input that the edition lets in, right certificate or wrong |
| ... with the *right* answer | not said. Added: `enough` (yes exactly for right certificates) and `enough_good` |
| formula in the size only | yes: digits, lengths, counts of leaves, nodes and rows. No price of a run in it |
| can be built | **no**: two files, `Bounds.lean` and `PriceBridge.lean`, are not in the package. They are in the public delivery 0577 |
| not every raw value | right and needed: a value with an impossible case number can stop the program. The page of the package says so |
