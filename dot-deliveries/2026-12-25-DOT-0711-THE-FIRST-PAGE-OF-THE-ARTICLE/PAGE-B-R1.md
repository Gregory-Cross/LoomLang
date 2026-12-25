# We could not find a job that needed Loom

We tried to find a mathematical problem for which Loom was necessary. Our trials did not establish one. A small identity rediscovered by enumeration was obtainable with a computer algebra system; Lean proved it. We then wrote one of Loom's evidence checkers directly in Lean.

The checker reads lists of clauses, each a list of signed true-or-false variable numbers, and proposed deductions, each with indices of earlier clauses. The deductions must reach a contradiction. Yes means no assignment satisfies the conditions. Rejected evidence proves neither satisfiability nor unsatisfiability. An interrupted run gives no mathematical answer.

The direct Lean checker has a proved soundness theorem and a bound on its own defined logical count. Here are the results on six identical mathematical questions.

| What happened | Lean native checker | Loom reference evaluator |
|---|---:|---:|
| Returned expected answer | 6 | 4 |
| Record capture incomplete | 0 | 2 |

The other two Loom runs hit a 64 MiB output-capture cap before the full record was collected. We confirmed no answer for them. Lean supplies a short answer; Loom writes a record of reached operations, payments and ending. The times are therefore not a fair general speed comparison.

What does Loom do differently? Its evaluator checks work and construction before each paid operation. Work is a charge defined by language rules; construction counts new logical cells, for example digits or a tuple's header and slots. Neither measures seconds or occupied memory. Adding 2 to 3 takes three work for entry and reads, then 29 for addition. With work 31 and sufficient construction, the run stops without a sum.

For the refutation checker, a Lean-checked source theorem gives a sufficient pair of Loom allowances for every input of the stated mathematical list form, including wrong evidence. This does not cover arbitrary files, every program or physical resources. The direct Lean checker establishes its own count bound without Loom.

The difference worth examining is language-defined accounting and execution records, not otherwise unavailable mathematical powers.
