# What the main theorems say, in my words

Written 2026-12-24T12:18:26Z from the Lean statements and definitions. For program 12, program 14 and the cost limit the audit was open beside them. The page of edition 3 on 12 and 14 I hadn't read yet. The page of edition 4 I had already seen, so for 08, 10, 13 and the cost limit this is no blind reading.

| Theorem | My sentence |
|---|---|
| 12 `ShelfPoly.irreducibleRun` | If any run at all ends with `answer.1(⟨⟩)` or `answer.2(⟨⟩)`, the input was a pair of a list of whole numbers ending in 1 and something, and the polynomial with these coefficients is no constant and no product of two rational polynomials that both aren't constants. |
| 12 `Irreducible` | Over the rationals: not a constant (so neither 0 nor 5), and each factorisation has a constant factor. This is the usual definition, since the units there are the constants other than 0. |
| 12 `yes_iff_good`, `accepts` | Yes 1 is given exactly for an Eisenstein certificate (p one of 2, 3, 5, 7, for f(x) or f(x+1)), yes 2 exactly for full factorisations modulo such primes whose degrees leave no degree for a factor; at most degree 6. Each such certificate has one price that is always enough. |
| 14 `typedReturns`, `typedAnyReturn` | Start with 0 at all 4^d places, store the numbers in order, then add up what stands at the places asked for; the program returns this sum at the price `totalPrice`, and no run returns anything else. All ways must have length d. |
| 14 `whole_outside` | If one way has another length, no run returns a value. |
| 14 `store_then_look`, `outside`, `prices` | In any program with these two definitions, whatever their names: a store in a full table gives a full table that differs at that place only; a way of another length gives nothing; a call costs 2 + 6d + the digits of the way, and 34d + height of the value + 4 with 5d + 2 construction, beside its arguments. |
| Cost limit `Cost.enough` | For every input that the edition lets in, and every allowance not below the formula in either kind, the run without a schedule exists, is the only one, returns a value, pays at most the formula, and the value is the yes exactly for right certificates. |
| Cost limit `Cost.enough_good` | A right certificate gets the yes with the formula's allowance. |
| 08 on edition 4 `primeRun` | If any run on any input returns `prime.0(⟨⟩)`, the input is ⟨n, `claim.0(c)`⟩ and n is a prime number. |
| 10 on edition 4 `smallestRun` | If any run on any input returns `pell.0(⟨⟩)`, the input has the documented form, its rows are the first period for √d, and x, y is the solution of x² = d·y² + 1 with y > 0 that is least in both numbers. |
| 13 on edition 4 `distanceRun` | If any run on any input returns `code.0(⟨⟩)`, two different words of the code are exactly d apart and no two different words are nearer. |
| `same_yes` of 08, 10, 13 | An input gets the yes on edition 3 for some allowance and schedule exactly if the same input gets it on edition 4 for some. |
