# 3. Choices: the statement, before its proof

Written 2026-12-24T18:30:31Z. PROPOSED. [statement/](statement) has `CText.lean` (reader), `Source.lean` (programs, layout), `Assumed.lean` (suppositions; `Right` at its end). No proof of it exists while this is pushed. SOURCE, run here: with this layout `accepts` (compiled) takes the emitter's text for 240 of 240 random programs, 191 of them with a `case_of`, 97 with a choice at the start of a path.

> `text_right`: if `accepts text p` computes to true, then `Right text p`, now also for programs with `case_of`: arms, else, variables of arms, choices in subjects and in paths, to any depth.

**(b1), the cell of a value.** Each layout function gets a fourth number, `w`: the cell of the form's value, given by the form around it. `temps` counts a form's temporaries *without* that cell. So the body of a `let` and the paths of a choice simply get the `w` of the whole.

**The text stays a list of lines.** The road wanted a line that holds lists of lines. Instead there are three new lines, `select i`, `path k` and `join`, and `Machine.line` says what the braces mean: `branch b` finds the block for b, `later` the end of the chain. So reader, `print`, `At` and `Leads` stay flat, and `print` can still be compared line by line.

**Changed or new in what is supposed** (13 before, 16 now):

- `r_enter`: `a1_enter` sends a line and changes nothing else. `r_select`: `a1_select` empties the subject's cell, fills one other or none, gives the path's number. Which path, that is read off the text's own arrays (`CText.way`). Both can meet a limit.
- `r_guard`: the build's stop "stack guard" doesn't come from a text without calls. A run is `Whole` if it ends with exit 0 **and** its last line isn't that stop. So the statement names the line already; with calls only `r_guard` goes.
- `Right` asks that edition 3 admits the start (`LoomE3.Program.enters`). Before, it spoke of programs too that the language refuses (02-reading.md).
