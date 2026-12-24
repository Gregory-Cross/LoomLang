# Which late word can give a wrong record?

SOURCE unless marked: read in `a1_runtime.c`, `a1_records.c`, `a1_analysis.h`, `a1_rules.h` and `a1_case.h` after the eight patches of edition 4. "Closed" means that a wrong word ends in exit 2 or doesn't compile. **RUN**: one such word was changed, compiled and run, and gave exit 0 and another record than the evaluator ([results/wrong-words.txt](results/wrong-words.txt)). Everything that touches an index, a size, a pointer or a declaration is judged by reading only: NOT RUN.

## The initializer of the image (Dot's group: 35,228)

| Column | Used for | A wrong word |
|---|---|---|
| subject, profile | compared with the offer | closed |
| **definition, binder** | start context, claim, entry's record; selection | wrong record, **RUN** |
| nodes, count, capacity, tables of tickets, visits, sets, positions, subjects and their counts | storage, loops | too small: closed ("ticket table" and the like), but a `count` without a last definition that nothing calls and that has no literal is only missed by a selection there. Too large: reads past the table. **Named, not reread** |
| written, its count | walk of the literals | reread by `print_roots`, count by `valid`. In an image that only reports, `print_roots` isn't called: a wrong number could hide a ground. **Named** |
| choice_faults | number of the program's grounds | closed (`valid`, or two grounds) |
| **edition** | spelling of the records | editions 3 and 4: closed. **Edition 2: a 3 passes, wrong record, RUN** |
| declared, its count | compared with the offer | closed |
| **choices, their count** | every record's context, tags, search | next table |
| **spoiled, its count** | grounds of the pool | empty in an image that runs. In one that reports it could hide a ground |
| **report** | the report of a sole ground, copied as it is | wrong report, **RUN** |
| **first** | counter of a shared operand | `NULL` in its place: each copy counts its own visits. INFERENCE |
| **screened** | refusal of a program that edition 3-d doesn't run | `NULL` in its place: the program runs. INFERENCE |
| ruled, its count | rule definitions in the record | closed: `valid` compares each number and the count |

## The other groups

| Group (Dot's count) | Finding |
|---|---|
| Tables of choices and rules (33,950) | **Names and counts of the choices: wrong record, RUN**, in editions 3 and 4, for declared and built-in ones. `valid` looks only at the numbers of the cases that the program itself writes. `declared` and `ruled`: closed |
| Storage declarations (16,960) | A first counter of visits that isn't 0 would give the entry another visit number (INFERENCE): the reread asks for `={0};` everywhere. Lengths: as the sizes above |
| Texts of diagnostics (274,765) | Only the words after a fault, on standard error with exit 2. In a right run `a1_cell_full` is called too, and 17 is added to its pointer, but nothing reads there |
| The rest (72,927) | Prototypes, `a1_image`, `a1_root`, the filler of the development build: another word doesn't compile, changes nothing or ends the run. **But the node rows of an image that only reports are here too**: a wrong site's name can hide a second ground, so that the image reports where it must refuse, **RUN** |

## Outside the census: the second writer

`a1_emit.py` prints programs of edition 1 with one definition by itself, without `calls.py`. Dot's patch isn't called there. Entry's name, entry's parameter and the definition in the entry's row: wrong record, **RUN**, all three.

## Beside COLUMNS.md

The checker of that branch closes the same columns: 2, 3, 17, 20 to 25, 28 and the `{0}`. For the images of edition 3 that run, the two lists agree. Edition 2's number, images that only report and the second writer aren't its subject.
