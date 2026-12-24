# C, the written form: a verdict only

SOURCE unless marked: run here on the tool with both mends, the second reader in JavaScript, and the evaluator built from `reference/ocaml` with OCaml 4.14.1.

**The mends are right and lose nothing: GO as a trial tool. Before the form is called fixed, five things have to be settled.** None of this is in the install list.

| Part | Verdict |
|---|---|
| `mend/1-tool.patch`, `mend/2-pages.patch` | **GO** |
| `EXACT.md`, sections 1 to 4 | **GO with mends**: four sentences are false for the tool, nine can be read in two ways |
| `playground/1-reader.patch` | **GO with mends**: finding 3 |
| `playground/2-page.patch` | **GO with mends**: it doesn't fit the page of the install list; one word has to be fitted (below) |

## Texts that a person could misread

I wrote 33 texts, and for each what the eye reads, before I ran them ([script](checks/misread.py), [output](logs/misread.txt)). The two readers, tool and JavaScript, gave the same document or the same refused line in all 33. 28 were refused or read as the eye reads them, or as the page says. These need a word:

| | Text | The eye | The tool |
|---|---|---|---|
| **1** | `let a = x + 1`, and below it, further right, `* 2`, for x = 5 | 12 | **7** |
| **2** | `let a = if x = 5 then 1 else 2`, and below it, further right, `+ 10` | 11 | **1** |
| 3 | the same `* 2` inside brackets, `f(x + 1` / `* 2)` | either | 7 |
| 4 | a name in quotes with a Cyrillic letter that looks like x | x | another name |
| 5 | `f(option.1) = …` on the left of a rule, input `option.1(4)` | fits | doesn't fit. The page says so |

1 and 2 are the kind that the mend set out to refuse: the line break and the column say one thing, the grammar another. PROPOSED: refuse a line that begins with `*` if an unbracketed `+` or `-` stands before it in the same sum, and a line that begins with `+ - *` if what it goes on with began after `else`, `then` or `->` in a line above.

## What else was found

A subagent that wrote none of it read the mends line by line and compared the tools on texts of its own. I ran findings 3 to 5 again.

3. **The two readers differ on an ordinary program.** `f(option.1(v)) = v`, and as second rule `f(option.0) =` / `let v = 1` / `v`: the tool refuses it, since `v` is a variable of *some* rule. The page's reader takes it, since EXACT.md says "of *its* rule". It was the only difference in 7,440 properly laid out texts, and it hit 910 of them. **Somebody has to decide which is meant.**
4. **Two ways across column 1 are open.** `main(x) = q:` and, in column 1, `if x = 1 then 2 else 3`; and an arm in column 1 after a `;`. The tool takes both, the other reader refuses them. EXACT.md says that nothing inside an item begins in column 1.
5. The tool takes `main(entry) = entry`, which the evaluator then refuses without naming a line.
6. The page draws all lines of the text anew at each step: 0.15 s a step with 1,000 lines, 2.5 s with 20,000.
7. The limit of 250 on depth doesn't hold for constants and patterns.

**What held.** 7,440 texts and 42 files: no other document than before the mends, and none newly refused. 72,048 damaged texts: never two different documents from the two readers, and no Python error. No text of a visitor gets into the page as HTML.

**To fit `2-page.patch` on the install list:** its context line in `index.html` has `position]</code> <code>["length"`; it must be `position]</code> and <code>["length"`. With that it applies, and the authors' own `visit.cjs` passes 10 of 10.

**NOT RUN:** sections 5 to 7 of EXACT.md but in passing, `price` and `paid`, Firefox, Safari, a telephone. Of 343 damaged texts on which the readers named another line or only one refused, only the smallest of each kind was looked at.
