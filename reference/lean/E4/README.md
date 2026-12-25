# Edition 4 in Lean

Loom is a small programming language in which every action of a program has an exact price, fixed by rules, and every run leaves a full record. Its rules are published in *editions*. Edition 4 is edition 3 with seven more operations on natural numbers: the product, the division with remainder, the shift to the left, the shift to the right, and three operations on binary digits called `and`, `or` and `xor`. This folder defines in Lean 4 what a run of edition 4 is and proves theorems about all runs.

**Standing.** This text has no authority. The rules of edition 4 are in one document, *the page of edition 4*, `compiler/m2/editions/E4/EDITION.md`. The *reference evaluator*, `reference/ocaml`, is a program that carries them out. If the Lean text differs from one of them, that is a finding to report.

The README that you are reading needs no knowledge of Loom and none of Lean. [THEOREMS.md](THEOREMS.md) has the theorems in words, [OPERATIONS.md](OPERATIONS.md) the full price table and what is left out.

## What a run is

**Values.** A *value* is a natural number, a finite tuple of values, or a *marked value*: a value together with a mark that says "case j of n". Numbers have no upper limit. The *width* of a number is the count of its binary digits; the width of 0 is 1. So 5, which is 101, has width 3. The digits stand at *places*, counted from 0 at the low end: place i has the weight 2^i, and a number of width a has the places 0 to a − 1.

**Programs.** A *program* is a finite list of definitions of functions, which may call themselves and each other. One of them is the *entry*, a function of one argument. The value given to it is the *input*.

**Events and prices.** A run evaluates the entry on the input, step by step, in an order that is fixed. The steps that count are called *events*: reading a variable, calling a function, adding two numbers, forming a tuple, and so on. Each event has a price, a pair of naturals (work, construction). *Work* pays for what is done. *Construction* pays for what is made: a number costs its width, a tuple 1 and another 1 for each of its fields, a marked value 2. An event that makes nothing has construction 0.

**The allowance.** A run starts with an *allowance*, again a pair (work, construction). Before an event happens, both parts of its price are compared with what is left. Work is compared first, since for some operations the construction is only found by looking at the digits. If both parts are covered, they are taken off and the event happens. If one isn't, the event is *refused*, nothing is taken for it, and the run is over. So a run ends in one of these ways:

- it returns a value;
- it fails, because a function given by cases has no case for its arguments;
- it is refused;
- it is interrupted. Whoever starts the run may say beforehand: stop when this event is reached for the k-th time. Nothing else can interrupt a run.

**The record** lists the events in order, each with its price, and says how the run ended. Every value that an event makes gets a number, 1, 2, 3, …, in the order of making. This number is its *name* in the record. The values that are given with the program and the input have names of another kind, so the two can't be confused.

*Example.* A program computes ⟨⌊n/2⌋, n mod 2⟩, by shifting n one place to the right and taking `and` of n with 1. On n = 22 its run has eight events and returns ⟨11, 0⟩. The prices add up to (75, 8). With the allowance (75, 8) it returns; with (74, 8) or (75, 7) it is refused. The price for every n is a formula in the width of n, and this is proved (`Halves.solves`).

## What the seven operations cost, and why

Let the operands be x and y, of widths a and b, and let m be the larger width.

**Construction** follows from the rule above. The product 6·7 = 42 has six digits and costs 6. A division by a positive number makes three values, the quotient, the remainder and the pair of the two. It costs the width of the quotient, the width of the remainder, and 3 for the pair. So 17 divided by 5, which is ⟨3, 2⟩, costs 2 + 2 + 3 = 7.

**Work** must be known before any digit of the operands is read. So it can depend only on what is stored beside the digits: the width, and for width 1 a note whether the number is 0 or 1. The note matters only for the divisor of a division and for the number that is shifted to the left. Work is a sum of four parts:

1. a + b, the widths of the two operands;
2. R, room for the result. It is never less than the construction. In most cases it is the greatest construction that is possible for operands of these widths; it is one more than that for `xor` of two numbers of the same width above 1, for a product with a factor of width 1, and for a 3-digit number divided by a 2-digit one;
3. T, working space. A computation digit by digit has to remember some small numbers, for example the place that was reached. There is room for 4 of them, or for 8 in a product and a division, with p digits each. p is the width of 2(a + b + 2); for the two shifts it is a little different. A division with a ≥ b has also a *buffer* of b + 1 digits, for the part of x that is being divided, and a *store* of a − b + 1 digits, where the quotient waits. A product has a store of R digits. OPERATIONS.md has T for each operation;
4. the number of steps of the usual method, digit by digit. The page of edition 4 fixes the method.

For example 13 `and` 6 has a = 4, b = 3, R = 3, p = width(18) = 5 and T = 4·5 = 20. The number of steps is 4, so the work is 4 + 3 + 3 + 20 + 4 = 34. The result 4 has width 3, so the price is (34, 3).

| Operation | Value | Room R | Steps |
|---|---|---|---|
| `and` | digit 1 where both operands have 1 | the smaller of a and b | R + 1 |
| `or` | digit 1 where at least one has 1 | m | R + 1 |
| `xor` | digit 1 where exactly one has 1 | m | R + 1 |
| `mul` | xy | a + b | ab + 2R |
| `shl`, shift to the left, x > 0 | x·2^y | a + 2^b − 1 | b + R |
| `shl`, x = 0 | 0 | 1 | 1 |
| `shr`, shift to the right | ⌊x/2^y⌋ | max(1, a − L), where L is the least y of width b | b + R; but 1 if b is more than the width of the number a, for then the result is 0 |
| `divmod`, y > 0 and a ≥ b | ⟨⌊x/y⌋, x mod y⟩ | a + 4 | roughly (a − b + 1)(b + 1); the exact number is in OPERATIONS.md |
| `divmod`, y > 0 and a < b | ⟨0, x⟩ | a + 4 | R |
| `divmod`, y = 0 | ⟨0, x⟩ | 3 | 1 |

*Why R + 1 for `and`, `or`, `xor`.* There is room for R digits, at the places 0 to R − 1, but the result may be shorter. So its width c has to be found first. Go down from place R − 1 to the first digit 1, or to place 0 if there is none. This way ends at place c − 1 and visits R − c + 1 places. Then go up from place 0 to place c − 1 and write the c digits. Together these are R + 1 places. This is a theorem (`bitwise_steps_enough`).

*Why R for the division of a shorter number by a longer one.* The quotient is 0 and the remainder is x. It is enough to write the a digits of x, the digit 0, and the 3 things that a pair pays for, one step for each: a + 4 steps, and a + 4 = R. This is a theorem too (`short_steps_enough`).

*Why about (a − b + 1)(b + 1) for a longer division.* The quotient has at most a − b + 1 digits. For each of them there is a *round*: one sweep over the b + 1 digits of the buffer, which brings in the next digit of x and at the same time subtracts y or adds it. If a subtraction goes below 0, it isn't undone: the next round adds. The digits found are kept until both widths are known, and then only copied. So no digit is computed twice. That these steps give the right result and that there are as many as are paid is a theorem (`LongDivision.division_steps`).

*Why ab + 2R for a product.* Each digit of x is multiplied once by each digit of y, which makes ab steps. The products are added up in columns. For each of the R places one step closes the column and keeps its digit, and one copies this digit in the end (`LongProduct.product_steps`).

*Why a left shift is dear.* Before the digits of y are read, only its width is known. So the price has to allow for the longest y of that width, 2^b − 1 places. Only 0 is cheap to shift: the result is 0 whatever y is, and the price is (b + 15, 1) (`shl_zero`).

**Division by zero** isn't an error: it gives ⟨0, x⟩. This row pays for the pair alone, so its construction is 3: x is taken as it is, and every run has a 0 from the start. **If an operand isn't a number,** the operation gives one fixed marked value, called *none*. Every run has *none* from the start, so nothing is made and the construction is 0. The work is 1 plus the widths of the two operands; here a tuple or a marked value counts as width 1.

## Which theorems hold

Each of these is proved for all programs, all inputs and all allowances. Here runs are meant that nobody interrupts; [THEOREMS.md](THEOREMS.md) has the full statements.

- **A run always ends, in exactly one way.** A program that calls itself for ever is refused in the end, since every event costs work.
- **At most one price for each input.** If a program returns with two different allowances, it returns the same value at the same price p. Then it returns with every allowance that covers p in both parts, and with no other. A program that returns with no allowance at all has no price.
- **The operations are right.** For y > 0 the division gives the one pair with x = yq + r and r < y.
- **What is paid as construction is exactly the size of what is made,** for each event and so for the whole run. In particular no number made by the run has more digits than construction was paid.
- **What a refusal says is true.** If an operation is refused because work is short, its result isn't computed. The record then shows between which bounds its construction would have been. It lies between them, and both occur for operands of these widths, with one exception: a 3-digit number divided by a 2-digit one never reaches the upper bound 7.
- **Four step counts are proved:** R + 1 for `and`, `or`, `xor`, R for the division with y > 0 and a < b, the number in OPERATIONS.md for the division with a ≥ b, and ab + 2R for the product. For each the steps are written down as a list, they do the job, and there are as many as are paid. For the other operations this text states the number and proves nothing about steps.
- **Names.** The k-th value made has the name k. A division by a positive number makes three, in the order quotient, remainder, pair. One name never stands for two values.
- **Nothing old has changed.** A program of edition 3 has the same runs here, with the same prices and names.
- **Programs proved right with their exact price:** the greatest common divisor by division (`Euclid.solves`), ⟨⌊n/2⌋, n mod 2⟩ (`Halves.solves`), and the six of edition 3.

What isn't proved is said in [OPERATIONS.md](OPERATIONS.md): above all, that these definitions say what the page of edition 4 says. That can't be proved, only tested: for 1001 programs with inputs and allowances the runs computed from this text were compared with answers that were made without it, and all agree.

## How the folder is made

It holds only what differs from [edition 3](../E3/README.md). The rest is borrowed:

~~~
borrow "E3/LoomE3/Names/Memory.lean" until NEvent.mentions
~~~

stands for the declarations of that file from the first one up to `NEvent.mentions`, which itself no longer belongs. When Lean builds this folder, it reads them there and checks them again, now as part of the library `LoomE4`. What is written out in this folder is new or changed. `Borrow.lean` defines the command and lists its forms.
To read or search a file whole: `lake exe whole LoomE4/Names/Memory.lean`.

| File | Content |
|---|---|
| `Borrow`, `Whole` | the command, and the program that writes a file out whole |
| `LoomE4/…` | the files of `../E3/LoomE3`, each under its old name. `Price` has the price table, `Width` the widths of the results |
| `LoomE4/Digits`, `Steps`, `DivisionRange` | which digits an operation reads; two of the step counts; which constructions a division can have |
| `LoomE4/LongDivision`, `LongProduct` | the steps of a division with a ≥ b and of a product, a machine for each that carries them out digit by digit, and the proof |
| `LoomE4/Checks4`, `Programs/Halves`, `Programs/Euclid` | small cases, the main theorems a second time word for word, and two programs with the new operations |
| `LoomE4/Edition3/` | `Text` reads the definitions of edition 3 from `../E3`, `Real` compares them with the library `LoomE3` itself, `Same`, `Entry`, `Record` prove that nothing old has changed |
| `LoomE4/Written…` | what a file says, in rules without the reader, and the proof that the reader hands over just that |
| `LoomE4/Coded…` | the same for a single file, computed by Lean's kernel |
| `LoomE4/Reorder` | the order of the definitions doesn't matter |
| `E4run` | the program `e4run`, which runs start documents and prints what the theorems speak of |

## Build and check

Needed: this repository with the page of edition 4 in it, Python 3.9 or later, and `elan`, Lean's installer. Work in this folder. `lake build` also builds edition 3 and writes what it makes into `../E3/.lake`. It changes no file of edition 3. On Windows write `py` for `python3`.

~~~
lake build                          builds both folders and .lake/build/bin/e4run
python3 -B checks/quotes.py         1  each sentence quoted here does stand in the page that it is quoted from
python3 -B checks/pins.py           2  the page of edition 4 is the one that this text was read against
python3 -B checks/build.py          3  no warning; then Lean's kernel reads everything again, from nothing, and no definition under a theorem of the audit has changed unseen, as in ../E3
python3 -B checks/compare.py        4  the 132 documents of edition 3 have their old answers
python3 -B checks/later.py          5  the 305 documents with later operations, digits read included
python3 -B checks/edition3.py       6  the files of ../E3 that are borrowed haven't changed; new files there are named
lake env lean checks/Statements.lean   7  every theorem says what it said when checks/statements.txt was written
lake build @loomE3/LoomE3
lake env lean checks/Beside.lean    8  the theorems of edition 3 that are here word for word, in other words, or not at all
lake env lean --run checks/Trees.lean   10  two trees are compared as in edition 3, on nine million pairs
python3 -B checks/testset.py        9  the 895 documents of edition 4's own test set, beside its frozen records
python3 -B checks/faults.py         plants faults in copies; each must be noticed by its check
~~~

Checks 1, 2, 9 and `faults.py` need the page of edition 4. If it isn't in this copy of the repository, they say so and fail; `--pages FOLDER` names another copy that has it. A check that leaves something out says what.

**If edition 3 grows** by a new file, with theorems or a program in it, nothing here has to change. Checks 3, 6 and 8 name what is new and pass. Check 6 fails and names the file if a borrowed file changes, even if a theorem is only added to it.

## The next one after this

- Make `E5` as this folder was made: a file that doesn't change is one `borrow "E4/LoomE4/…"`. A borrowed file may itself borrow.
- **The files of a frozen edition never change again,** its proofs included, since later editions are built from them. New files may be added beside them. A slip found in it is mended in the newest edition, by a declaration that stands there in full.
- **All editions that borrow from one another need one version of Lean.** If a later one must have another, write its files out whole (`whole`) and leave out `Edition3/Real.lean`, which needs `LoomE3` built. From then on the later edition doesn't depend on the others, but nothing compares its text of edition 3 with `E3` any more.
- If a change touches most declarations of a file, write that file in full.
