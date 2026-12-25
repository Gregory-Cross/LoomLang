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

## What a record can tell us

That mathematical yes assumes the intended conditions were handed to the correct checker and it ran by the written rules. An emitted yes alone does not establish this.

Suppose you receive the answer 5 and a bill. You need to know which program and input they belong to. Loom's reference record gives the ending and a sequence of events with their costs. It lets a reader inspect more than the final number. A record of an unpaid operation is not evidence that the operation happened successfully.

But a record is a report from a program. It does not prove, merely by existing, that the program obeyed the rules, that the compiler produced the intended program, or even that its input was your question. Those are separate checks. Some of Loom's records can be checked against the reference rules today; this is not a claim of complete independent verification.

Here is the account rule: initial allowance equals total paid plus remaining balance, separately for work and construction. A theorem of the reference rules says that if an uninterrupted run returns, or fails because no case fits, with one allowance, giving more yields the same outcome and price. Refusing a short allowance is not such a finish. This concerns the mathematical rules of the language. A real process may stop for other reasons. For instance, its output capture may fill up. In that case, a missing answer must stay missing.

## A price you can work out

The program on the first page adds the constant 2 to its input n. How much work is enough for any natural number n? Write bits(x) for the number of binary digits of x, counting zero as one digit. Put a = bits(n), b = 2, m = max(a,b), and p = bits(2(a+b+2)).

The exact price for the whole program is:

- Work = 3 + a + b + 3(m+1) + 4p.
- Construction = bits(n+2).

The three units are entry and two reads. The rest is the price rule for addition. For n = 4, a = 3, b = 2, m = 3 and p = bits(14) = 4. Work is 3+3+2+12+16 = 36, and construction is 3. The answer is 6. An admissible non-number instead returns none and costs (7,0). Lean's theorem about this exact shelf program, First01.whole, says that for every admitted input, without outside interruption, an allowance covering its two prices gives its answer at exactly that price. Less on either axis gets a refusal. This is not a sample estimate, nor a method for inferring a price formula for any program.

The same sort of result can be useful for a less simple question. Take the checker for a cheapest walk in a directed graph. It checks evidence for a cheapest walk, evidence that no walk exists, or evidence of walks with arbitrarily low costs. A proved sufficient allowance uses the number of vertices and edges, the length of the offered walk evidence, and an upper bound on the numbers in the input. The theorem covers properly shaped evidence even when it is mathematically wrong. It guarantees an answer from the written rules, not an accepted certificate. This is a useful distinction: one need not already have a correct certificate to budget its checking. The guarantee is not about all imaginable input shapes or the physical running time.

## What we know from proofs and tests

Lean is a program for checking mathematical proofs. A theorem is universal only within its stated premises. A test establishes a particular observation, not the universal theorem.

| Question | Evidence and its limit |
|---|---|
| Does a mathematical yes mean the claim holds? | Source theorems for particular checkers establish this under the written evaluation rules. The theorem must actually express the intended mathematical claim. |
| Can we set enough logical allowance? | First01.whole gives an exact price; WalkAllowance.enough gives a sufficient price on shaped inputs. Neither is a physical time or memory bound. |
| Did those theorems refer to the actual program? | The shelf proof audit compares the decoded program with the theorem's program. It does not establish faithfulness of every possible input translator. |
| Did the implementation obey the rules? | An earlier Linux workshop reproduced the aggregate record hash and length in each of 13 suites, totaling 904 evaluator runs. That does not mean 904 independently derived expectations. One compiled example and the evaluator also produced identical bytes. These are tests, not a proof of the compiler. |
| What if a run cannot be checked? | The two incomplete comparisons above remain incomplete. They count neither as agreement nor as disagreement. |

A proof that a yes is sound may say nothing about finding the evidence. A price theorem may guarantee an answer only on a narrower class. Neither proves that a compiler's machine code realizes the reference rules. We need to state the path from the question to the theorem and from the theorem to the executable separately.

## We built a judge; Lean already offers one

To check a submitted proof, one needs both the proof and the precise statement, including its definitions. We built tooling to replay compiled Lean declarations in a fresh kernel environment, and to compare saved fingerprints of theorem statements and the definitions on which they depend. The fingerprints tell us if the exact recorded representation has changed. They aren't a judgment of whether two different representations express equivalent mathematics.

Lean 4.35 introduced two maintained commands, lake check for project proof replay and lake comparator for comparing named theorems in a solution with a separately trusted challenge and checking proofs. The latter can use independent proof checkers. These jobs overlap ours. If asking someone to submit a new proof, we would prefer the maintained comparator with its documented trust and platform requirements. Our project-specific correspondence checks, such as the identity of a theorem's program and language edition, still belong beside it.

We read the documentation and source for these commands, but did not run the newer version against the Loom proofs. No migration or platform compatibility result follows. A separate trusted challenge still needs to mean the mathematical thing we actually wanted.

## No job has yet needed Loom

Our direct Lean refutation checker shows that even soundness plus a proved logical count does not require Loom. The difference is that its count is specific to the checker, whereas Loom has language-defined prices and a common record format. That difference is not evidence of a research advantage.

We also tried a small discovery without Loom. We asked what expression can be squared and added to (xu+yv)² to get (x²+y²)(u²+v²). We froze 41 bilinear candidates with coefficients −1, 0 or 1, up to sign, and enumerated them on the 81 quadruples from those same three integers. One survived, xv−yu. A separate computer algebra calculation found the same factor without the search, and a short Lean proof established the identity for all integers. We recorded the finite results and reproduced them. It is a classical identity, not a discovery of new mathematics. The existing stack did the job.

These are small trials. They give neither a proof that nothing could be done better in Loom, nor evidence that building another language improves mathematical discovery. We should not turn features into claims of usefulness without a task that needs them.

## What we would try first another time

Start with one mathematical question where two existing descriptions could genuinely help each other. Keep the existing calculation and proof tools. Record candidate statements, exactly which objects they concern, the correspondence between descriptions, and whether each statement has been tested, refuted or proved.

Before building a language, compare that workflow with a straightforward use of the existing tools on the same question. Choose the test cases before seeing the answers. Measure the effort needed to produce and verify the result, not only the speed of a calculation. Count negative results too. For example, try transferring shortest-walk certificates after small changes to graphs. Compare against recalculation and existing incremental graph methods, using the same predeclared graph edits, budget and checking requirements. A proposed pilot bar: reduce measured preparation and independent verification effort by at least a quarter, without reducing checkable coverage. If no improvement survives independent checking, stop adding machinery. If a checked connection between descriptions makes a real difference, build only the machinery that helped.

That method does not need Loom. It is the next experiment, not a result we already have. See the accompanying claim list for exact source locations and earlier evidence.
