# We could not find a job that needed Loom

We set out to find a mathematical task that needed a new language. In our trials we found none. A small identity rediscovered by enumeration was already obtainable with a computer algebra system; Lean could prove it. We then tried using Lean alone to replace one of Loom's own mathematical evidence checkers.

The checker takes conditions on true and false variables and a list of proposed deductions ending in a contradiction. A yes establishes that no assignment satisfies the conditions. A bad deduction means the supplied evidence failed, not that a satisfying assignment exists. An interrupted run makes no such mathematical decision.

We proved the standalone Lean checker's soundness and a bound on its defined logical count. Here are the results on the same six mathematical questions.

| What happened | Lean native checker | Loom reference evaluator |
|---|---:|---:|
| Returned expected answer | 6 | 4 |
| Record capture incomplete | 0 | 2 |

The two incomplete runs reached a capture limit. That is not a wrong mathematical answer. The timing comparison is also uneven: one path returns an answer, the other writes a detailed execution record.

So what is Loom? Before each paid operation its evaluator checks two allowances: work, charged by language rules, and construction, charged for newly formed logical cells such as digits. Neither measures seconds or memory in use. Adding 2 to 3 with work 32 and construction 3 returns 5; with work 31 it pays three work units for entry and reads, then stops without a sum.

For the refutation checker, Loom has a proved sufficient pair of allowances for every input of the specified mathematical form, including wrong evidence. That is not a claim about every program, nor a physical resource limit. Lean's own checker shows such a bound can also be proved without Loom.

The difference worth examining is the language-defined accounting and the records, not a claim of mathematical powers unavailable elsewhere.
