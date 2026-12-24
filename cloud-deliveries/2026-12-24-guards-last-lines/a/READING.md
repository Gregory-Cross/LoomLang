# A. The reread of the late words: the reading

SOURCE unless marked. Base: edition 4's tree. All runs on Linux, GCC, OCaml 4.14.1. Windows and the pinned compiler: NOT RUN.

## 1. My list against FIELDS.md

The lists agree on every column that the patch rereads. **Five words are missing from the patch. All are plain data, and each gave exit 0 and a wrong record** ([results/open-words.txt](results/open-words.txt)). The right text of each start agrees with the evaluator.

| Word | What a wrong one does | FIELDS.md says |
|---|---|---|
| operation in a row of an image that only reports | LET printed as LOCAL: a selection of that let is no ground any more, so the image reports where it must refuse | "a wrong site's name" only |
| `written` in the same image | the first root twice: the ground of the second literal is hidden, same effect | "Named", not reread |
| number of a program's bad cases, edition 2 | 0 for 1: a report where the start has two grounds | "closed", which holds for editions 3 and 4 only |
| number of rows | one less, where the last definition is never called and has no literal: a selection there gives "unknown occurrence" | "Named", not reread |
| the site text in the entry's row, edition 1 with one definition | every record names another site | not named |

Still not reread, by INFERENCE without harm for a record: names of arrays in the image's row, lengths of arrays, tickets, sets, positions and subjects (a fault, or memory), and the words of the diagnostics. Order in `spoiled` can only add a ground, never hide one.

## 2. `print_image` line by line

- Right side: the entry and the parameter come from the resolved program (from the document in an image that only reports), the choices and the edition from the document, the ground from the same list that the writer used. Nothing comes from the printed text.
- Left side: the final text, after all lines are joined. So a later line can't bypass it.
- `report_halves` makes both the printed report and the wanted one. A fault in it isn't seen here; the comparison with the evaluator sees it.
- Refusal of a right image: none in 8,028 emissions (4,014 documents of the repository's sets, both modes, with 68 of my own, 40 of which get a text, that have odd names: empty, `NULL`, `0`, quote, backslash, brace and comma, line end, a row of the table as a name, 5,000 letters; each with one definition and with two, running and only reporting). Same bytes or same refusal before and after ([checks/right_set.py](checks/right_set.py)).

## 3. The kept test

22 changed words now, 15 before. I took out every comparison, every side of an `and`, every single word of a compared row and all three calls, 29 cuts: the test fails each time ([results/take-out.txt](results/take-out.txt)).

## 4. Length

Nothing had to go. The three calls and `report_halves` are needed; `c_value` is the shortest way to compare names with odd letters. My mend adds 8 lines net ([my-lines.diff](my-lines.diff)): it compares a row's words as one value in place of four picked columns.

Tree of `compiler/m2/machine` with edition 4 and this patch: `896ea93`.
