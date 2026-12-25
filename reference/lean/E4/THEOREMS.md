# The theorems of edition 4 in words

[README.md](README.md) explains *value*, *width*, *place*, *event*, *price*, *allowance*, *refused*, *interrupted* and *name*. Pairs (work, construction) are compared part by part: an allowance *covers* a price if it is at least as large in both.

All statements hold for all programs, inputs and allowances. They hold with an interruption too. If a statement compares two runs, both have the same interruption or both have none. Every proof rests on Lean's three axioms at most. In brackets stands the name of the theorem and its file in `LoomE4/`. Theorems that come unchanged from edition 3 are only listed; [its THEOREMS.md](../E3/THEOREMS.md) explains them, with `LoomE3` in place of `LoomE4`.

## 1. Runs and prices

1. **Every run ends, in one way only** (`run_exactly_one`, `Total`). Getting stuck counts too; it needs a program or input that isn't admitted.
2. **The price doesn't depend on the allowance** (`price_independent`, `Allowance`). If a program finishes on an input with two allowances, both runs have the same events in the same order, the same result and the same price. *Finishes* means that it returns, or fails because no case fits.
3. **A larger allowance** (`larger_allowance`, `Allowance`; `refused_agrees`, `Refused`). If a run finished, the run with a larger allowance is the same. If a run was refused, it is the beginning of the run with the larger allowance.
4. **When a run finishes** (`finishes_iff_covers`, `Allowance`). If a program finishes on an input with some allowance, let p be the price of that run. Then with an allowance k it finishes if and only if k covers p. If there is no allowance with which it finishes, it has no price on this input.
5. **The account** (`account`, `Allowance`). Allowance = sum of the prices paid + what is left.

These five stand word for word as in edition 3. Their proofs are run again for the larger language.
   **Another program with the same proof** (`run_before`, `returns_after`, `run_before_choice`, `Renaming.runs_named`, `Renamed`): other names, definitions moved or added. As in edition 3, and the same text.

## 2. What the seven operations give

x and y are the operands, a and b their widths, m the larger width.

6. **The division is right** (`divmod_right`, `Width`). x = y·q + r. If y > 0, then r < y, and no other pair (q, r) satisfies both. If y = 0, then q = 0 and r = x.
7. **The other six** are defined by Lean's own operations on naturals: x·y, x·2^y, ⌊x/2^y⌋, and `and`, `or`, `xor` of the digits. There is nothing to prove about their values.
8. **Rules for programs** (`computes_mul`, `computes_divmod`, `computes_shl`, `computes_shr`, `computes_and`, `computes_or`, `computes_xor`, `Rules`). If one expression gives x at the price p and another gives y at the price q, then the operation on both gives its value at the price p + q + its own price.

## 3. What they cost

9. **Construction is the width of the result**, for the six operations that give one number. Three widths have a formula: `or` always gives width m (`or_width`), x·2^y has width a + y if x > 0, and 1 if x = 0 (`shl_width`), and ⌊x/2^y⌋ has width max(1, a − y) (`shr_width`). For `and`, `xor`, the product and both shifts there are two bounds that depend on a and b alone, and the width lies between them (`and_range`, `xor_range`, `mul_range`, `shl_range`, `shr_range`).
10. **The bounds occur** (`andLo_attained` and the others whose names end in `_attained`, `Width`). For any two widths there are operands for which the lower bound is reached, and others for the upper one. For a left shift the number shifted is not 0 in either case (`shl_attained`).
11. **The construction of a division** (`divmod_cons`). It is 3 plus the widths of q and r if y > 0, and 3 if y = 0.
12. **Which constructions a division can have, exactly** (`div_exact`, `DivisionRange`). Let a ≥ b ≥ 2. For x of width a and y of width b, the numbers 3 + width(q) + width(r) that occur are all the numbers from max(5, a − b + 4) to a + 4, with one exception: for a = 3 and b = 2 the number 7 doesn't occur. For b = 1, that is y = 1, the number is always a + 4. A division that is refused for work shows the two bounds max(5, a − b + 4) and a + 4, or a + 4 twice if b = 1. `divmod_attained`: both bounds occur, again with the exception of 7.
13. **R + 1 steps are enough for `and`, `or`, `xor`** (`bitwise_steps_enough`, `Steps`). Let R be the room that is paid for the result: min(a, b) for `and`, m for `or` and `xor`. Let c be the width of the result. Go down from place R − 1 to the first digit 1 of the result, or to place 0 if there is none; this way ends at place c − 1. Then go up through the places 0, …, c − 1. Both ways together visit R + 1 places. The digits on the second way, each times its power of two, add up to the result.
14. **R steps are enough for a division with a < b** (`short_steps_enough`, `Steps`). The steps: for each place of x from a − 1 down to 0, read this digit and write it as a digit of the remainder; write the digit 0 of the quotient; write the three parts of the pair. These are a + 4 = R steps, all different. The digits written for the remainder give x mod y, and x/y is 0. The number of steps is also the construction that is paid. The work is a + b + R + T + the number of steps, with the working space T of README.md.
15. **The steps of a division with a ≥ b** (`LongDivision.division_steps`). Let B = b + 1 and K = a − b + 1. The list `schedule a b` depends on a and b alone. A machine has a buffer and a store, with a digit at each place, and carries the actions of the list out one after the other. An action reads at most one digit of x and at most one of y, and it reads and writes at most one place of the buffer or of the store. For all x and all y > 0 with a ≥ b, and whatever is in buffer and store at the start:
    - the first part of the list, the *size pass*, leaves the digits of ⌊x/y⌋ in the store and those of x mod y in the buffer, and finds both widths (`size_pass_keeps`). The second part, the *emission*, reads no digit of x or y and only copies (`emission_copies`). It forms exactly the digits of both numbers, then the three parts of the pair. So as many cells are formed as construction is paid;
    - the list has B + K(B + 1) + b + R entries, R of them in the emission, and the work is a + b + R + T and these, with T = B + K + 8p;
    - no action has a buffer place above b or a store place above K − 1 (`schedule_spots`), and an action changes no place but its own (`step_one_place`). After the load and after each round the number in the buffer, read with place b as −2^b, is at least −y and below y (`buffer_enough`);
    - the size pass reads every digit of x once, from the top. Each round reads every digit of y once, from the bottom, and so does the last sweep if the sign is 1 (`schedule_reads`).
16. **The steps of a product** (`LongProduct.product_steps`). Let R = a + b. The list has ab + 2R entries: for each digit of x and each digit of y one that adds their product to the sum of a column, R that each close a column, and R copies. An action reads at most one digit of x and one of y and one place of the store. For all x and y: after the size pass the store has the digits of xy (`size_pass_keeps`), the emission only copies them (`emission_copies`), and exactly the digits of xy are formed. The sum of a column is at most 2a and below 2^p (`sum_small`). The work is a + b + R + T and the number of steps, with T = R + 8p.
17. **Left shifts, cheap and dear.**
    - 0 shifted left by any y gives 0, and the price is always (b + 15, 1) (`shl_zero`, `Width`).
    - Some shifts of a number above 0 are too dear, and this shows before the price is computed (`shl_certified`, `Width`). Let W be the work that is left. If x > 0 and b ≥ width(W) + 2, then the price of the shift has more work than W.
    - A refusal of this kind is called a *certified stop*. If a run ends in one, the number that was to be shifted is not 0, and the work asked for is above 2^(b − 1), which is above W (`certified_stop`, `Refused`).

## 4. Which digits are read

For each operation the page of edition 4 names the places of the operands at which it reads digits, as ranges. The definition is `digits`, in the file `Digits`.

18. **The ranges lie inside the operands** (`digits_inside`). For an operand of width a only places from 0 to a − 1 are named.
19. **They are enough** (`digits_enough`). Take operands x, y and others x′, y′, where x and x′ have the same width, and y and y′ too. Suppose that x is 0 if and only if x′ is, and y if and only if y′ is. If x, y have the same digits as x′, y′ in all ranges that are named for x, y, then the operation has the same price, the same bounds (items 9 and 12) and the same value on both pairs. One value is excepted: ⟨0, x⟩ of a division by zero contains x itself, although no digit of x is read.

## 5. Names, and what a value costs

An event *forms* a value if it makes a new one. An operation on two numbers forms its result. A division by a positive number forms three values. A division by zero forms only the pair: its 0 and its x were there before and keep their names.

20. **The k-th value formed has the name k** (`kth_value_formed`, `Names/Paid`). List the values in the order in which they are formed, within a division quotient, remainder, pair.
21. **A division by a positive number** (`division_event`, `Names/Paid`). If m values were formed before it, the quotient has the name m + 1, the remainder m + 2 and the pair m + 3.
22. **How many values are formed** (`counter_counts`, `Names/Count`). A run keeps the name that the next value will get, 1 at the start. At the end it is 1 plus the number of values formed.
23. **Construction is what the values cost** (`construction_is_cost`, `Names/Paid`). The cost of a value is that of README.md: a number its width, a tuple 1 and another 1 for each field, a marked value 2, without the cost of what is inside. Every event pays as construction exactly the cost of what it forms.
A run *holds* a value at some moment if a variable, an operand or an argument that is still in use then is this value or contains it.

24. **Numbers are paid for** (`made_number_paid`, `Names/Paid`). At every moment a number that the run formed and still holds has at most as many digits as construction was paid so far.
25. **One name, one value** (`one_name_one_value`, `Names/Faithful`). Take two values that a run holds, at one moment or at two. If they have the same name, they are the same value. This supposes that the values given with the program and the input have different names if they differ.
26. Four more, word for word as in edition 3. The values formed by a run and held at a moment cost together no more than the construction paid so far (`held_cost_paid`). How a run goes on depends only on what it holds, what is left of the allowance, and how often each event was reached (`core_decides`). A value that is no longer held is never held again (`dead_stays_dead`). Editions 1 and 2 named values in another way; that changes names and nothing else in a run (`two_ways_one_run`).

## 6. Nothing old has changed

27. **The same runs** (`Edition3.same_runs`, `same_run`, `Edition3/Same`). Take a program of edition 3. Its runs in edition 3 and its runs here are the same: the same events with the same prices, the same end, the same balances.
28. **The same checks beforehand** (`Edition3.same_entry`, `Edition3/Entry`). Before a run the program and the input are checked, for example whether each variable has a value. A program of edition 3 passes with an input here if and only if it passes there.
29. **The same names** (`Edition3.same_record`, `Edition3/Record`). Every value gets the same name here and there.
30. **Which programs these are** (`Edition3.up_onto`). Every program here that uses none of the seven operations is a program of edition 3.

These theorems speak of a copy of edition 3's definitions, made by `Edition3/Text.lean`. `Edition3/Real.lean` checks that the copy is the original.

Edition 3 has 506 statements with proofs, small lemmas included. Here 484 of them stand in the same words and 22 in others; `checks/beside.txt` names them all, the 22 with the mark `other`. Most of the 22 suppose, in edition 3, that an event makes at most one value. That had to be reworded here, since a division makes three.

## 7. Programs with proofs

Each has a theorem `solves`: for every input of the stated form, the program returns the stated value at exactly the stated price if the allowance covers this price, and is refused if not. These are runs without interruption.

31. **⟨⌊n/2⌋, n mod 2⟩** for every natural n (`Halves.solves`). With a the width of n, the work is 4a + max(1, a−1) + 4(width(2a+4) + width(2a+6)) + 15, and the construction max(1, a−1) + 4.
32. **The greatest common divisor** of any two naturals, by repeated division (`Euclid.solves`). The price is given by a recursion that follows the divisions.
33. **The six programs of edition 3**, and its lemma for loops (`Programs/`).

## 8. Programs of the shelf

These are proved in a folder of their own, [../E4-shelf](../E4-shelf/README.md), which has the statements in full and its own check. The first three hold for a run on any input, with any allowance and any schedule. A *schedule* says where a run is interrupted from outside. Where an item says *without a schedule*, it speaks of runs that nobody interrupts.

34. **A certificate that a number is prime**, program 08 (`ShelfPrime.primeRun`). If a run returns `prime.0(⟨⟩)`, the input was a question about a number n, and n is prime.
35. **The least Pell solution**, program 10 (`ShelfPell.smallestRun`). If a run returns `pell.0(⟨⟩)`, the input was ⟨d, x, y, 0, a0, rows⟩, and x and y are the least solution of x² = d·y² + 1 in positive whole numbers.
36. **The least distance of a binary code**, program 13 (`ShelfCode.distanceRun`). If a run returns `code.0(⟨⟩)`, the input was a question about a code and a number d, and d is the code's least distance.
37. **What program 08 may cost** (`Cost.enough`). An allowance that covers a formula in the size of the input is enough for every input that the edition lets in: without a schedule the run returns, and with the yes exactly if the certificate is right.
38. **The same inputs get a yes on both editions**, for each of the three programs (`BothEditions.same_yes`, `PellBoth.same_yes`, `CodeBoth.same_yes`), each with some allowance and some schedule.

Programs 01 to 14 are written for edition 3. For them edition 4 takes over what is proved there:

39. **Any program of edition 3** runs here as it does there. Each of its runs in edition 3 is a run here, with the same end and the same events at the same prices (`LoomE3.same_runs`). If a run here returns a value, under any allowance and any schedule, then a run in edition 3 without a schedule returns the same value, with some allowance (`LoomE3.returned_back`). Edition 4 lets a program, an input and a schedule in exactly if edition 3 does (`LoomE3.enters_on4`). So what is proved there about the value that a program returned holds here too. This is item 27 for the original of edition 3's definitions, not for the copy.
40. **Five small programs, 01 to 05** (`First01.whole` to `First05.whole`). On every input, right or wrong in kind, without a schedule: the answer and the exact price, which are those of edition 3. If the allowance covers the price, the run returns the answer; with any other it is refused. The answers:
    - 01: n + 2 for a number n, else none, which is `option.0(⟨⟩)`;
    - 02: the larger of n and 6 for a number n, else none;
    - 03: 1 + 2 + … + n for a number n, else none;
    - 04: the sum of a tuple of numbers, else none (`First04.answer_numbers`, `First04.otherwise`);
    - 05: v for `option.1(v)`, whatever v is, else 0.

Eight programs are written for edition 4 alone:

41. **One power shows that a number is prime**, program 16. If a run on any input returns 1, with any allowance and any schedule, the input was ⟨n, k, e, a⟩ with n = k·2^e + 1, 0 < e, k odd, 0 < k < 2^e and 0 < a < n, the power a^((n−1)/2) leaves n − 1 when divided by n, and n is prime (`ProthShelf.prothRun`). Every input for which these conditions hold gets the 1 with some allowance, and no other input does (`ProthShelf.yes_iff_good`). Without a schedule, every input has an exact price, given by a formula (`Price.allowance_returns`, `Price.allowance_unique`). **Not proved:** that every such prime has a fitting a.
42. **Equations in 0 and 1**, program 17. An input ⟨n, rows, kind, w⟩ is a *right question* if each row is a number below 2^(n+1), and either kind is 0 and w < 2^n, or kind is 1 and w < 2^m, with m the number of rows. Digit j of a row, for j < n, is the coefficient of the unknown x_j, and digit n is the right side; sums are taken modulo 2.
    - Some run on an input returns `linear.0(⟨⟩)` if and only if the input is a right question of kind 0 and the digits of w solve every row (`ShelfRows.sat_any_iff`).
    - Some run on an input returns `linear.1(⟨⟩)` if and only if the input is a right question of kind 1 and the rows that the digits of w mark add up to 0 = 1 (`ShelfRows.unsat_any_iff`). For rows below 2^(n+1), some choice of rows adds up to 0 = 1 if and only if no x solves them all (`RowsMath.contradiction_sound`, `RowsMath.inconsistent_has_combination`).
    - If a run on a right question returns anything else, it is `truth.0(⟨⟩)`, and w isn't as described (`ShelfRows.sat_any_return`, `ShelfRows.unsat_any_return`).
    - Without a schedule, every right question has an exact price, given by a formula (`Price.mainSatReturns`, `Price.mainUnsatReturns`). An allowance of 128·(n + m + 10)·(4 + (m + 1)(b + 6)) for work, and as much for construction, is always enough, for any b with n ≤ 2^b (`Price.enough_sat`, `Price.enough_unsat`).
43. **Does a sorting network sort everything?**, program 18. The input is ⟨n, network⟩. A *network* is a list of pairs (i, j), done one after the other; each puts the smaller number of the places i and j on i and the larger on j. It is *valid* if i < j < n in every pair.
    - If a run on any input, with any allowance and any schedule, returns `sorting.0(⟨⟩)`, the input was a valid network, and every list of n natural numbers comes out rearranged in ascending order. If it returns `sorting.1(j)`, the input was a valid network, j < 2^n, and the list with binary digit i of j at place i comes out unsorted (`Network.check_run_sound`). So an input that isn't a valid network never gets either answer (`Network.malformed_no_claim`).
    - Every valid network has a price from which on each run without a schedule returns the right one of the two answers (`Network.typed_returns`). There is no formula for this price.
    - A network sorts all lists of n natural numbers if and only if it sorts those of zeros and ones (`Network.zeroOne`). This speaks of networks alone, not of a run.
44. **How many primes are below n**, program 19. If a run on a number n returns a value, with any allowance and any schedule, it is the number of the primes below n; if a run on anything else returns a value, it is `option.0(⟨⟩)` (`ShelfCount.countRun`). For every n there is an allowance with which, without a schedule, the run returns that number (`ShelfCount.countReturns`). There is no formula for this allowance.
45. **A graph with no s points all joined and no t all apart**, program 20. The input is ⟨n, s, t, rows⟩; the points are 0 to n − 1, and digit j of row i is 1 if i and j are joined.
    - If a run on any input, with any allowance and any schedule, returns `ramsey.0(⟨⟩)`, the input was such a graph, with s and t at least 1, no s points of which each two are joined, and no t points of which no two are. If it returns `ramsey.1(w)`, the digits of w name s points that are all joined; if `ramsey.2(w)`, t points of which no two are (`ShelfGraph.graphRun`).
    - Every such graph gets one of the three answers with some allowance, without a schedule, and it is `ramsey.0(⟨⟩)` exactly if there are no such points (`ShelfGraph.graphReturns`). There is no formula for this allowance.
    - A graph on 42 points gets `ramsey.0(⟨⟩)` for s = t = 5 (`ShelfGraph.returns42`). So if every graph on n points has five points all joined or five all apart, then n is at least 43 (`Textbook.graph42`). This speaks of graphs alone. **Not proved:** that there is such an n.
46. **k colours are enough for a map, and fewer are not**, program 21. The input is ⟨n, k, rows, colours, points⟩; the rows are read as in item 45.
    - If a run on any input, with any allowance and any schedule, returns 1, the rows were a graph on the points 0 to n − 1, and k is the least number of colours with which joined points can get different ones (`Colours.coloursRun`).
    - Without a schedule every input gets a number from 1 to 5 with some allowance. It is 1 exactly if the input has this form, the rows are a graph on the points 0 to n − 1, there is one colour below k for each point and joined points have different ones, and the last list names k points of the graph, in rising order, of which each two are joined (`Colours.returns`). For right evidence there is a formula in the number of points and of colours that is always enough (`Colours.enough`). For wrong evidence it need not be enough: ten points with a first row of 4000 binary digits cost more. **Not proved:** which fault each of the numbers 2 to 5 stands for.
47. **Do two circuits say the same?**, program 22. The input is ⟨n, A, B⟩, with n at least 1 and two lists of gates ⟨kind, a, b⟩: kind 0 is *and*, 1 *or*, 2 *exclusive or*, 3 *not*. A gate reads the lines a and b, both before its own, and for a *not* a = b; the first n lines are the input lines, and the last line is what the circuit says.
    - If a run on any input, with any allowance and any schedule, returns `circuit.0(⟨⟩)`, the input was such a question, and A and B say the same whatever the input lines carry. If it returns `circuit.1(j)`, the input was such a question, j < 2^n, and they differ if input line i carries binary digit i of j (`Circuits.circuitsRun`).
    - Without a schedule every such question gets one of the two answers with some allowance (`Circuits.answered`), and every other input gets `truth.0(⟨⟩)` (`Circuits.raw_returns`, `Circuits.invalid_iff`). There is no formula for this allowance.
48. **Conditions that nothing can satisfy**, program 23. The input is ⟨m, T⟩: m clauses, and then steps, each a clause with the numbers of earlier entries.
    - If a run on any input, with any allowance and any schedule, returns 1, no choice of true and false makes all m clauses hold (`Refute.refutationRun`).
    - Right steps get their 1 with some allowance (`Refute.accepted`). **Not proved:** that conditions without a solution always have right steps. There is no formula for the allowance.
49. **Linear inequalities**, program 24. The input is ⟨n, rows, signs, evidence⟩: rows of n whole numbers and a right side, each with the sign ≤, < or =. A *solution* is n fractions with which every row holds.
    - If a run on any input, with any allowance and any schedule, returns `system.0(⟨⟩)`, the point in the evidence is a solution; if `system.1(⟨⟩)`, there is none; if `system.2(⟨⟩)`, the point is a solution at which the goal in the evidence has the value named there, and no solution gives it a larger one (`Inequalities.inequalitiesRun`).
    - Every such question has evidence that gets the first yes or the second with some allowance (`Inequalities.one_is_accepted`), and a largest value that is reached has some for the third (`Inequalities.largest_accepted`). There is no formula for this allowance.
50. **Never negative, by squares**, program 25. The input is ⟨h, s, P, W⟩: two sizes, a polynomial with whole coefficients, and polynomials with a whole number before each, its weight.
    - If a run on any input, with any allowance and any schedule, returns 1, no weight is negative and P is the sum of the weights times the squares, at every point of every commutative ring (`Squares.squaresRun`); so P is never negative in an ordered ring (`Squares.neverNegative`).
    - A right sum gets its 1 with some sizes and some allowance (`Squares.accepted`, `Squares.sizes`). There is no formula for this allowance.
51. **Negative numbers in ten definitions**, `../E4-shelf/data/signed.json`. Let a program have these ten, each as it stands in that file, at any places.
    - Then the calls of nine of them give the sum, the difference, the product, the comparison and so on of whole numbers of any size and sign, and the tenth, for a divisor d > 0, the q and r with x = q · d + r and 0 ≤ r < d (`Signed.add_value` and so on, `Signed.divide_value`). This speaks of what a call returns, if it returns; that it does with some allowance follows too.
    - Minus zero, signed.1(0), is taken for 0 by all that take a signed number, but for `compare` (`Signed.compare_minusZero`). None of the ten returns it. **Not proved:** what a call costs.
52. **Fractions in nine more definitions**, `../E4-shelf/data/fractions.json`. Let a program have these nineteen, each as it stands in that file, at any places. Then the calls for fractions give the sum, the difference, the product, the quotient, the comparison, and the greatest whole number not above x with the rest, for all fractions, in lowest terms; a quotient by 0 gives `option.0(⟨⟩)` (`Fractions.add_value` and so on). This speaks of what a call returns, if it returns; that it does with some allowance follows too. **Not proved:** what a call costs.

## The reader of documents

53. **The reader ends, and does what its text says.** Nine of its functions call themselves. In the text of edition 3 Lean only runs them and knows nothing about them. Here each has a fixed number of *rounds*, that is, of calls inside each other, taken from the size of what it reads. This number is always enough:
    - Each function satisfies the equation that its text writes down, in which no number of rounds occurs (`Decode.read_text` for the three that read letters, `Decode.build_text`, `Decode.rootGrounds_text`, `Decode.reservedGrounds_text`, `Decode.expr_text`, `Decode.pattern_text`, `Decode.closure_text`). The text is that of edition 3 itself, borrowed; only `expr` stands in both folders.
    - Any function that satisfies this equation is the same function (the same names with `_unique`). So whoever runs the old text, and trusts Lean to run it as it is written, gets the same.

    **Not proved:** that the text reads a document as the evaluator does. That is compared (checks 4, 5 and 9).

54. **What the reader hands over is what the file says.** `LoomE4/Written.lean` says in rules, without the reader and without any order of work, which *start* a file writes: which program, which input, which allowance, which planned interruption (`Written.FileSays`).
    - The reader reads a tree from a text exactly if the text writes that tree (`Written.read_iff`, `Written.file_iff`).
    - If the reader hands over a start for some bytes, and there is no ground against it, these bytes say that start (`Written.right`). No bytes say two (`Written.one`). So they say this one and no other (`Written.exactly`), and every run of the file is a run of what the file says (`Written.run_of_file`).
    - For a single file Lean's kernel can compute what it says, from the bytes on (`Written.Coded.file_said`), and that the reader takes it (`Written.Coded.admits`).
    - The reader hands over nothing for more than 8,000,000 bytes, the bound of edition 4's page (`Decode.documentOfBytes_size`).
    - The order in which a document has its definitions doesn't matter to a run (`Reorder.same_runs`).

    **Not proved:** that the reader takes every file that says a start. It may refuse one, and then says so. It has to refuse many: the rules say what a document
    means and not whether it is allowed, so they give a start also to documents that the page forbids. The head of `LoomE4/Written.lean` lists what they don't ask.

## What isn't proved

That the definitions say what the page of edition 4 says; that the program `e4run` reads its input as the evaluator does (items 53 and 54 speak of the reader in Lean, not of the evaluator's), and that it prints the answers rightly; the steps of shifts; that all the small numbers which a long division or a product has to remember fit into the 8 fields of T; anything about a machine, its time or its memory. A run that breaks off because a machine has no room, which the page calls *incomplete*, doesn't occur in this text. [OPERATIONS.md](OPERATIONS.md) has the details.
