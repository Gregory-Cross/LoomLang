# Two programs to plan by hand

You get the page *How a compiled program is laid out*, the pages of editions 3 and 4 (`EDITION.md`), and two programs. Each file has the `profile` (`a3b-pair`: edition 3, `a4-pair`: edition 4), the declared choices with their numbers of alternatives, and the program as its document has it. The order of members in the file is the written order. Plan by hand from the pages alone. Don't write a program that plans, and don't look at any file but these.

Write for program 4 and 5 a file `plan-4.json`, `plan-5.json` with exactly these members and forms (the numbers here are made up):

~~~
{"profile": "a4-pair",
 "definitions": ["m", "f"],                       names in the order of their numbers
 "rows": [{"row": 1, "definition": "m", "site": "x", "cell": 4, "variables": []}, ...],      row 0 left out
 "first": null,                                   or the whole array, row 0 included
 "written": [3, 7, 0],                            the whole array, its last 0 included
 "functions": {"root": {"cells": 9, "names": ["root", "m.x", "t1", ...], "jumps": [5], "handed_over": [], "waiting": {"8": "definition_1"}},
               "definition_1": {...}},            one for each function of a definition that is printed
 "drivers": {"group_1": {"members": [1, 2], "ways": [[8, 2], ...], "room": 2}},      {} if there is none
 "tables": {"D=1": {"tickets": 9, "sets": 1, "positions": 2, "subjects": 0}, ...},
 "order": ["group_1", "definition_2", ...]}       all functions as printed, drivers included
~~~

- `cell`: the cell that the rules give to the site, also for a call that never gives a value.
- `variables`: `[[c]]` for a `let`; for a `case_of` one list for each path, `[c]` for an arm and `[]` for the `else`; for a definition by rules one list for each rule with the cells of its variables; `[]` for any other site.
- `jumps`, `handed_over`: rows, from small to large. `waiting`: for each waiting call its row, as a text, and the function that it calls.
- `ways`: pairs of the call's row and the number of its callee.
- `tables`: 0 where there is no such array. Program 4: D = 1, 2, 4, 64. Program 5: D = 1, 2, 3. That D is never below 64 in a real build doesn't matter here.

Then write `REMARKS.md`: each place where a page said nothing, could be read in two ways, or used a word that it doesn't explain: the rule's number, what you asked yourself, what you assumed. That list matters more than the plans. Say also which rule you needed to read more than twice.
