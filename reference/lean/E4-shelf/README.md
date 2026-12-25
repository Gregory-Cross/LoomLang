# Proofs about programs of edition 4

[The shelf](../../../examples/README.md) has small Loom programs. This folder proves in Lean 4 what the answers of twenty-two programs mean: nine that both editions run (01 to 05, 09, 11, 12 and 14), and thirteen written for [edition 4](../E4/README.md), which can multiply, divide and work on binary digits in one step. Of the thirteen, three are programs of edition 3 written anew, and take the same inputs:

- 08, a certificate that a number is prime ([its page](../../../examples/08-prime-proof-tree/README.md)): `data/08-prime-proof-tree.json`
- 10, the least solution of x² − d·y² = 1 ([its page](../../../examples/10-pell-least-solution/README.md)): `data/10-pell-least-solution.json`
- 13, the least distance of a binary code ([its page](../../../examples/13-code-distance/README.md)): `data/13-code-distance.json`. Only one of its 38 definitions is written anew: `xor`, for which edition 3 compared two bits, is now one operation.

For 08 it also proves [a formula in the size of the input](#what-a-check-may-cost) that is always enough to pay for the check; for 10, 23 and 25 such a *cap* stands on their pages. For 16 it proves the exact price of every input, for 17 the exact price of every right question and [an allowance that is always enough](#what-is-proved). All rests on [the Lean text of edition 4](../E4/README.md), and the mathematics is taken from [the proofs on edition 3](../E3-shelf/README.md).

Ten are written for edition 4 alone:

- 16, one power shows that a number k·2^e + 1 is prime: `data/16-proth-prime.json`
- 17, equations in 0 and 1 that have a solution, or none: `data/17-binary-equations.json`
- 18, does a sorting network sort every input: `data/18-sorting-network.json`
- 19, how many primes are below n: `data/19-primes-below.json`
- 20, a graph with no s points all joined and no t all apart: `data/20-ramsey-graph.json`
- 21, k colours are enough for a map, and fewer are not: `data/21-colours.json`
- 22, do two circuits agree on every input: `data/22-circuits.json`
- 23, conditions that no choice of true and false satisfies: `data/23-refutation.json`
- 24, linear inequalities have a solution, or none, or a value is the best: `data/24-linear-inequalities.json`
- 25, a polynomial is a sum of squares, so never negative: `data/25-never-negative.json`

And ten definitions that compute with negative numbers, `data/signed.json`, and nine more for fractions, `data/fractions.json`. If `docs/start` has pages for visitors on them, the files there are the same.

If the shelf has one of these ten programs, or 10 in edition 4, its file there is the same as here, byte for byte; the check compares them and names what the shelf doesn't have.

## From a program to its theorem

Lean is a program that checks mathematical proofs. In the files, look for the word `theorem` and the name. Are these theorems about the files of the shelf, and not about other programs? [checks/Audit.lean](checks/Audit.lean) reads each file, at its end, and compares it whole with the program of the theorems; `python3 -B checks/check.py` runs that.

| Program | Theorems that say what its answer means | File |
|---|---|---|
| 01 to 05 | `First01.whole` to `First05.whole` | [Shelf4/First.lean](Shelf4/First.lean) |
| 08 | `primeRun` | [Shelf4/Prime/Proved.lean](Shelf4/Prime/Proved.lean) |
| 09, 11, 12, 14 | `Older09.shortestRun`, `noPathRun`, `unboundedRun`; `Older11.rotationRun`; `Older12.irreducibleRun`, `productRun`; `Older14.returns`, `anyRun` | [Shelf4/Older.lean](Shelf4/Older.lean) |
| 10 | `smallestRun`; `capped`, how much is always enough | [Shelf4/Pell/Acceptance.lean](Shelf4/Pell/Acceptance.lean), [Cap/Whole.lean](Shelf4/Pell/Cap/Whole.lean) |
| 13 | `distanceRun` | [Shelf4/Code/Proved.lean](Shelf4/Code/Proved.lean) |
| 16 | `prothRun` | [Shelf4/Proth/Proved.lean](Shelf4/Proth/Proved.lean) |
| 17 | `sat_any_iff`, `unsat_any_iff` | [Shelf4/Rows/Whole.lean](Shelf4/Rows/Whole.lean) |
| 18 | `check_run_sound` | [Shelf4/Network/Sound.lean](Shelf4/Network/Sound.lean) |
| 19 | `countRun` | [Shelf4/Count/Proved.lean](Shelf4/Count/Proved.lean) |
| 20 | `graphRun`, `graphReturns` | [Shelf4/Graph/Answered.lean](Shelf4/Graph/Answered.lean) |
| 21 | `coloursRun`, `returns` | [Shelf4/Colours/Proved.lean](Shelf4/Colours/Proved.lean) |
| 22 | `circuitsRun`, `yes_iff` | [Shelf4/Circuits/Answered.lean](Shelf4/Circuits/Answered.lean) |
| 23 | `refutationRun`, `accepted`; `capped`, how much is always enough | [Shelf4/Refute/Proved.lean](Shelf4/Refute/Proved.lean), [Cap/Whole.lean](Shelf4/Refute/Cap/Whole.lean) |
| 24 | `inequalitiesRun`, `one_is_accepted` | [Shelf4/Inequalities/Answered.lean](Shelf4/Inequalities/Answered.lean), [Exists.lean](Shelf4/Inequalities/Exists.lean) |
| 25 | `squaresRun`, `neverNegative`, `accepted`; `capped`, how much is always enough | [Shelf4/Squares/Proved.lean](Shelf4/Squares/Proved.lean), [Cap/Whole.lean](Shelf4/Squares/Cap/Whole.lean) |
| negative numbers | `add_value` and nine more, `mainRun` | [Shelf4/Signed/Proved.lean](Shelf4/Signed/Proved.lean) |
| fractions | `add_value` and eight more, `mainRun` | [Shelf4/Fractions/Proved.lean](Shelf4/Fractions/Proved.lean) |

## From the bytes of a file

The theorems below speak of a program as Lean holds it. `Shelf4/FromFile` goes back to the file that you keep. A *start document* is what `examples/run.py` makes of a program and an input (`--prepare --records FOLDER` writes it). "A run of these bytes" is a run of what the reader of [edition 4's Lean text](../E4/README.md) hands over for them; that this is what the file says, and all that it says, is [proved there](../E4/THEOREMS.md) (item 54).

- Programs 08, 10 and 13: if a run of a start document that carries the program returns the yes, then what the page claims is true of the numbers in this document, whatever they are (`FromFile.prime_any`, `pell_any`, `code_any`). *Carries* means: the members `program` and `declarations` are those of `program.json`, with their parts in the same order, and `pool` has all its labels. All else may differ: other labels in the pool, blanks, the order of the document's own members, a planned interruption, and the profile, of edition 3 or 4. The documents of `run.py` for these three ask for the profile of edition 3, and the reader is that of edition 4's Lean text, which takes both. For program 10 it is the file `program.json` of its folder and no other version of the program. For the first input of each page the numbers are filled in: 7 is prime (`prime_file`), 3, 2 is the least solution for 2 (`pell_file`), 3 is the least distance of the code with the row 111 (`code_file`). As statements these three say no more than their claims, which are true without any file; that the numbers are those *of the file* is said by `says08`, `says10` and `says13`, and by the theorems for any file.
- Programs 03 and 06, small ones, in the same way for any such file (`sum_any`, `double_any`): a number that 03 returns is 1 + … + n for the number n in the document, and the yes of 06 means n = 2q for its two numbers.
- Program 01: the document of its first input has a run, and every run of it returns 5 and pays 32 work and 3 construction (`sum_file`).

**Still to be believed:** that the evaluator reads the document and runs it as this text says (compared, not proved), and that `run.py` made the document of your question.

## Program by program

What is proved of the shelf's programs of edition 3, and where. *Carried* means: there is one proof, on edition 3, and a theorem on whole programs brings it over with its prices; the program is the same file for both editions. *Its own* means: another program with its own proof.

| Program | Edition 3 | Edition 4 | Proved | Not proved |
|---|---|---|---|---|
| 01 to 05 | yes | carried | the answer and the exact price of every input | – |
| 06, 07 | yes | by `returned_back` and `Behaves.carry`, not written out | 06: n = 2q; 07: the difference; both with their prices | – |
| 08, 10, 13 | yes | its own | the yes is right, for every input; 08 and 10: how much is always enough | what the other answers mean |
| 09, a shortest walk | yes | carried | each of the three kinds of yes is right, and exactly one kind has a certificate that is accepted. For inputs of the written form | what the program does on inputs of another form; the price; what a refusal means |
| 11, a drawing without crossings | yes | carried | the yes means a rotation system with Euler's count, for every input | that the graph can be drawn ([why](../E3-shelf/README.md#the-step-that-isnt-in-lean)); that every right certificate gets a yes; the price |
| 12, no factors | yes | carried | two of its answers mean irreducible over the fractions, the third means a product, for every input; exactly the right certificates get one of the first two; the prices of the shelf's first two inputs | that every right product gets the third (for edition 3 it is proved: `product_iff`); other prices; that every irreducible polynomial has a certificate: some have none |
| 14, a table that changes | yes | carried | the sum of the numbers last written, at a price with a formula, if every way has the depth of the table; if a way has another length, no answer. On any other input: the answer, if there is one, is what `rawMain` says (`anyInput`) | the price on inputs of another form |
| `read` and `change` of 14 in a program of your own | yes | its own copy of the text, read from edition 3's files | store, then look up; the price of each call | anything about values that are no tables |

## What is proved

*Run* means a run of edition 4 as `../E4/LoomE4/Run.lean` defines it. Numbers may be of any size. An *allowance* is what a run may spend, a number for work and one for construction; it *covers* a price if neither number is smaller. A run that lacks allowance is *cut off*. A *schedule* says where a run is interrupted from outside.

**Any program of edition 3** runs here as it did there: the same end, the same events at the same prices, for every input and allowance (`same_runs`, `Behaves.carry` in `Shelf4/Carry.lean`). Edition 4 lets in the same starts too, with every program, input and schedule (`enters_on4` in `Shelf4/Enters.lean`). And what a run returns here, with whatever allowance and schedule, a run returns there (`returned_back`). So what [the proofs on edition 3](../E3-shelf/README.md) say of the shelf's programs 01 to 14 holds on edition 4 too, without a second proof. The theorem speaks of values of both editions; `lift` and `lower` in `Shelf4/Content.lean` turn one into the other. (`Edition3.same_runs` in `../E4` says the same of a copy of edition 3's definitions.)

**Programs 01 to 05** (`Shelf4/First.lean`) have on edition 4 the answers and prices that [the table there](../E3-shelf/README.md#what-is-proved) lists, on every input. The check reads the shelf's five files with the readers of both editions.

**Programs 09, 11, 12 and 14** (`Shelf4/Older.lean`) mean on edition 4 what [the page on edition 3](../E3-shelf/README.md#what-is-proved) says, word for word, with the names in the table above; the prices given there for 12 and 14 hold too. The check reads the shelf's four files with the readers of both editions. Whoever writes a program for edition 4 with `read` and `change` of 14 in it finds what holds for them in `Shelf4/Table.lean`: `store_then_look`, `outside` and `prices`.

**Program 08.** The input is ⟨n, `claim.0(c)`⟩ with a certificate c. *Prime* means: at least 2, and divided only by 1 and itself (`PrimeNat`).

- If a run returns `prime.0(⟨⟩)`, then the input has this form, and its n is prime (`ShelfPrime.primeRun`). This holds for every input, allowance and schedule. The statement is word for word that of edition 3.
- Exactly the right certificates can get this answer (`yes_iff_good`), and without a schedule they get it from every allowance that covers the price of the run (`accepts`). `Good` in `Shelf4/Prime/Tree.lean` says what a right certificate is.
- With an allowance that covers the formula below, and without a schedule, there is a run, and only one; it is not cut off; it returns a value; it pays no more than the formula says; and the value is the yes exactly if the certificate is right (`Cost.enough`, `enough_good`). This holds for every input that the edition lets in, also for wrong and misshapen certificates.

**Program 10.** The input is ⟨d, x, y, 0, a0, rows⟩, a row being three naturals.

- If a run returns `pell.0(⟨⟩)`, then the input has this form, a0² < d < (a0+1)², the rows are the first period of the continued fraction of √d (`checkedRows` in `../E3-shelf/Shelf/Pell/Period.lean`), x and y are positive, x² = d·y² + 1, and every solution in naturals X, Y with Y > 0 has x ≤ X and y ≤ Y (`ShelfPell.smallestRun`). This holds for every input, allowance and schedule. The statement is word for word that of edition 3 (there `everyRun`).
- If a0² < d < (a0+1)², the rows are the right first period, and x, y are the least solution, the program returns `pell.0(⟨⟩)` at some price, without a schedule (`acceptsLeast`).
- *A cap.* `PellCap.cap` is a formula in the digits of the numbers and in the rows ([on the program's page](../../../examples/10-pell-least-solution/README.md#how-much-to-allow)). For every input ⟨d, x, y, mode, a0, rows⟩ of naturals with rows of three, right or wrong, no run without a schedule pays more, whatever its allowance; and with that much or more every run returns, and always the same value (`PellCap.capped`). For inputs of another form nothing is proved about the price, nor for the two programs of edition 3.

**Program 13.** The input is ⟨n, G, d, 0, witness, lower⟩. The *words* of the code are the sums of all choices of rows of G, place by place, with 1 + 1 = 0.

- If a run returns `code.0(⟨⟩)`, then the input has this form, each row of G has n places with 0 or 1, some two different words differ in exactly d places, and any two different words differ in at least d (`ShelfCode.distanceRun`). This holds for every input, allowance and schedule. *Word* and *distance* are the definitions of `../E3-shelf/Shelf/Code/Distance.lean`, not copies.
- One exclusive or of two bits costs 23 work and 1 construction, without its call and its arguments, where it was 31 and 2 (`newXorBits_compute`, `oldXorBits_compute`). On other numbers the two aren't the same: 2 and 0 gave 1 and give 2. The program lets only bits come so far.

**Program 16.** The input is ⟨n, k, e, a⟩. `Good n k e a` (`Shelf4/Proth/Meaning.lean`) says: 0 < e, k is odd, 0 < k < 2^e, n = k·2^e + 1, 0 < a < n and a^((n−1)/2) leaves n − 1 when divided by n.

- If a run returns 1, then the input has this form, `Good` holds and n is prime (`ProthShelf.prothRun`), for every input, allowance and schedule.
- Exactly the inputs ⟨n, k, e, a⟩ with `Good` can get 1 (`ProthShelf.yes_iff_good`).
- Every value x has a price `allowance x`, a formula: without a schedule the run returns, and with exactly that price (`Price.allowance_returns`, `Price.allowance_unique`).
- The mathematics (`proth` in `Shelf4/Proth/Math.lean`) needs less than the program asks for: k need not be odd, k ≤ 2^e + 1 is enough, and a may be any number.

**Program 17.** The input is ⟨n, rows, kind, w⟩, a row being one number: digit j of it, for j < n, is the coefficient of the unknown x_j, digit n the right side. A *right question* has rows below 2^(n+1), and kind 0 with w < 2^n or kind 1 with w < 2^m, m the number of rows.

- Exactly the right questions of kind 0 in which w solves every row can get `linear.0(⟨⟩)` (`ShelfRows.sat_any_iff`).
- Exactly the right questions of kind 1 in which the rows that w marks add up to 0 = 1 can get `linear.1(⟨⟩)` (`unsat_any_iff`). The rows of a system can be marked so exactly if no x solves them all (`RowsMath.contradiction_sound`, `inconsistent_has_combination`): "no solution" always has a certificate.
- If a run on a right question returns something else, it is `truth.0(⟨⟩)`, and w isn't as described (`sat_any_return`, `unsat_any_return`). All this holds for every allowance and schedule.
- Without a schedule every right question has an exact price, a formula (`Price.mainSatReturns`, `mainUnsatReturns`), and an allowance of 128 · (n + m + 10) · (4 + (m + 1)(b + 6)) work and as much construction is always enough, for any b with n ≤ 2^b (`Price.enough_sat`, `enough_unsat`). It can be hundreds of times what the run needs.

**Program 18.** The input is ⟨n, network⟩. A *comparator* (i, j) puts the smaller number of the wires i and j on i, the larger on j. A *network* is a list of comparators, *valid* if i < j < n in each.

- If a run returns `sorting.0(⟨⟩)`, the network is valid, and every list of n natural numbers comes out rearranged in ascending order, not only those of zeros and ones that the program looks at. If it returns `sorting.1(j)`, the network is valid, j < 2^n, and it fails on input j: the list with binary digit i of j on wire i (`Network.check_run_sound`). For every input, allowance and schedule.
- From some price on, each run on a valid network that nobody interrupts returns: yes if the network sorts everything, no if it doesn't (`typed_returns`; `yes_iff` and `no_iff` in `Pins`). Nothing else gets a yes or a no (`malformed_no_claim`).
- A network that sorts all lists of zeros and ones sorts all lists of natural numbers (`zeroOne`). This one speaks of networks alone, not of Loom.

**Program 19.** The input is a number n.

- If a run on n returns anything, it returns the number of the primes below n (`ShelfCount.countRun`). *The primes below n* are a list that holds each q < n with `PrimeNat q`, the word of program 08, and holds it once (`mem_primesBelow`, `primesBelow_nodup`). This holds for every n, 0 included, every allowance and every schedule. On an input that isn't a number a run returns `option.0(⟨⟩)` or nothing.
- For every n there is an allowance with which, without a schedule, the run returns that number (`countReturns`), and the edition lets every n in (`entersCount`).

**Program 20.** The input is ⟨n, s, t, rows⟩. The points of the graph are 0 to n − 1, and row i has binary digit j = 1 if i and j are joined. `Graph n rows` says: there are n rows, each below 2^n, no point is joined to itself, and i is joined to j as j to i.

- If a run returns `ramsey.0(⟨⟩)`, then the input has this form, s and t are at least 1, `Graph` holds, there are no s points of which each two are joined, and no t points of which no two are. If it returns `ramsey.1(w)`, the digits of w name s points that are all joined; if `ramsey.2(w)`, t points of which no two are (`ShelfGraph.graphRun`). This holds for every input, allowance and schedule.
- Every graph with s and t at least 1 gets one of the three answers at some price, without a schedule, and it is `ramsey.0(⟨⟩)` exactly if there are no such points (`graphReturns`).
- The graph on 42 points of the shelf's page gets `ramsey.0(⟨⟩)` for s = t = 5 at some price (`returns42`). And with no word of Loom: if every graph on n points, given by any relation that goes both ways, has five points all joined or five all apart, then n is at least 43 (`Textbook.graph42`). That such an n exists is Ramsey's theorem and isn't proved here. For these two Lean's kernel has done the search itself.

**Program 21.** The input is ⟨n, k, rows, colours, points⟩. The rows are a *graph* if there are n of them and digit j of row i is 1 only for i, j < n, never for i = j, and for i and j as for j and i. *k is the least number of colours* if some map from the points to 0 … k − 1 gives joined points different numbers, and no map to 0 … l − 1 does so for an l < k.

- If a run returns 1, then the input has this form, the rows are a graph, and k is its least number of colours (`Colours.coloursRun`). This holds for every input, allowance and schedule.
- Every input that the edition lets in has a price for which, without a schedule, the run returns a number from 1 to 5, and it returns 1 exactly for right evidence (`returns`, `yes_iff_good`). `Right` in `Shelf4/Colours/Meaning.lean` says what that is. The edition lets every input of this form in (`enters`).
- `allowance n k` in `Shelf4/Colours/Allowance.lean` is a formula in the number of points and of colours. With at least that much and without a schedule, right evidence gets its 1, and pays no more (`enough`). So if a run with that much ends in any other way, cut off too, the evidence wasn't right (`otherwise_wrong`). It does not cover every run on wrong evidence: ten points with a first row of 4000 binary digits cost more.
- For a graph there is right evidence exactly if k colours are enough and some k points are all joined (`evidence_iff`). The map of Nevada and its five neighbours needs four colours and has no such evidence (`nevada_least`). These two speak of graphs, not of Loom.

**Program 22.** The input is ⟨n, A, B⟩, two lists of gates. A question is *right* if 0 < n and each gate is one of four kinds and reads only lines before its own, a *not* only one.

- If a run returns `circuit.0(⟨⟩)`, the question is right and the last lines of A and B are the same, whatever the n input lines carry. If it returns `circuit.1(j)`, the question is right, j < 2^n, and the last lines differ if input line i carries digit i of j (`Circuits.circuitsRun`). For every input, allowance and schedule.
- From some price on, each run on a right question that nobody interrupts returns one of the two (`answered`), and it is `circuit.0` exactly if the circuits agree on every input (`yes_iff`). Every other input that the edition lets in gets `truth.0(⟨⟩)`, from some price on (`raw_returns`, `invalid_iff`).

**Program 23.** The input is ⟨m, T⟩. The first m entries of T are the *clauses*, pairs ⟨p, q⟩ of numbers: digit v of p says that variable v stands in the clause, digit v of q that its negation does. The entries after them are the steps, each a clause with the numbers of earlier entries. A clause *holds* for a choice of true and false if one of its literals is true.

- If a run returns 1, then the input has this form, and no choice makes all m clauses hold (`Refute.refutationRun`). This holds for every input, allowance and schedule; about the steps nothing is assumed.
- If the steps are right, the program returns 1 at some price, without a schedule (`accepted`; `Right` in `Shelf4/Refute/Proved.lean` says what right steps are). The edition lets every input of this form in (`enters`).
- *A cap.* `RefuteCap.cap` is a formula in the numbers of clauses, steps and references and in the digits of the largest number ([on the program's page](../../../examples/23-refutation/README.md#how-much-to-allow)). For every input of this form, its steps right or not, no run without a schedule pays more, whatever its allowance; and with that much or more every run returns, and always the same value (`RefuteCap.capped`). For inputs of another form nothing is proved about the price.

**Program 24.** The input is ⟨n, rows, signs, evidence⟩: m rows, each a tuple of n whole numbers and a right side, and for each row its sign, ≤, < or =. *Solution* means: n fractions with which every row holds.

- If a run returns `system.0(⟨⟩)`, the input has this form, and the point in its evidence is a solution. If it returns `system.1(⟨⟩)`, the input has this form and there is no solution. If it returns `system.2(⟨⟩)`, the evidence holds a goal, a number and a point; the point is a solution, there the goal has that number as its value, and it has no larger one at any solution (`Inequalities.inequalitiesRun`). This holds for every input, allowance and schedule. Only the places of a point aren't looked at if there is no row, and then every point is a solution.
- Without a schedule, right evidence of each kind gets its yes at some price (`accepts_solution`, `accepts_noSolution`, `accepts_largest`).
- Every such question has evidence for the first yes or the second (`one_is_accepted`), and if a goal has a largest value that a solution reaches, there is evidence for the third (`largest_accepted`). That every system has a solution or multipliers that refute it is proved by Fourier's elimination, with no word of Loom (`one_of_two`).
- The edition lets in exactly the inputs whose cases the program knows (`enters`).

**Program 25.** The input is ⟨h, s, P, W⟩: two sizes, a polynomial with whole coefficients, and a list of weights and polynomials.

- If a run returns 1, then the input has this form, no weight is negative, and P = Σ w · q² at every point of every commutative ring (`Squares.squaresRun`). So P is never negative at any point of an ordered ring (`neverNegative`), which the whole numbers, the fractions and the real numbers are. Lean's core has no real numbers; that they are an ordered ring isn't proved here. For every input, allowance and schedule; about h and s nothing is assumed.
- If P = Σ w · q² at all whole numbers, there are sizes for which the program returns 1 at some price, without a schedule (`accepted`, `sizes`). The edition lets every input of this form in (`enters`).
- The program evaluates both sides at one point only, a power of two for each variable. That this is enough is `agree` in `Shelf4/Squares/Meaning.lean`, without Loom.
- *A cap.* `SquaresCap.cap` is a formula in the two sizes, the coefficients, the weights and the numbers of terms and exponents ([on the program's page](../../../examples/25-never-negative/README.md#how-much-to-allow)). If h > 0, the exponents of P are below 2h − 1 and those in the squares below h, no run without a schedule pays more, whatever its allowance; and with that much or more every run returns, and always the same value (`SquaresCap.capped`). Weights may be negative and the sum wrong; about s nothing is assumed. For exponents above the size and for inputs of another form nothing is proved about the price.

**Negative numbers.** z is written signed.0(z) if z ≥ 0, and signed.1(−z) if not. Let a program have the ten definitions of `data/signed.json`, at any places, each as it stands in the file (`Has`; a call names a definition by its place, and that place is the only thing that may differ).

- Then `fromNat`, `negative`, `negate`, `abs`, `difference`, `add`, `subtract` and `multiply` return what they are called after, for whole numbers of any size and sign, and `compare` returns order.0, 1 or 2 for less, equal and greater. `dividePositive` returns the q and r with x = q · d + r and 0 ≤ r < d, for every d > 0 (`Signed.add_value` and so on; `divide_value`). The theorems speak of the value of a call; `value_of_run` carries that to runs with any allowance and schedule.
- Minus zero, signed.1(0), is the one other way to write a whole number (`stands_iff`). None of the ten returns it. All that take a signed number take it for 0, but for `compare`, which says that it is less than 0 (`compare_minusZero`).
- If a run of the file itself on a number x returns a value, it is x² − 10x + 3 (`mainRun`), and with enough allowance and no schedule it returns (`mainReturns`).
- Not proved: what a call costs, and what the ten return for inputs of another kind or for d = 0.

**Fractions.** A fraction x, in lowest terms p/q with q > 0, is written ⟨p with its sign, q⟩. Let a program have the nineteen definitions of `data/fractions.json`, at any places, each as it stands in the file (`Fractions.Has`).

- Then `fracAdd`, `fracSub`, `fracMul`, `fracDiv`, `fracCmp` and `wholeRest` return the sum, the difference, the product, the quotient, the comparison, and ⟨the greatest whole number not above x, the rest⟩, the rest being from 0 to below 1. `fromTwo` makes a fraction of two whole numbers. For a divisor 0, `fracDiv` and `fromTwo` return `option.0(⟨⟩)`, else `option.1` of the fraction (`Fractions.add_value` and so on). The fractions are those of Lean, `Rat`.
- What they return is in lowest terms, so two answers are the same fraction exactly if they are the same value (`fraction_inj`). They take fractions that aren't in lowest terms too, if the denominator isn't 0 (`Means`).
- Not proved: what a call costs, and what the nine return for inputs of another kind, or with a denominator 0.

**Both editions.** An input gets the yes from the program of edition 3, with some allowance, exactly if it gets the yes from that of edition 4, with some allowance (`BothEditions.same_yes` for 08, `PellBoth.same_yes` for 10, `CodeBoth.same_yes` for 13). This says nothing about prices or records, which differ, nor about other answers. A value of edition 3 is written as one of edition 4 sign for sign (`lift` in `Shelf4/Content.lean`).

Without a schedule, the edition lets 08 and 13 in with exactly the inputs whose cases the program knows, that is, whose cases have a name and a number that the program declares or that are built in, which are `option`, `order` and `truth` (`enters_prime`, `enters_code`), so 08 with every question that has a right certificate (`enters_good`), and 10 with every input of the form above (`entersPell`).

## What a check may cost

An allowance for program 08 that is always enough, W for work and C for construction. It can be much more than the check needs: the first input of the shelf gets 14301 and 978 and pays 5734 and 383.

**1. The width D.** Count the binary digits of every number in the input and of the length of every tuple; 0 and 1 have one digit. The number of a case, as the 1 in `pcert.1`, doesn't count. D is the largest of these counts, but at least 3.

**2. The certificate.** Go through it and count, each place by itself, even if the same thing stands in two places:

- L, the leaves: everything that stands where a certificate should stand and isn't a node
- I, the nodes: every `pcert.1`. In a right one stands a pair ⟨g, tuple of rows⟩
- R, the rows: every field of such a tuple, whatever it is. If it has four fields, the fourth is a certificate again; go on in it, even if the row is wrong.

If the second field of a node isn't a tuple, or the node holds no pair, count only the node.

**3. The sum.** Take from the line of D, each time work / construction: question + L · leaf + I · node + R · row.

| D | question | leaf | node | row |
|--:|--:|--:|--:|--:|
| 3 | 102 / 7 | 161 / 11 | 2272 / 161 | 3111 / 209 |
| 4 | 113 / 8 | 178 / 12 | 3271 / 242 | 4466 / 316 |
| 5 | 124 / 9 | 195 / 13 | 4598 / 341 | 6221 / 447 |
| 6 | 135 / 10 | 212 / 14 | 6121 / 458 | 8250 / 602 |
| 7 | 154 / 11 | 245 / 15 | 8152 / 593 | 11031 / 781 |
| 8 | 165 / 12 | 262 / 16 | 10259 / 746 | 13838 / 984 |
| 9 | 176 / 13 | 279 / 17 | 12690 / 917 | 17065 / 1211 |
| 10 | 187 / 14 | 296 / 18 | 15629 / 1106 | 20902 / 1462 |
| 11 | 198 / 15 | 313 / 19 | 18796 / 1313 | 25075 / 1737 |
| 12 | 209 / 16 | 330 / 20 | 22359 / 1538 | 29758 / 2036 |
| 13 | 220 / 17 | 347 / 21 | 26394 / 1781 | 35033 / 2359 |
| 14 | 231 / 18 | 364 / 22 | 30881 / 2042 | 40886 / 2706 |
| 15 | 250 / 19 | 397 / 23 | 36260 / 2321 | 48083 / 3077 |
| 16 | 261 / 20 | 414 / 24 | 41683 / 2618 | 55162 / 3472 |

*Example.* n = 7 with g = 3 and the rows (2, 1, 3, leaf) and (3, 1, 2, node), where that node has g = 2 and the row (2, 1, 1, leaf). The largest number, 7, has 3 digits, the longest tuple 4 fields, also 3 digits: D = 3. L = 2, I = 2, R = 3. Work 102 + 2·161 + 2·2272 + 3·3111 = 14301, construction 7 + 2·11 + 2·161 + 3·209 = 978.

For larger D, and for inputs that aren't questions about a prime, the formula is `bound` in `Shelf4/Cost/Size.lean`; only the definitions there matter for it, not the theorems between them. The table was compared with it by machine.

A smaller allowance may be enough too. An allowance is no measure of seconds or memory, and an evaluator has limits of its own.

## What the new operations save

The prices of the first inputs of the shelf. All six are proved, those of edition 4 here (`returns7`, `price2`, `sample_yes`), those of edition 3 in `../E3-shelf`:

| Program | Edition 3 | Edition 4 | Work |
|---|---|---|---|
| 08, n = 7 | 8626 work, 630 construction | 5734 work, 383 construction | −34 % |
| 10, d = 2 | 5445 work, 433 construction | 2355 work, 140 construction | −57 % |
| 13, 3 places, 1 row | 4115 work, 256 construction | 4067 work, 250 construction | −1 % |

The programs of edition 3 in this table aren't the best that edition 3 can do. For 10 a faster one was written later. It pays 4453 work and 303 construction for the same input, so −47 % is the fairer number there. For 08 nobody has written a better one, so −34 % is a gain over that program only.

Program 13 gains little: 8 work and 1 construction for each exclusive or. The most that was measured is −3.4 % of the work, on a code with 32 places and 6 rows. An exclusive or of whole rows would be the use for which the operation is made; it needs another program.

## What is not proved

- Anything about the code of an evaluator or about the compiler, or that the Lean text says what the edition's pages say.
- That programs 08, 10 and 13 in `data` compute what those of edition 3 on the shelf compute. Proved is that they give the yes to the same inputs. For 13 a machine also compares the two texts: only `xor` differs.
- What an answer other than these means (of 17 and 18 see above what is proved): `composite.0(⟨⟩)` and `unknown.0(⟨⟩)` of 08, `pell.1` and `pell.2` of 10, `code.1` to `code.3` of 13, which fault of the input the answers 2 to 5 of 21, ⟨k⟩ of 23, and 0, 2, 3 and 4 of 25 stand for, and `truth.0(⟨⟩)`, or in 13 and 24 also `option.0(⟨⟩)`, with which a certificate is rejected. That says nothing about the claim.
- How dear programs 10 and 13 are, but for the inputs in the table above, and how dear 18 to 25 are, but for right evidence of 21; that conditions without a solution always have right steps; that every prime has a certificate; that right rows exist for every d; that every right certificate of 13 gets a yes.

## What to read

To believe the statements you need not read a proof. `checks/Audit.lean` writes each of them out once more, with the meaning of the words in it, and `Shelf4/Network/Pins.lean` does that for 18; the words *run* and *allowance* are those of `../E4/LoomE4`.

| Files | What is in them |
|---|---|
| `Shelf4/Meaning.lean`, `Reading.lean`, `Prim.lean`, `Shared.lean`, `Loops.lean` | the tool: from any run back to the runs of its parts, for every program of edition 4 |
| `Shelf4/Content.lean`, `Carry.lean` | a value, and a whole program and its run, of one edition written as one of the other |
| `Shelf4/Enters.lean` | what one edition lets in, the other does |
| `Shelf4/First.lean` | programs 01 to 05, whose proofs are carried over |
| `Shelf4/Older.lean` | programs 09, 11, 12 and 14, whose proofs are carried over |
| `Shelf4/Table.lean` | the two definitions of 14 in any program of edition 4; the text is read from `../E3-shelf/Shelf/Table` and checked again |
| `Shelf4/Prime`, `Shelf4/Pell`, `Shelf4/Code` | programs 08, 10 and 13, written by a script from `data`, and their proofs |
| `Shelf4/Proth` | program 16: `Math.lean` without Loom, then the program, its meaning and its price |
| `Shelf4/Rows` | program 17: `Math.lean`, `Existence.lean` and `Plain.lean` without Loom, then the program, both directions (`Main.lean`, `Whole.lean`) and the prices (`Allowance.lean`) |
| `Shelf4/Network` | program 18: `Zeros.lean`, `Rearranged.lean`, `Columns.lean` and `Search.lean` without Loom, then the program and its proof; `Pins.lean` says every statement and word once more |
| `Shelf4/Count` | program 19: rows of digits (`Mask.lean`, `Fields.lean`) and the sieve (`Sieve.lean`), all without Loom, then the program and its proof |
| `Shelf4/Graph` | program 20: `Math.lean`, `Threshold.lean`, `Valid.lean` and `Textbook.lean` without Loom, then the program and its proof; `FortyTwo.lean` has the graph on 42 points |
| `Shelf4/Colours` | program 21: `Meaning.lean` without Loom; `Scans.lean`, what each definition returns; `Proved.lean`, the whole; `Allowance.lean`, an allowance that is enough, and in `Price` the way to it |
| `Shelf4/Circuits` | program 22: `Columns.lean`, circuits as long numbers, without Loom; `Carried.lean` brings the proofs of 18 along; then the program and its proof |
| `Shelf4/Back.lean` | from an answer back to an input of any kind, for 23 and 25 |
| `Shelf4/Refute`, `Shelf4/Squares` | programs 23 and 25: `Meaning.lean` without Loom, then the program and its proof |
| `Shelf4/Signed` | negative numbers: `Library.lean`, the ten definitions; `Proved.lean`, what each returns in every program that has them; `Example.lean`, a `main` that uses them |
| `Shelf4/Inequalities` | program 24: `Math.lean` without Loom; `Steps.lean` and `Checks.lean`, what each definition returns; `Proved.lean` and `Answered.lean`, what the yeses mean; `Exists.lean`, that there is evidence |
| `Shelf4/Fractions` | fractions: the same three files for nine more definitions |
| `Shelf4/Cost` | the formula (`Size.lean`), its theorem (`Answer.lean`), and the way there |

## Check

Lean 4.34.0 and Python, as for [../E4](../E4/README.md). In this folder:

~~~
python3 -B checks/check.py             builds; the kernel again from nothing, the other folders included; nothing under a theorem moved, no axiom beyond Lean's three; the pins and the programs of the files
python3 -B checks/check.py --fresh     the same from nothing, in a temporary folder
python3 -B checks/check.py --faults    after a build: plants more than a hundred faults in copies, some of them only if the shelf has the programs of edition 4; each must be noticed, and an honest file must pass
~~~

Run it after a change of `data`, `../E3`, `../E3-shelf`, `../E4`, or of programs 01 to 05, 08 to 14 and 16 to 25 of the shelf.

The guard, the pins and what no check notices: as in [../E3-shelf](../E3-shelf/README.md#check). **You change `../E3-shelf`?** A comment or a new proof passes here. A changed statement or definition moves a fingerprint here, and a changed program is noticed by the audit. **You add a program?** One of edition 3 that is proved there needs no new proof: write its theorems as in `Shelf4/Older.lean`, and `sameBoth` in the audit. For any other: its files into `Shelf4.lean`, its text into `data`; a row into `PROGRAMS` in `checks/check.py`, or into `NEW` if edition 3 hasn't got it; in `checks/Audit.lean` the names of its theorems into `named`, each statement once more as an `example`, and the lines `same4` and `same3` at the end. Then `python3 -B ../E3/checks/fingerprints.py --write`, and commit the list with the rest.
