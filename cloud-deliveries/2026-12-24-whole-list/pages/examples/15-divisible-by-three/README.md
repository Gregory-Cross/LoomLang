# Can the number be divided by three?

A small machine with three states. It reads a number written in 0 and 1, from the front, and keeps only the remainder after division by 3.

Each state is one definition: `rest0`, `rest1` and `rest2`. A state gets the word and a position i, counted from 0. If i is the length, it answers: `rest0` with yes, the others with no. Otherwise it reads the digit d at i and calls the state for the remainder of 2r + d, where r is its own, as its last act. Any digit but 0 and 1 gives no, and a word without digits counts as 0.

`[1, 0, 1]` is 5: from 0 to 1, then 2, then 2. So the answer is `truth.0(⟨⟩)`, no. The second input is 3 to the power 60 in 96 digits, and the answer is `truth.1(⟨⟩)`, yes.

Try `[1, 1, 0]`, which is 6: the answer is yes.

The states call each other for as long as the word goes on. ⟦!1⟧The program asks for edition 4 (profile `a4-pair`). ⟦/⟧⟦1&!2⟧The program asks for edition 4 (profile `a4-pair`), so it runs on Linux and not in the browser. ⟦/⟧⟦!2⟧There a compiled program may let such a last call take the place of its caller, and then a long word needs no more places in memory for open calls than a short one. ⟦/⟧⟦2⟧The program asks for edition 4 (profile `a4-pair`), and it runs on Linux and in the browser. In that edition a compiled program may let such a last call take the place of its caller, and then a long word needs no more places in memory for open calls than a short one. ⟦/⟧The record is the same either way.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: truth.0(⟨⟩)` | 306 work and 27 construction |
| [input-2.json](input-2.json) | `Result: truth.1(⟨⟩)` | 13267 work and 1617 construction |

```sh
python3 examples/run.py 15-divisible-by-three
```

Back to [the shelf](../README.md).
