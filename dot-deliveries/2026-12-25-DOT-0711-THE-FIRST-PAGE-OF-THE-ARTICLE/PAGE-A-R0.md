# A program with a price

Loom is a programming language in which a run pays for its operations. Before running an operation, the evaluator checks two balances: work, the charge assigned by the language's rules, and construction, the number of new logical cells formed, such as binary digits. Neither is a reading of elapsed time or occupied memory. The run records what it paid and how it ended.

Here is the first program on Loom's shelf: add 2 to 3.

| Initial work, construction | Ending | Paid work, construction |
|---|---|---|
| 32, 3 | 5 | 32, 3 |
| 31, 3 | Work exhausted; no sum | 3, 0 |

The second run could pay for entering the program and reading the two numbers, but not for the addition. It does not return zero.

This distinction matters for programs that check mathematics. Another program takes conditions involving true and false variables, and a proposed sequence of deductions ending in a contradiction. Its yes proves that no assignment satisfies the conditions. A failed deduction means the offered evidence did not establish that claim; running out of an allowance supplies no answer either.

For this checker, Loom's source proofs establish a sufficient pair of allowances for every input of the specified mathematical form, including wrong evidence. This is not a termination theorem for every Loom program or a machine-resource bound.

We also wrote the same mathematical checker directly in Lean, without Loom, and proved its soundness and a bound on its own logical count. Native Lean returned all six expected answers. Loom's reference evaluator agreed on four completed runs; the other two hit its record-capture limit. Comparing a short answer with a full execution record is not a fair speed contest.

We have not found a mathematical task in our trials that needs Loom. What we built, instead, is a common language-defined accounting scheme and records of its runs. The rest of this article examines exactly what those establish.
