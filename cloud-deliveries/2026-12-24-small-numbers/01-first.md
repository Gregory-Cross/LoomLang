# 1. How can one know that a number stays below 2^64?

Written at 2026-12-25T00:00:13Z, before opening the design, the spec, or any of the earlier deliveries.
All of it is INFERENCE from general knowledge; nothing here is measured. It is not corrected later: 02 says where it was wrong.

Write W = 2^64. *Small* means < W. A *point* is a place in the program where a number is made.

| | Reason | What it gives | Weakness |
|---|---|---|---|
| A | The program alone | A bound that holds in every run, by an invariant at each point (remainder by a constant, a comparison just passed, a digit, a tag) | It says nothing about a sum in a loop or about anything that comes from the start. Finding the invariant is undecidable in general, so there is a list of shapes that work and a cliff beside it: a harmless edit can lose the bound |
| B | The start | The bound is a function f of the start, computed once: if f(start) < W, take the fast program, otherwise the exact one | Someone must find f and prove it. Worst-case f is often much too large, for example for an accumulator of products. The same source then has two compiled forms |
| C | The allowance | Whoever makes a number by steps that each pay at least 1 and each add at most c has value <= start + c * allowance | **It bounds steps, not values.** See below |
| D | A test while it runs | Needs no foresight: add, look at the carry, go to the exact form if it is set | A test at each operation. The way back needs a place where the exact program can take over with the same values and the same payments made. Both forms must be proved, and the seldom-used way back is the least tested code of all |

Three further answers that the question does not name:

- **E. It need not be small.** If a number is only used through its remainder by W, or only compared, the machine variable is right even when the number is large.
- **F. Somebody saw it.** An earlier run, or the record, shows the largest value. That is no reason for another start, only a guess that picks where D is worth doing. For the *same* start it is a reason, because a run is determined by its start.
- **G. The sort says so.** The author writes "a number below n" and must prove it where it is made. That is A with the work given to the author; it changes the language, not only the compiler.

## The allowance, more carefully

"Nobody can build a large number without paying for it" can mean two things.

1. *Pay by size*: making a number of b bits costs at least about b (or b/64). Then an allowance F gives bits <= F, that is value < 2^F.
   To get value < W from this one needs F < 64. **This is useless for the question.** Six squarings take 2 to 2^64.
2. *Pay by step, grow by addition of constants*: value <= start + c*F. With F < 2^63 and a small start this is a real proof.
   It covers counters, lengths, sizes, depths, indices and the sum of payments. It covers no product, and no sum of two variables: x := x + x doubles in one step.

So the allowance is a reason exactly for the numbers whose growth in each paid step is bounded by a constant (or, more generally, whose *total* growth is bounded by a linear function of what was paid).
The condition is visible in the program text, so C is really A with one more variable, the amount paid.
It also needs the allowance itself to be small, and an allowance is a number like any other: that is one test at the start (reason B).

## What I expect before looking

- PROPOSED order: A where it works for nothing, C for counters and sizes, D for the rest. B only as the one test that the start and the allowance are themselves small.
- I expect C to cover most *operations* of ordinary programs (counters, indices) and to miss just the interesting ones (accumulators, products, hashes).
- D can be cheap if the test comes *before* the payment and before any other effect of the step: then the way back is "do this one step exactly", and no work is undone.
  The hard case is a number that then stays large in a variable that has only 64 bits. Either every variable has two forms (a tag bit), or the whole loop changes over to the exact loop.
- What would show me wrong: a shelf program whose time goes mainly into numbers that are really large, or a profile in which numbers are a minor part of the 300 and tuples, calls and payments are the rest.
