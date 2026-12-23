# Six mathematical results of the outside contributor, read by a mathematician

**No result is returned. All six get PASS WITH NITS.** We found no false theorem, no wrong answer and no wrong price in any run that we repeated. With one exception, scale 0 in 0444, we found no wrong certificate that a whole program accepts at the sizes it was made for.

| Result | Verdict | The main nit | Correction |
|---|---|---|---|
| 0416 + 0420, digit algorithms in Lean | PASS WITH NITS | two of the four parts of a price are copied, not proved; short division differs from the evaluator | `lean/1-whole.patch`, `lean/2-text.patch` |
| 0419, colourings without sums | PASS WITH NITS | one count is too low by a factor of 2; some text is out of date | `colour/fix.diff` |
| 0423 + 0426, large certificates | PASS WITH NITS | nothing checks that the parts of a split run concern one object; most of the memory column measures the launcher | `large/0423.diff`, `large/0426.diff` |
| 0427, queue, heap, map, set | PASS WITH NITS | the text doesn't say that keys must be natural numbers | `struct/fix.patch` |
| 0435 + 0436, seven operations | PASS WITH NITS | the generator builds an unsound matrix check above size 64; one sentence about primes promises too much | `certs/domain.patch` |
| 0444, a hundred digits | PASS WITH NITS | with scale 0 every program certifies the digits 0 | `digits/words.patch` or `digits/scale-zero.patch` |

**Still open**
- **Owner: the price of a short division.** The contributor's new row says a+4 steps (a is the number of binary digits of the dividend). The evaluator charges 2(a+4). It belongs with the undecided price of `and`, `or`, `xor`.
- **Owner or contributor: scale 0 in 0444.** `words.patch` only says it. `scale-zero.patch` refuses it, but then all price tables must be made again. I'd take the second, since a yes should not depend on a line in the text.
- **All patches are PROPOSED.** Each applies to the contributor's branch. They change delivered bytes, so they should go in as errata or a new delivery with new digests.
- **Not checked by us:** see NOT RUN at the end.

Statements are INFERENCE from our own work unless marked. Four subagents did the reading of 0416/0420, 0419, 0423/0426 and 0427. I read their notes and repeated a few of the deciding points; I did 0435/0436 and 0444 myself. Details with file and line are in the `NOTES.md` of each folder.

## 1. The claims

Nothing is new as mathematics, and where the contributor speaks of novelty, it says so itself.

| Result | The contributor's claim (SOURCE) | As I would say it | Larger than shown? | Usual names |
|---|---|---|---|---|
| 0416/0420 | "counted digit schedules and their price bounds kernel-checked" | For all sizes, seven functions on lists of binary digits give the right number. A step counter written into them stays within the step part of the price | A little: only the steps and the room for the result are bounded, not the whole price | column multiplication, restoring division, Horner's rule |
| 0419 | "all eight lower certificates checked; both small impossibilities checked" | S(1..5) ≥ 1, 4, 13, 44, 160 and S(3) ≤ 13. For equal steps, W(2,3) = 9, W(2,4) > 34, W(2,5) > 177 | No | Schur and van der Waerden numbers |
| 0423/0426 | "all four … runs accepted"; "104/104 … whole runs complete" | Four programs say yes exactly to the (10,3) and (50,7) Moore graphs, squares of side 112 cut into 21 different squares, and Hadamard matrices of order 32 | No | Petersen and Hoffman–Singleton graphs, Duijvestijn's square, Sylvester's matrix |
| 0427 | "Four immutable representations, updates/queries and E3 invariant checkers delivered" | With natural keys and valid structures, the operations are right and keep the invariant. There is no deletion | No | two-list queue, leftist heap, AVL tree |
| 0435/0436 | "All five families have exact proposed E4 checking programs"; 18 of 24 runs match | Five small programs for five fixed shapes; a yes proves the fact for the input shown | One sentence: "A given 200-digit number" has such a proof. It was built to have one | Pocklington, Pratt, Kronecker substitution |
| 0444 | "five hundred-place outputs actually verified" | Two whole numbers l ≤ S·x ≤ h are computed, and both ends have the same 100 decimals | No | bisection, Machin's formula, interval arithmetic |

## 2. The proofs

| Result | The hypothesis that does the work | Missing or never satisfied? |
|---|---|---|
| 0416/0420 | no leading zero in the divisor and in the shift amount; divisor > 0 | None missing. The price theorem for division by zero is true by definition. The price theorems of 0416 count no algorithm; 0420 replaces them |
| 0419 | the program holds the full list of forbidden triples | None missing. "1 has the first colour" is allowed, since colours can be renamed |
| 0423/0426 | symmetry together with "adjacent + common neighbours = 1" for every pair | None missing for whole runs. For split runs the outside check of the parts is promised, but nobody does it |
| 0427 | true stored rank or height; strict bounds handed down the tree | Natural keys: missing in the text. The text claims amortized cost only for one line of history, and that limit is needed |
| 0435/0436 | n = kq+1 with n < q² for primes; N·255² < 2²² for matrices | The second stands in the text, not in the generator |
| 0444 | S ≥ 1; every left-out rest is below 2 units | S ≥ 1 stands in the text, not in the program |

The Lean files were compiled again with Lean 4.8.0. They use only the three standard axioms, and nothing is assumed without proof. Nine of twelve planted faults are refused. The other three pass because they set a copied, unproved price part to 0.

## 3. Wrong and right certificates

| Kind | Tried | Wrong one accepted | Right one refused |
|---|---|---|---|
| Colourings, trees | every input the program can tell apart, in small cases; 550 changed trees | none | trees with renamed colours, colours named 1 to 3 |
| Graphs, square, Hadamard | 53 wrong ones on the evaluator; 5,115 damaged ones in our own reader | none for whole runs. **Three parts about two different objects each answer 1** | other sizes, by design |
| Queue, heap, map, set | all 11,973 small values for each checker; 174,091 larger ones | none | none |
| Primes, factorizations | 145,491 single steps, 60 changed chains | none | **most primes**: 5, 11, 13, 17 … Below a million only 3.3 % have this kind of certificate |
| Matrices, polynomials | 5,000 changed cases, with carries | **at size 65**, outside the stated range: 32,321 passes for 4,226,625 | entries of 256 or more, other shapes |
| 3-colourings of a graph | 30,000 graphs on 12 points | none | none in these |
| Hundred digits | 153,270 brackets | **⟨0, 10¹⁰⁰, 0, 1⟩ "proves" sqrt 2 = 0** | very coarse brackets stay "undecided", which is honest |

The three accepted cases were also run on the evaluator. Our searches were seen to fail with planted faults.

## 4. The runs

The evaluator of main and the one with the four patches for the seven operations were built here with OCaml 4.14.1.

| Drawn by lot | Runs | Answer and price | Record |
|---|---:|---|---|
| 0435 and 0444 | 16 | 16 equal | 12 equal byte for byte; for 4 no digest is given |
| 0419, whole runs / parts | 16 / 8 | all equal | 16 equal / 8 from an older evaluator, not comparable |
| 0426 / 0423 | 16 / 8 | all equal | 16 equal / 8 from an older evaluator, not comparable |
| 0427 | 52, and all 24 of its evaluator runs | all equal | from an older evaluator, not comparable |

0416/0420 has no evaluator runs to draw from. Instead, 2,877 runs of our own compare its price rows with the evaluator. Short division differs in all 130 cases, as said above. The rows for `and`, `or`, `xor` agree only with the count R+1 (R is the room for the result), which is not decided. The Lean product row gives only room and steps. Everything else that both sides price is equal.

**Runs that the contributor could not finish or left out now have an answer, with exactly the predicted price:**
- the right 200-digit prime (809 seconds, record of 226 MB);
- the matrix products of size 32 and 64 (record of 1.5 GB for size 64);
- all ten digit computations at 50 and 200 places;
- the colouring of 1 to 481 in six colours (record of 9.3 GB).

## 5. The hundred digits

- **By hand for e:** 89 terms count, since 88! < 2⁴⁴⁸ < 89!. Each may lose less than one unit, and the rest is below 2 units. So the width is 91 units, as delivered.
- **By hand for pi:** 95 terms for 1/5 and 28 for 1/239 give 16·97 + 4·30 = 1,672 units, as delivered. One unit is 2⁻⁴⁴⁸, about 10⁻¹³⁵.
- **Where a rounding could hide:** not in the sums, and not in the step to decimals, because both ends must agree. It hides in the scale, which the answer doesn't show; that is the nit above. Also, the digits are cut, not rounded: for pi and the golden ratio, rounding would raise the 100th place by one. The report says "truncated".
- **Second source:** other formulas in whole numbers (Chudnovsky for pi, three different atanh terms for ln 2, integer square roots). All 20 values at 25 to 200 places are equal.

## 6. The prices

| Result | For all sizes | Only measured |
|---|---|---|
| 0416/0420 | steps and room for the result, proved | reading cost and working space: copied, equal to the evaluator on our grid where Lean has them |
| 0419 | the bound for work and construction, proved on paper | exact prices |
| 0423/0426 | the rule for computing a price | the totals |
| 0427 | the bounds, but very loose (at least 184 times the real events). "O(n log n)" holds for events, not for work, which grows like n log² n | the tables |
| 0435/0436 | no formula is claimed | everything |
| 0444 | "work grows at most like d³" for d places is right | the tables; "52 times cheaper to check" holds at 100 places only |

We add three formulas. The first two are fitted and then tested at other sizes, not proved; the third was tested on random queues:
- a matrix check of size N takes 97N² + 160N + 73 events;
- a Hadamard check of order n takes 10n³ + 63n²/2 + 53n/2 + 12 events;
- exact prices for the queue are in `struct/NOTES.md`.

## 7. Which two I would show a mathematician

*What is this language for?* I would show **the three-colour problem (0419)** and **the square root of 2 to a hundred places (0444)**.

**The three-colour problem.** Colour the numbers 1 to 13 with three colours so that a + b = c never happens in one colour. Here is a solution: A B B A C C C C C A B B A. You can check it with a pencil. For 14 numbers there is none. To show that, one needs a tree of forced choices that ends in a contradiction on every branch.

So one small question has both kinds of answer: an example, and a proof that no example exists. The program checks each, and it doesn't matter who found them. The second check costs over a thousand times as much work as the first (3,347,747 against 2,937). The language states that price, and another reader who follows the same rules gets the same number.

**The square root of 2.** Someone hands you two whole numbers and says that they enclose the root. The program squares both, compares, and prints the decimals on which both ends agree. If they don't agree on all hundred, it says "undecided". At this length, checking costs about a fiftieth of the work of finding the numbers. A mathematician sees at once why the digits are right.

Two warnings belong to it. The program must first refuse scale 0. And it uses operations that are only planned for the next edition.

**Why not the others**
- **Digit algorithms in Lean:** they are about the language's own arithmetic. They matter to those who build it. A visitor would see a proof in Lean, not a use of Loom.
- **The four large certificates:** handsome objects, but the idea is the same as in the colouring, and nobody can follow a record of five gigabytes. The first question would be why a check of 1,225 pairs of points needs one.
- **Queue, heap, map, set:** textbook structures. Their exact prices interest a programmer more than a mathematician.
- **Primes and products:** the nearest rival. But the 200-digit prime was built for the purpose, and 5 has no such certificate. That would be the first question, and the answer is disappointing until the certificates allow several prime factors. The price of `and`, which the prime check uses, is also undecided.

What neither example shows: that Loom is faster or finds anything new. Computer algebra systems do both computations in an instant. What Loom adds is a fixed meaning, an exact price and a record that someone else can check. The records are its weak side today: the proof for 14 numbers writes two gigabytes.

## NOT RUN

- The upper bounds S(5) ≤ 160 and W(2,5) ≤ 178, which the contributor only cites.
- 84 of the 104 runs of 0426, and most of the part runs of 0419 and 0423. Our own tests of their programs cover part of this.
- The wrong 200-digit prime on the evaluator; its answer 0 comes from my own reader.
- Compiled programs, the older evaluator, Windows. The C code behind the contributor's Lean comments was not read, so its sentences "as in the C code" are unchecked.
- The literature, except one page range that was looked up on the web. No outside file was used for the results.
- The contributor's own check scripts, by rule. Some of its generators were read and then used to build starts.

Lessons: ask of each certificate program what the answer does not say. All three false acceptances came from a number that stands only in the text or the input (the scale 0, the size 65, which object the parts concern), not from an error in the mathematics.
New ideas: (1) let a checker return the statement it proved, for example ⟨1, n, r⟩ or ⟨1, S, D, digits⟩, instead of a bare yes (library); (2) prime certificates with several prime factors of n−1, which would reach every prime (library); (3) a small program that joins the parts of a run after comparing their inputs (library); (4) a short form of the record, since size and not arithmetic is the limit (evaluator); (5) decide the short division together with `and`, `or`, `xor` (owner).
