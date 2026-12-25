# Proofs about fourteen programs

Five small programs with which a visitor begins, 01 to 05: for these every answer and every price is proved, on every input ([below](#what-is-proved)). The other nine:

Programs of [the shelf](../../../examples/README.md) that check a claim answer yes or no. This folder proves in Lean 4 that the yes is right for [06](../../../examples/06-check-a-double/README.md) (n = 2q), [08](../../../examples/08-prime-proof-tree/README.md) (a number is prime), [09](../../../examples/09-shortest-walk/README.md) (a distance is the shortest), [10](../../../examples/10-pell-least-solution/README.md) (x and y are the least solution of x² − d·y² = 1), [12](../../../examples/12-irreducible-polynomial/README.md) (a polynomial is irreducible over the rational numbers) and [13](../../../examples/13-code-distance/README.md) (a number is the least distance of a binary code). For [11](../../../examples/11-planar-triangle/README.md) it proves less than the page of that program claims: something about the lists of the certificate, and **not** that the graph can be drawn without crossings ([why](#the-step-that-isnt-in-lean)). For [07](../../../examples/07-exact-difference/README.md), a difference, it proves the ending and the price on every input. For [14](../../../examples/14-changing-table/README.md), a table that changes, it proves that a lookup gives the last number stored, and the price. All rests on [the Lean text of edition 3](../E3/README.md), and that folder's checks don't build this one.

## From a program to its theorem

Lean is a program that checks mathematical proofs. In the files, look for the word `theorem` and the name. Are these theorems about the files of the shelf, and not about other programs? [checks/Audit.lean](checks/Audit.lean) reads each file, at its end, and compares it whole with the program of the theorems; `python3 -B checks/check.py` runs that.

| Program | Theorems that say what its answer means | File |
|---|---|---|
| 01 | `First01.whole` | [Shelf/First.lean](Shelf/First.lean) |
| 02 | `First02.whole` | [Shelf/First.lean](Shelf/First.lean) |
| 03 | `First03.whole` | [Shelf/First.lean](Shelf/First.lean) |
| 04 | `First04.whole` | [Shelf/First.lean](Shelf/First.lean) |
| 05 | `First05.whole` | [Shelf/First.lean](Shelf/First.lean) |
| 06 | `answerRun`, `doubleRun` | [Shelf/Double.lean](Shelf/Double.lean) |
| 07 | `everyRun` | [Shelf/Difference.lean](Shelf/Difference.lean) |
| 08 | `primeRun` | [Shelf/Prime/Proved.lean](Shelf/Prime/Proved.lean) |
| 09 | `shelfShortestRun`, `shelfNoPathRun`, `shelfNegativeRun` | [Shelf/Walk/FiniteSound.lean](Shelf/Walk/FiniteSound.lean), [Shelf/Walk/NoPathSound.lean](Shelf/Walk/NoPathSound.lean), [Shelf/Walk/NegativeSound.lean](Shelf/Walk/NegativeSound.lean) |
| 09, how much is enough | `WalkAllowance.enough` | [Shelf/Walk/Price/Allowance.lean](Shelf/Walk/Price/Allowance.lean) |
| 10 | `everyRun` | [Shelf/Pell/Any.lean](Shelf/Pell/Any.lean) |
| 11, less than its page claims | `rotationRun` | [Shelf/Planar/Proved.lean](Shelf/Planar/Proved.lean) |
| 12 | `irreducibleRun`, `productRun` | [Shelf/Poly/Proved.lean](Shelf/Poly/Proved.lean), [Shelf/Poly/Product.lean](Shelf/Poly/Product.lean) |
| 13 | `distanceRun` | [Shelf/Code/Proved.lean](Shelf/Code/Proved.lean) |
| 13, how much is enough | `CodeAllowance.enough` | [Shelf/Code/Price/Allowance.lean](Shelf/Code/Price/Allowance.lean) |
| 14 | `typedReturns`, `typedAnyReturn` | [Shelf/Table/Typed.lean](Shelf/Table/Typed.lean) |

## What is proved

*Run* means a run as `../E3/LoomE3/Run.lean` defines it. The programs are those of the fourteen files `program.json`, compared whole, site by site. Costs and numbers may be of any size.

**Programs 01 to 05** (`Shelf/First.lean`). The input x may be anything: a number, a tuple or a case, nested as you like.

| | What comes back | Price, work / construction |
|---|---|---|
| [01](../../../examples/01-add-and-budget/README.md) | n + 2 for a number n, none for anything else | 3 and an addition / the digits of n + 2; else 7 / 0 |
| [02](../../../examples/02-larger-number/README.md) | the larger of n and 6 for a number n, else none | 4 and a comparison / 2; else 8 / 0 |
| [03](../../../examples/03-recursive-sum/README.md) | 1 + 2 + … + n = n(n + 1)/2 for a number n, else none | a sum over the calls (`sumPrice`); else 8 / 0 |
| [04](../../../examples/04-tuple-sum/README.md) | the sum of a tuple of numbers, 0 for the empty one; none for everything else, also for a tuple with one field that is no number (`answer_numbers`, `otherwise`) | a sum over the fields (`walkPrice`); 10 and the digits of a number / 0 if x is no tuple |
| [05](../../../examples/05-first-rule/README.md) | v for `option.1(v)`, whatever v is, else 0. So a 0 doesn't tell which of the two it was | 4 / 0 always |

An allowance that covers the price gives this answer, exactly the price is paid, and there is no other run. With any other the run is refused: nothing comes back, no wrong number either, and the kind that the refusal names, work or construction, was too small (`whole`). Under a schedule a run may also be interrupted; there is no fourth way (`Behaves.any_run` in `Shelf/ProofTools.lean`, for every program). The edition lets each of the five in with exactly the inputs whose cases are `option`, `order` and `truth` (`enters`).

**Program 06.** On any input at all: if a run returns a value, it is `truth.1(⟨⟩)` if the input is a tuple whose first two fields are naturals n and q with n = 2q, `truth.0(⟨⟩)` if they are naturals and n ≠ 2q, and none otherwise (`answerRun`, `doubleRun`). On two naturals the price is a formula in the numbers of digits, and exactly the allowances that cover it are enough (`whole`).

**Program 07.** On any input x at all, a and b being its first two fields, or none where there is none:

- The program ends in a − b if a and b are naturals and b isn't larger. Otherwise it ends in a failure: `minus` has no rule for what it was called with, namely the answer of the comparison (`order.0(⟨⟩)`, or none if a or b is no natural), a and b (`answer_numbers`, `otherwise`).
- The price has a formula, in the numbers of digits for two naturals, and for all else by what `get` and `compare` cost there (`price_numbers`, `otherwise`). An allowance that covers it is enough, and exactly it is paid; with any other the run is refused (`whole`). Under a schedule a run may also be interrupted; there is no other ending (`everyRun`).

**Program 08.** The input is ⟨n, `claim.0(c)`⟩ with a certificate c. *Prime* means: at least 2, and divided only by 1 and itself (`PrimeNat`).

- If a run returns `prime.0(⟨⟩)`, then the input has this form, and its n is prime (`primeRun`). This holds for every input; that it has the form of a question or that c is a right certificate is not assumed.
- Exactly the right certificates get this answer, provided that the allowance covers the price of the run (`yes_iff_good`, `accepts`). `Good` in `Shelf/Prime/Tree.lean` says what a right certificate is.

**Program 09.** The input is ⟨n, s, t, edges, certificate⟩; an edge is ⟨u, v, ⟨a, b⟩⟩ with naturals, and costs a − b. In the certificates below, S, T, path, pre, cycle and post are lists of naturals, P is a list of pairs of naturals, and v is a natural. A *walk* follows edges in their direction, may repeat them, and may be empty.

- If a run on a certificate ⟨0, S, T, P, path⟩ returns `shortest.0(⟨a,b⟩)`, then `path` is a walk from s to t, it costs a − b, and no walk from s to t is cheaper (`shelfShortestRun`).
- If a run on ⟨1, S⟩ returns `no-path.0(⟨⟩)`, no walk leads from s to t (`shelfNoPathRun`).
- If a run on ⟨2, v, pre, cycle, post⟩ returns `unbounded.0(⟨⟩)`, then for every whole number there is a cheaper walk from s to t (`shelfNegativeRun`).
- Let s and t be among 1, …, n, let every edge join two of these points, and let a or b be 0 in each cost. Then exactly one of the three kinds has a certificate that the program accepts (`graphTrichotomy`).
- How much is enough: let the graph be as in the line before, with m edges. In a certificate ⟨0, S, T, P, path⟩ let S, T and P have n entries, in ⟨1, S⟩ let S have n; for ⟨2, v, pre, cycle, post⟩ nothing more is asked. The certificate may say anything, right or wrong. Let p be the length of `path`, or 0, or that of pre, cycle and post together, and let no number in the input be larger than M. With B = bits(max(6, m, (p + 3) · M)) and k = 9m + 3n + 2p + 10, an allowance of k · (25B + 18 · bits(4B + 4) + 55) work and k · (2B + 6) construction is enough: a run that nobody interrupts returns an answer (`WalkAllowance.enough`). bits(x) is the number of binary digits of x.

**Program 10.** The input is ⟨d, x, y, 0, a0, rows⟩, a row being three naturals.

- If a run returns `pell.0(⟨⟩)`, then the input has this form, a0² < d < (a0+1)², the rows are the first period of the continued fraction of √d (`checkedRows` in `Shelf/Pell/Period.lean`), x and y are positive, x² = d·y² + 1, and every solution in naturals X, Y with Y > 0 has x ≤ X and y ≤ Y (`everyRun`). This holds for every input; nothing about the rows is assumed. (`smallestRun` says the last part for inputs of this form.)
- If a0² < d < (a0+1)², the rows are the right first period, and x, y are the least solution, the program returns `pell.0(⟨⟩)` at some price, without a schedule (`acceptsLeast`).

**Program 11.** The input is ⟨n, edges, 0, ⟨rotations, darts, faces, forest⟩⟩. The points are 0, …, n − 1. Loops, repeated edges, single points and several parts are allowed. Edge e has two *darts*: 2e leaves its first point, 2e + 1 its second.

- If a run returns `planar.0(⟨⟩)`, then the input has this form, with edges between the n points, and `rotations` is a rotation system of the graph with Euler's count (`rotationRun`). This holds for every input; nothing about the certificate is assumed. In detail (`EulerTwo`):
  - Row u of `rotations` has each dart that leaves u once, and nothing else.
  - After dart d comes, *along a face*, the dart that follows the opposite of d in its row, the first after the last. So each dart has one next and one previous dart (`Rotation.one_step`), and the faces are circles.
  - For every connected part that has an edge, points − edges + faces is 2. *Connected* is: by a walk along edges. The faces are those that the rotations make, each counted once. The statement says nothing about the lists `darts`, `faces` and `forest`: the program checks that they fit.

**Program 12.** The input is ⟨f, certificate⟩, f being the whole coefficients, from the constant upwards, as nested pairs ⟨a0, ⟨a1, … ⟨⟩⟩⟩. A number i is written `zrow.0(i)`, or `zrow.1(−i − 1)` if it is negative.

- If a run returns `answer.1(⟨⟩)` or `answer.2(⟨⟩)`, then the input has this form, the last coefficient is 1, and f is irreducible over the rational numbers (`irreducibleRun`). This holds for every input; nothing about the certificate is assumed. *Irreducible* means: f is not a constant, and whenever f = g·h with rational coefficients, g or h is a constant (`Irreducible`). In that definition nothing is asked of leading coefficients, and zeros at the end of a list make no difference; from the program itself constants, lists with a zero at the end, and lists that don't end in 1 never get one of the two answers.
- Exactly the right certificates get these answers, provided that the allowance covers the price of the run (`yes_iff_good`, `accepts`). What a right certificate is stands in `EisenCertGood` and `ModCertGood` in `Shelf/Poly/Certificates.lean`; the limits of [the program's page](../../../examples/12-irreducible-polynomial/README.md) on primes, shifts and degree are part of it.
- If a run returns `answer.0(⟨⟩)`, then the certificate holds two polynomials with whole coefficients, neither is a constant, and f is their product; so f isn't irreducible (`productRun`). This too holds for every input. Exactly the products of two lists that end in 1 and have at least two numbers get this answer (`product_iff`), and every f of the form above that isn't irreducible has such a certificate (`product_exists`).

**Program 13.** The input is ⟨n, G, d, 0, witness, lower⟩. The *words* of the code are the sums of all choices of rows of G, place by place, with 1 + 1 = 0.

- If a run returns `code.0(⟨⟩)`, then the input has this form, each row of G has n places with 0 or 1, some two different words differ in exactly d places, and any two different words differ in at least d (`distanceRun`). This holds for every input. Equal rows are allowed: the statement speaks of different words, not of different choices. Without rows, or with words of no place, there is only one word, and so there is no yes (`least_pos`).
- How much is enough: let G have m rows of n places, all 0 or 1; let the witness be m and n numbers 0 or 1, and let `lower` hold 2^m rows of n of them. They may say anything, right or wrong. With B = bits(max(6, n, m, 2^m, d)) and k = (n + 2) · (2^m + 2m + 4), an allowance of k · (25B + 20 · bits(4B + 4) + 62) work and k · (2B + 7) construction is enough: a run that nobody interrupts returns an answer (`CodeAllowance.enough`). bits(x) is the number of binary digits of x.

**Program 14.** The input is ⟨d, changes, places⟩. A *way* is a list of digits below 4; a change is a way with a number, a place is a way. The table has d levels, so it has the 4^d ways of length d.

- If all ways in the input have length d, the program returns the sum, over the places in the list, of the last number that a change wrote there, or 0 if none did (`typedReturns`). `lastNat` says "last" on the list of changes, without a tree. The price is exact: `totalPrice`, a sum over levels, changes and places. A run that returns a value returns this one at this price (`typedAnyReturn`).
- m changes cost m·(34d + 22) + 1 work and m·(5d + 2) construction, and each number's digits once more in work (`writes_price_fixed`). So a change doesn't become dearer with the number of places, only with the levels.
- If one way is shorter or longer than d, no run returns a value (`whole_outside`). That it ends in a failure is what the evaluator does, and isn't proved.
- On any input whatever, `rawMain` says what is returned (`ordinaryReturned`, `returned_iff`). It shows what the program does not check, see below.

**For whoever copies `read` and `change`** (`Shelf/Table/General.lean`). These hold in every program that has the two definitions, at any place and under any names; what is stored may be any value. A *table* is a tree with d levels everywhere, forks of four, and a value at each leaf.

- A store at a way of length d gives a table with d levels again. In it a lookup at that way gives the value stored, and a lookup at any other way what it gave before (`store_then_look`).
- At a way of another length neither a lookup nor a store gives anything (`outside`).
- With its call, a lookup costs 2 + 6d work and the digits of the way, at most 8d + 2; a store of v costs 34d + 4 work and the header of v, and 5d + 2 construction (`prices`).
- **A wrong shape is not noticed.** The two look only at what lies on the way. A fork with five fields is read without a failure, and the next store through it drops the fifth. A fork with too few fields gets none in the empty places. So a program must build its tables with `zeros` and `change`, or check them (the last examples in `General.lean`; `rawRead` and `rawChange` in `Raw.lean`).

The statements that begin with a run hold for every allowance and every schedule. "Accepts" means that there is an exact price, not named: without a schedule, every allowance that covers it gives this answer, and with any other the run is refused. Without a schedule, the edition lets 06 and 08 in with exactly the inputs whose cases the program knows (`enters_double`, `enters_prime`), so with every question that has a right certificate (`enters_good`); it lets 09 and 10 in with all the inputs named above (`enters_finite`, `enters_noPath`, `enters_negative`, `enters_pell`), and 07, 11, 12, 13 and 14 with exactly the inputs whose cases they know (`enters_difference`, `enters_planar`, `enters_poly`, `enters_code`, `enters_table`).

**A program changed** ([checks/Carried.lean](checks/Carried.lean)). With other names, with its definitions in another order or with new ones, a program keeps its theorems and prices: `run_before` and `returns_after` in [../E3/LoomE3/Renamed.lean](../E3/LoomE3/Renamed.lean). Two examples: 01 under other names behind a new definition (`Carried.whole`), and 11 with its choice `planar` called `drawing` (`Carried.rotationRun`). Neither proves anything about the program a second time.

**A tool for any program** (`Shelf/Meaning.lean`). `P.value f vs` is what definition f of the program P returns on the values vs, or nothing. It satisfies the equation that the body of f writes down (`value_plain`, `value_ruled`). A run that returned a value, with whatever allowance, schedule and input, returned this one (`value_of_run`), and a program whose entry has a value returns it at some price (`returns_of_value`). So a proof about answers needs no steps and no prices, and right and wrong inputs are treated by one equation. The proofs about programs 08 to 13, and what 14 does on any input, are made this way; `Shelf/Loops.lean` has the lemmas on loops, comparisons and rows that 11 and 13 share. Not covered are formulas for prices, and runs that don't return: refused, interrupted, or stopped at a call that no rule matches. The equations alone don't say that a call never returns: where a definition calls itself, a proof must show itself that this comes to an end.

## The step that isn't in Lean

The page of program 11 says that the graph can be drawn in the plane without crossings. Lean proves only the statement above, which is about lists of numbers. From there it takes one classical theorem: *a connected graph with a rotation system in which points − edges + faces is 2 can be drawn on the sphere without crossings.* In short: glue a disk into each face; that gives a closed surface that can be oriented; one with this count is a sphere. Then leave out a point inside a face to come to the plane, and put the parts and the single points beside each other. This theorem isn't proved here, nor is it assumed as an axiom.

## What is not proved

- Anything about the code of an evaluator or about the compiler, or that the Lean text says what the edition's pages say. The Lean text is only compared with them (see [there](../E3/README.md#what-is-only-compared)).
- Anything about `examples/run.py`, which turns your question into an input. For program 14 this includes the step from a position to its way. That two different ways of length d stand for two different positions is proved (`rank_injective_fixed`), not that `run.py` finds the way of a position.
- That the graph of program 11 can be drawn without crossings (see above).
- That every right certificate of program 11 or 13 gets a yes, or that there is one for every graph that can be drawn without crossings and for every code with two different words.
- The other answers of programs 11 (`planar.1`, `planar.2`: the graph can't be drawn without crossings) and 13 (`code.1`, `code.2`, `code.3`), to questions of other kinds.
- That every irreducible polynomial has a certificate for program 12: x⁷ − x − 1 has none, since its degree is above 6 and Eisenstein's test fails for it and for its shift. And that a polynomial is a product if the program returns the number 0: that says only that the certificate was rejected.
- What the answers not named above mean. Program 08 has two more answers, `composite.0(⟨⟩)` and `unknown.0(⟨⟩)`, to questions of other kinds; nothing is proved about them. A rejected certificate says nothing about the claim, and the run need not end in `truth.0(⟨⟩)`: program 09 ends in `option.0(⟨⟩)` if the path is too long or names an edge that isn't there, and 13 with some wrong lists (`refusesTwice`).
- What program 09 does on inputs of another shape, and what the two other answers of program 10 mean, `pell.1(⟨⟩)` and `pell.2(⟨⟩)`, to questions with a fourth field other than 0 (the equation with −1).
- How dear a run is, but for programs 01 to 05, 06 (on two naturals), 07 and 14 (with ways of the table's length), for upper bounds where a program above has a line "How much is enough", and for single inputs of the shelf; that the certificate can be found; that every prime has a certificate for program 08, or for program 10 that right rows exist for every d.

`shelfShortestRun` leaves out two things that the program does check: that `path` has at most n − 1 edges, and that each of its numbers is one of an edge. (The theorem's `path` reads 0 as edge 1 and leaves out numbers that are too large.)

## What to read

To believe the first statement on a program you need not read a proof. Read `Value`, `Program`, `Price` and `Run` in `../E3/LoomE3` (344 lines without comments), and for every statement with the word `Returns` the definitions `Behaves` in `Refused.lean` and `Returns` in `Rules.lean` there; then for 01 to 05 the definitions and the statements in `Shelf/First.lean`, about 70 lines, with one line for each program that says it in the usual signs; for program 06 `program`, `input`, `answer` and `answerRun` in `Shelf/Double.lean`; for 07 `a`, `b`, `everyRun`, `answer_numbers`, `price_numbers` and `otherwise` in `Shelf/Difference.lean`; for 08 `PrimeNat` in `Shelf/Prime/Lucas.lean`, and `yes`, `question` and `primeRun` in `Shelf/Prime/Proved.lean`; for 11 the definitions at the head of `Shelf/Planar/Rotation.lean`, and `yes`, `question` and `rotationRun` in `Shelf/Planar/Proved.lean`, with `edge` and `graph` in `Shelf/Planar/Reads.lean`; for 12 the definitions at the head of `Shelf/Poly/Proved.lean`, and `yes`, `question` and `irreducibleRun` there, with `pl` and `z` in `Shelf/Poly/Arithmetic.lean`; for 13 those at the head of `Shelf/Code/Distance.lean`, and `yes`, `question` and `distanceRun` in `Shelf/Code/Proved.lean`; for 14 `input`, `lastNat`, `totalPrice`, `typedReturns` and `typedAnyReturn` in `Shelf/Table/Typed.lean`, `encTree` and `encWay` in `Shelf/Table/Copy.lean`, and for the two definitions `Full` in `Shelf/Table/TableMath.lean` and the three statements in `Shelf/Table/General.lean`; for 11 and 13 the short definitions `sumTo`, `count`, `row`, `rows` and `at_` in `Shelf/Loops.lean`; for 09 and 10 about 50 lines: `Edge`, `Walk`, `cost` in `Shelf/Walk/WalkMath.lean`, the definitions at the head of `Shelf/Walk/Join.lean`, `inputV` in `Shelf/Pell/LoopBridge.lean`, `least` in `Shelf/Pell/Least.lean`, `Row`, `rowOK` and `checkedRows` in `Shelf/Pell/Period.lean`, and the statements (that on 10 is `everyRun` in `Shelf/Pell/Any.lean`). `Shelf/Proved.lean`, `Shelf/Double.lean`, `Shelf/Difference.lean`, `Shelf/Table/Typed.lean` and the files `Proved.lean` of 08, 11, 12 and 13 have for the main definitions an example where each holds and one where it doesn't. The rest, more than 13,500 lines, is proof or the text of a program, and Lean's kernel checks it. A machine compares the programs with the shelf's files (`checks/Audit.lean`).

This list was made by hand. `python3 -B ../E3/checks/fingerprints.py --under LoomE3.ShelfPrime.primeRun` names every definition of ours under that statement, as Lean's kernel holds it, the program's own text and Lean's small helpers included.

## Whose mathematics

None of it is new. The criterion behind program 08 goes back to É. Lucas; that the prime factors of n − 1 are enough is in D. H. Lehmer's paper of 1927, and the tree of certificates is V. R. Pratt's (*Every prime has a succinct certificate*, 1975). That a rotation system gives a drawing on a surface is usually credited to L. Heffter (1891) and J. Edmonds (*A combinatorial representation for polyhedral surfaces*, 1960); the count is Euler's. The first test behind program 12 is G. Eisenstein's (1850), found before him by T. Schönemann (1846); that a factor with rational coefficients gives one with whole coefficients is C. F. Gauss's lemma (*Disquisitiones arithmeticae*, 1801, article 42); comparing degrees of factors modulo several primes is in textbooks on computer algebra. That the least distance of a linear code is the least number of ones in a word other than 0…0 is in every textbook on codes.

## Check

Lean and Python as for [../E3](../E3/README.md#build-and-check). In this folder:

~~~
python3 -B checks/check.py             builds; the kernel again from nothing, ../E3 included; nothing under a theorem moved, no axiom beyond Lean's three; the pins and the shelf's programs
python3 -B checks/check.py --fresh     the same from nothing, in a temporary folder
python3 -B checks/check.py --faults    after a build: plants eighty-six faults in copies; each must be noticed, and an honest file must pass
~~~

Run it after a change of the fourteen programs or of `../E3`: a change of any of them breaks the check.

**The guard** is `../E3/checks/fingerprints.py`: a process of its own gives everything to Lean's kernel once more and reads the finished statements, and every definition under them, from what the kernel then holds. It runs nothing of a proof file, so no instance, notation, macro or name there can make a changed theorem look like the old one. If a number moves, see [there](../E3/README.md#build-and-check). **The pins**, `checks/Audit.lean`, are the text for you to read: each main theorem once more, in the words of `../E3`.

**You add a program?** Its files into `Shelf.lean`; a row into `PROGRAMS` in `checks/check.py`; in `checks/Audit.lean` the names of its theorems into `named`, each statement once more as an `example`, and a line `same` at the end. Then `python3 -B ../E3/checks/fingerprints.py --write`, and commit the list with the rest.

**What no check in this folder notices:**

- That a *new* theorem says less than it seems to. Its number is new too, and the pins are read with the signs that the proof files leave behind. So before you write a new number, look in the new files for `notation`, `macro`, `syntax`, `elab` and `instance`, and for a definition that has the name of one of Lean's or of `../E3`.
- What a proof file does to Lean or to this machine while it is built: it can run any code. Changed compiled files don't help it, since the kernel reads what is in them; the check also compares the sources before and after. Whoever doesn't trust the author builds on a machine that is then thrown away.
- What a changed `lakefile.toml` does: it can take files from somewhere else under the names of these folders. Read every change of one.
- A changed file of the shelf together with a proof file that meddles with the audit: that comparison, unlike the fingerprints, runs beside the code of the proof files.
