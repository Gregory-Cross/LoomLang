# How long a name holds: the best case for the last read

**My lean stays with the end of the scope, for this edition.** But the case for the last read is stronger than DIFFERENCES.md makes it, and there is a third way that nobody has named.

SOURCE, run here with my own counter (`names.txt`, `rules.txt`). It gives the author's ten numbers for both rules. The older evaluator patch for the last read: NOT RUN.

## The case for it

1. **On real programs it more than halves the number.** The shelf wasn't written to make this point:

| Program | scope | of it calls | last read | of it calls |
|---|---:|---:|---:|---:|
| 08 prime proof tree | 113 | 102 | 45 | 28 |
| 10 Pell, least solution | 101 | 87 | 37 | 25 |
| 12 irreducible polynomial, second input | 185 | 68 | 117 | 33 |

   From 08 to 13 it saves 37 to 63 %. On 1,500 drawn programs the median is only 7 %, so drawn programs hide the question.
2. **It measures the computation, not the writing.** `let a = x+1 in (a+1)+1` with 64 digits needs 193 under scope, `((x+1)+1)+1` needs 129. Under last read both need 129. A number that changes when one gives a name to a step is hard to explain in a language made for mathematics.
3. **A wrong stop is worse than a late one.** Under scope a run is refused for values that nothing can ever look at again.
4. **It never needs more.** At no check of the 1,500 programs did it ask more than scope.

## What it costs

- **The reader of a record.** Under scope one looks at the program and asks "is this let closed?". Under last read one needs, for each site, the set of names that can still be read after it: a table of five rows, four moments at which a name can end, and an exception for a shared operand. My counter needed about 15 lines more. No line of the record shows either kind of end.
- **The writer of an evaluator.** New places to let go, in the reference and in the compiled runtime.
- **The program text.** A read added in a branch that isn't taken changes the amount. Under scope only what the run does counts, given the names. This is the same fault for which the written path was dropped in question 1, and the strongest point against it.
- **No way back.** Scope can be loosened later without stopping a program that fits; the reverse can't.

## A third way (PROPOSED)

**A call in last place lets go of all names, also when it calls another definition.** Today only a call of the same definition does, by the jump. It needs one sentence and no table. The walk over the text that finds the jumps finds these calls too.

| | scope | third way | last read |
|---|---:|---:|---:|
| two definitions in turn, 400 calls | 3,895 | 405 | 405 |
| 09 shortest walk | 77 | 46 | 31 |
| 10 Pell | 101 | 58 | 37 |
| 13 code distance | 82 | 59 | 38 |
| 08 prime proof tree | 113 | 113 | 45 |
| 12, second input | 185 | 167 | 117 |

It doesn't look at reads, so a branch not taken can't change the number and the reader needs no sets. It costs one new place to let go in both evaluator and runtime, and a change to E3-b, where a let goes *after* its body. It never asked more than scope or less than last read. The open call itself still counts 1.
Why not now: nobody has reviewed or built it. It lies between the two, so it can be taken later without stopping a program that fits. That makes "scope now" the better first step.
