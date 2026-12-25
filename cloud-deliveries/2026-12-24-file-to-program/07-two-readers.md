# 7. The evaluator's own reader

SOURCE, run here, but for the lines marked. The evaluator in OCaml reads documents with 200 lines of its own for letters (`json_in.ml`) and a long function for the rest (`program.ml`). Nothing is proved of them.

## How well do the documents of the sets show that both read alike?

First a correction: the 1,678 documents of `algebra-read` were read by the *old and the new Lean reader*, not by the evaluator. So I ran them, 1,707 on this tree, through both:

| | Documents | Differ |
|---|---|---|
| comparable: 1,108 runs, 235 refused, 59 with grounds | 1,402 | **0** |
| of older editions, which Lean's reader doesn't know | 305 | |

A run is compared with every place, price, name and balance, for both observers. This is strong for what people write: a wrong scope, a wrong order of operands or another value would change a run. It is weak for the *edges of the format*, for two reasons. The documents were made by programs that write clean JSON; and a refusal agrees with a refusal, whatever the two reasons are.

**Measured by planted faults** in a copy of the evaluator's reader ([checks/mutants.py](checks/mutants.py)): how many answers change?

| Planted | Sets, 1,707 | Unusual, 153 |
|---|---|---|
| a leading zero is taken | 0 | 0 |
| DEL is taken for a control byte | 2 | 1 |
| a member twice is taken | 2 | 1 |
| a surrogate is taken | 0 | 1 |
| a form feed is a space | 0 | 1 |
| what follows the document is passed over | 0 | 2 |
| digits: a high zero is taken | 3 | 1 |
| declarations aren't sorted by name | 0 | 0 |
| the built-in choices in another order | 0 | 0 |

Three are noticed by neither. A leading zero is refused a second time further on. The order of the declarations and of the built-in choices seems to have no effect on an answer (INFERENCE).

So the sets don't notice a reader that takes a surrogate, takes a form feed for a space, or passes over what follows the document.

## Which kind would show a difference?

**A document that is right letter by letter, or nearly, but written as nobody writes it.** Not a damaged one: almost any damage makes both refuse. The two texts part where each has made a choice of its own: names with odd characters, one content written in two ways, numbers beyond 64 bits (OCaml has machine integers, Lean hasn't), names that look like generated ones (`r0`, `b0`, `entry`), empty lists, a member twice, bytes that aren't UTF-8.

**Tried: 153 of that kind, not fifty** ([checks/unusual.py](checks/unusual.py), [results/unusual.txt](results/unusual.txt)): 57 run, 85 are refused, 11 get a report before entry. **0 differ.**

Three things that a user may find strange, the same in both readers:

- a definition that nobody calls is passed over in silence, but not a fault in it;
- two labels that look alike (é in one letter or in two; Latin and Cyrillic a) are two labels. *Here a person and the program may see different things*;
- a case of an undeclared choice in the pool is fine as long as nobody uses it.

**Not covered:** documents with an end of line inside (the Lean program takes one document from each line; I put a space there); limits of 100,000; nesting at 64, which no right document reaches; the reader of the C runtime.
