# The least distance of a binary code

`code.0(⟨⟩)` means: any two different words of the code differ in at least d places, and some two differ in exactly d.

The words are all sums of rows of G, where 1 + 1 is 0. The difference of two words is a word again, so d is the least number of ones in a word other than 000…. A code that has only the word 000 has no d and is refused. G = [[1, 1, 1]] gives the words 000 and 111, so d is 3.

The certificate has two parts:

- `witness`: a 1 or a 0 for each row of G, where 1 marks the rows that are added, and then their sum, a word with exactly d ones.
- `lower`: the sums of all choices of rows, also those that repeat a word, with the first row changing fastest. For two rows a and b the order is 0, a, b, a + b. The program recomputes and counts each.

The second input claims d = 4 and is rejected.⟦8⟧

**How much to allow.** For m rows of n places, let B be the number of binary digits of the largest of 6, n, m, 2^m and d, let q be the number of binary digits of 4B + 4, and let k = (n + 2) · (2^m + 2m + 4). This is always enough:

- work: k · (25B + 20q + 62)
- construction: k · (2B + 7)

It holds for a right certificate and for a wrong one, if all rows have the right length and hold only 0 and 1, with 2^m rows in `lower`. That is [proved](../../reference/lean/E3-shelf/README.md). It says that the run ends with an answer, not that the answer is yes, and nothing about seconds, memory or the length of the record.

For the first input m = 1, n = 3 and d = 3, so B = 3, q = 5 and k = 40. That gives 9480 and 520, a little more than twice what the run pays.⟦/⟧

Try 0 in place of the first 1 in G and leave the certificate as it is: not shown.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: code.0(⟨⟩)` | 4115 work and 256 construction |
| [input-2.json](input-2.json) | `Result: truth.0(⟨⟩)` | 2293 work and 143 construction |

```sh
python3 examples/run.py 13-code-distance
```

⟦6⟧That a yes is right is proved for every input, by the written rules of edition 3, in Lean, a program that checks proofs: [from a program to its theorem](../../reference/lean/E3-shelf/README.md#from-a-program-to-its-theorem).

⟦/⟧Back to [the shelf](../README.md).
