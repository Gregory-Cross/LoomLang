# 1. What "the compiled text is right" should say, for one addition

Written 2026-12-24T16:25:37Z, before I opened the delivery 0619 (I had seen its list of file names, nothing else).

SOURCE for the forms: the text that `calls.py` writes for `(x + 2) + x`, and `a1_runtime.c`, `a1_records.c`, `a1.h` after the eight patches. The statement is PROPOSED.

## The statement

Let P be the program `main(x) = a + b`, where each of a and b is `x` or a literal. Let **T be the text: the finite sequence of characters that the emitter writes for P**, from `#include "a1.h"` to its last line break.

Let ⟦·⟧ be *any* meaning of C texts for which these hold:

- (C) the few forms of C that T uses mean what the C standard says: a table of constants, one call after another, `if(!f(...)) goto stop;`, `return`, one loop that counts down;
- (R) each function of the runtime does its own small task: `a1_step(r,&f,i)` pays for *one* event, that of row i of the table that stands *in the text*, takes the operands from the cells that this row names, puts the value into the cell that this row names, and writes one line; or it is refused, writes the line that says so, and gives false. `a1_release` empties a cell. `a1_move` and `a1_project` hand the last value out and write the last line.

Then for every pool of values, every input v, every allowance K = (work, construction) and every schedule of the host:

> the record that ⟦T⟧ writes on (v, K) = the record of the run of P on (v, K).

The right side is the one that exists already (`LoomE3.Runs`, compared with the reference evaluator). It is not defined anew for this theorem.

## What is the text: characters, tokens, a tree, a list of steps?

**Characters.** That is what the emitter hands to GCC. Tokens, tree and steps are in between and belong into the proof: a function `read` takes the characters and gives a tree or refuses. Three demands on it:

1. It is a function of the characters alone. It doesn't know P.
2. It overlooks nothing: whatever it accepts, it can write again, and the same characters come out. Else a `#define` or a second assignment could stand in the text without being seen.
3. What it can't read it refuses. Refusing is no fault; accepting something with another meaning is.

If a statement begins with the tree or with the list of steps, then the step from the characters to it is a further assumption and must be named as one.

## What such a statement must not do

- **Speak of an own evaluator of an own text.** Then it says that two definitions of its author agree.
- **Assume about the runtime what is to be proved.** (R) may speak of one call, never of the sum of the program. The order of the calls, which cell feeds which event, that a refused event ends the run: all that must come out of the text.
- **Take the table from P.** The rows must come out of T. If T has a wrong row, the left side must be wrong.
- **Assume more than can be true.** There must be one example of a meaning that satisfies (C) and (R), else the theorem could be empty.
- **Hide the refusals.** A record of a run that is cut at its second event is a record too.

## How it could be shown false

Exchange the two numbers in `args_3`; write another literal into a row; leave out a line `a1_step`; put `return M1_DONE;` before the end. For each of these the left side changes. A theorem whose proof still passes says nothing about the text.

## What I would accept as less

The same for a named printing step on both sides (the record as a list of events with place, visit, row and price, and an end), if it is said which members of the printed line it leaves out. The same without storage and transport failures, which no program causes.
