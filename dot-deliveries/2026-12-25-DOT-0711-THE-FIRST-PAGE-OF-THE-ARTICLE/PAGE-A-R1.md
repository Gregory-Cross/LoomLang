# A program with a price

Loom is a programming language in which a run pays for operations. The evaluator checks two balances before each paid operation: work, the charge defined by the language's rules, and construction, the logical cells newly formed (for example, number digits or a tuple's header and slots). Neither measures seconds or occupied memory. The record identifies the reached operations, payments and ending.

Here is one of Loom's example programs: add 2 to 3.

| Initial work, construction | Ending | Paid work, construction |
|---|---|---|
| 32, 3 | 5 | 32, 3 |
| 31, 3 | Work exhausted; no sum | 3, 0 |

Entry and two reads cost three work; the addition needs another 29. The second run has only 28 left. It stops without returning zero or any other sum.

Consider a program that checks whether conditions on true and false variables are contradictory. It reads lists of clauses (each a list of signed variable numbers) and proposed deductions with indices of earlier clauses. A yes proves that no assignment satisfies the conditions. Rejected evidence proves neither satisfiability nor unsatisfiability; an interrupted run gives no mathematical answer.

Lean has checked a source theorem giving a sufficient pair of Loom allowances for every typed input of this checker, including wrong mathematical evidence. It concerns those mathematical lists, not arbitrary files, every Loom program, or physical time and memory.

We wrote the same mathematical checker in Lean alone, proved its soundness and a bound on its own logical count, and ran six questions. Native Lean returned all six expected answers. Loom's reference evaluator agreed on four; the other two reached the 64 MiB output-capture cap before a complete record was collected. No result was confirmed for those two. A short answer and a full record are different products, so this is not a fair speed contest.

Our trials have not established a mathematical task requiring Loom. What we have is a common language-defined accounting scheme and records of runs. This article examines what those establish.
