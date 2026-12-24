# Two example programs and a reader that ends: the report

| | Delivery | Verdict | What may be said in public |
|---|---|---|---|
| **A** | [linear equations](a/README.md), 0651 | **Mend, then take**, as program 23 | "For linear equations with fractions, this program checks evidence that there is a solution, or that there is none. By the written rules of edition 4 it is proved that both kinds of yes are right, and that every system has evidence for one of them." |
| **B** | [polynomials](b/README.md), 0654 | **Mend, then take what is new**, inside program 12 | "Program 12 also shows that a polynomial has factors. All three kinds of yes are proved right for every input, by the written rules. *Not shown* never means *has factors*." |
| **C** | [the reader that ends](c/README.md), 0652 | **Take, in a form that copies nothing and has a proof. After the freeze** | "The Lean reader of edition 4's documents always comes to an end, and it is proved that its limits change nothing." Not: that it reads as the evaluator does; that is tested |

No wrong evidence got a yes in any of the programs, old or mended, and no document was found on which the old and the new reader differ.

## Open

1. **For the owner,** one sentence each:
   - **k:** Shall program 12 also show that a polynomial has factors, and get a second program for edition 4 that takes any prime and any degree? My lean: yes.
   - **l:** May the shelf get a program that checks whether linear equations have a solution, with four points and a parabola as its example? My lean: yes.
   - **For C,** no page changes: may the reader of edition 4's Lean text be changed so that Lean itself knows that it always ends, with no change to the edition or to any price? My lean: yes, after the freeze.
2. **Our own lines need a reader.** The most: `Shelf4/Linear` and program 23 (mine; hardly a definition of the delivery is left in it), `Shelf4/Poly` and `Shelf/Poly/Product.lean`, `LoomE4/DecodeEnds.lean`. Lean has checked the proofs. That the statements say what the pages say, only this session has read.
3. **No allowance is proved** to be enough, for 12 or for 23.
4. **Program 12 shows visitors little beyond degree 3 or 4** through `run.py`: it tries every possible divisor of a part, and the record passes 64 MiB. Only shifts 0 and 1. For degree 4 and more nobody has written a rival.
5. An input may have 100,000 places, so 23 ends between 220 and 260 equations with as many unknowns, compiled or not.
6. Numbers 21 and 22 belong to `four-new-programs`. If that comes too, the two must be fitted once ([INSTALL.md](INSTALL.md)).
7. **NOT RUN:** Windows; a browser; builds from nothing (`--fresh`); the whole fault sets, only those on 12, 23 and the reader; the patches together with the changed text of `guard-exit` beyond "they apply"; the visitors' walk after the mending.

Written 2026-12-24T22:45:54Z. SOURCE, run or read here, unless marked. PROPOSED only: nothing for main.

## What decided it

**A.** The mathematics holds ([my page](a/PROOF.md)). Its theorems speak of the program that runs, but only for inputs that already have the right form, and without interruptions. Now they hold for every input. 14 of its 29 definitions are never called, so **it doesn't rest on 0647 at all**, and its ten of 0641 are already the same as in the mended form: there is nothing to move. The new form pays about two thirds or less of the work. **It isn't as new as it looks:** `docs/start/RUN.md` already has a program for the same question in edition 3, tested, not proved.

**B.** This is program 12 of the shelf with three of 53 definitions exchanged, for 3 to 20 % less work. The delivery doesn't mention that 12 has a theorem for every input already. Worth having: the third answer, which no page mentioned and which had no proof, and its count, which showed how much good evidence the program refuses. Its page does say that "nothing shown" isn't "can be factored".

**C.** Right as delivered, but 110 lines were copied, and it had no proof that the bounds suffice. **No check would have noticed a bound that is half of what it is** for expressions or letters. Now it is proved for all nine functions: each satisfies the equation of its old text, and only one function does. About the old `partial` functions themselves nothing can be proved; there the comparison must do.

## In numbers

| | |
|---|---|
| A: my questions, wrong evidence, broken shapes | 30, 16, 22: 0 wrong. The delivery's program: 0 wrong on the first two |
| A: drawn systems against Python | 600, 0 wrong |
| B: my questions, wrong evidence, wrong shapes | 30, 25, 12: 67 of 67 for both programs |
| B: against the program of edition 3 | 381 and 341 inputs, no conflict |
| C: old, delivered and new reader | 1678 documents of the sets, also the refused ones, 1000 drawn and damaged, 6 at the limits: 0 differ. Processor time 0.95 to 1.27 of the old one |
| Planted faults | A: 8 in the program, 4 in Lean. B: 6 and 9. C: 4. All noticed |

**Against a rival that isn't written to lose.** A: solving in whole numbers costs 2, 4 and 8 times the check for 3, 6 and 12 unknowns (the delivery said 22 for 6, against a slower solver). B: for degree 2 and 3, trying the divisors of the constant is **cheaper** than evidence while the constant is small (5962 work against 16623), and dearer when it is large (725246 against 16705).

**In a minute:** A: 90 equations with 90 unknowns on the evaluator, about 200 compiled. B: a part of degree 6 modulo 3, or a product of degrees 20 and 20, on the evaluator; compiled about four times as fast. Through `run.py`: 28 equations; a part of degree 3.

**The example that somebody would ask.** A: is there a parabola through these four points? B: can an angle of 60° be divided into three with ruler and compass?

**The visitors** ([VISITORS.md](VISITORS.md)), two subagents: every prediction came out. They found one false sentence and a claim that went too far; both are mended.

## The patches

Three in [series](series), without a question about pages; two in [owner](owner). After the list of `last-reader`; tree with all: `b1fd1857615f512a3810d4c38eaaeeb47aa2c1d5`. On it: 56 of 56 shelf runs `MATCH`, 480 page outputs as printed and 0 not, the proofs of `E4`, `E3-shelf` and `E4-shelf` read again by the kernel (49, 70 and 129 files), no fingerprint moved ([joined.txt](joined.txt)). How: [INSTALL.md](INSTALL.md). What I expected before I opened anything: [BEFORE.md](BEFORE.md).

Lessons: look first whether the repository already answers the question of a delivery: A's stood on the page on running, B's was program 12, and neither delivery said so; and a "fault" that no test sees may be no fault, or a hole in the tests: decide which before going on.
New ideas: PROPOSED (1) prove limits by "the text has only one solution" wherever a `partial` function stands under a theorem (reference/lean) · (2) `borrow` for a program's proofs in the next edition, as for 12: 260 new lines instead of 3000 copied (reference/lean/E4-shelf) · (3) keep positive and negative sums apart and compare once, in any program that adds products with signs (docs/start) · (4) each delivery names the nearest thing in the repository and what it adds to it (cards for outside models)
