# The tool, read line by line, and a second reader

SOURCE unless marked. Tool: `tool/loomtext.py` at `88662c21`, 764 lines, all read. Evaluator: built here from `8ba9ad83` with the eight patches, OCaml 4.14.1.

**Verdict: sound where it takes a text that is laid out as the page shows; too kind to texts that aren't.** For a properly laid out text I found no wrong document. The way back, document to text, held on the mended tool for the author's 1,000 drawn documents and 2,000 others. Its price tables agree with what the evaluator charges in 700 drawn operations, but for one case.

## What I found

| | Weight | Finding | Mended |
|---|---|---|---|
| 1 | **high** | Seven kinds of text that say one thing to the eye and another to the tool: an inner part in the column of the outer one, a bare `;`, an `else` behind a second `if`, a line that begins with `-` ([grammar](03-GRAMMAR.md#can-a-text-be-read-two-ways)) | yes |
| 2 | **high** | `option.1` without content fits every `option.1` in a `case`, but on the left of a rule only the empty one. `f(option.1) = 1` with the input `option.1(4)` goes silently to the next rule. The evaluator does as told; no page said it. Found by the second reader's author | page only |
| 3 | medium | `input = 5` makes a constant called input, `edition = 4` leaves edition 3 | yes |
| 4 | medium | "Hidden characters are refused everywhere": U+3164, U+FE0F, U+034F and others passed | yes |
| 5 | medium | Taken, but refused by the evaluator without a line: a dot in the name of a definition, parameter or variable; `0b0011`; a `"` in a name | yes |
| 6 | small | A refusal named the line of the *next* item where an item breaks off; `if x is`, `one =` and others read on across column 1 | yes |
| 7 | small | Nothing said how deep brackets may go: 7,000 gave a refusal without a line. Now 250, with a line (a placeholder, not derived) | yes |
| 8 | small | `t.0` for `t[0]` was answered with "write choice t 2"; `(a, b)` with "expected )" | yes |
| 9 | small | `builtin` twice, `order of f()` twice: the last won silently. `compare = 3` was a constant nobody can name | yes |
| 10 | small | `price` ignores that shifting 0 is cheaper: quotes 43 work, 18 are paid ([results/prices.txt](results/prices.txt)). An estimate that is too high | no |
| 11 | small | `paid` without a record and `--digits` without a number end in a Python error | no |
| 12 | small | `select main nowhere 1` is taken, though there is no such site; it matters only for the longer report | no |

Not a fault, but to know: `f(x) = x` as a later rule takes everything, and rules below it are taken in silence; as a *first* line the tool refuses the next one.

## The second reader

`reader/loomtext.js`, 657 lines, JavaScript, nothing taken from the tool. Written by a subagent that had only the pages; I read all of it.

| Stage | Same document, 2,000 drawn programs | 200 wrong texts: the same line |
|---|---|---|
| 1. From the author's pages alone | **none** | 170 |
| 2. From my page [EXACT.md](EXACT.md), tool with my first mends | **all** | 194 |
| 3. After settling the differences in page, tool or reader | all | **200** |

**Stage 1 is the finding that matters for the owner's third choice:** the rule for names stood nowhere. The pages give two examples, `body-then-left` and `r-is-left`; the reader's author had to invent the rest and listed [108 gaps](reader/GAPS.md). A rule that is to be fixed for ever has to be written down first. EXACT.md does that; [47 more](reader/GAPS2.md) were asked of it, and those that made a difference are answered in it now.

The last state ([results/compare.txt](results/compare.txt)). Each drawn program is compared twice, with its old names and without:

| Texts | | Same document | Refused at the same line | Different |
|---|---:|---:|---:|---:|
| The shelf, the author's programs and trial | 35 | 35 | | 0 |
| 2,000 drawn documents, written out by the tool | 4,000 | 3,930 | 70 | 0 |
| 3,000 texts drawn from the grammar (`checks/draw_text.py`) | 3,000 | 1,301 | 1,699 | 0 |
| 200 wrong texts: the author's 33 and 167 with random damage | 200 | | 200 | 0 |
| 3,000 more with random damage, not used while mending | 3,000 | | 2,999 | 1 |

The one: an arm `else` whose `->` is torn apart, where both refuse and name neighbouring lines. Open.

- **Of what the tool took from drawn texts, the evaluator took 289 of 289.**
- **Planted faults** ([results/reader-faults.txt](results/reader-faults.txt)): six in the reader, all noticed. But three of them, `>` read as `<`, the bare `;`, and the column of inner parts, were noticed *only* by the texts from the grammar, which I added for that reason. Texts that the tool writes itself never contain them. The author's checks have the same blind spot.
- **How independent is it?** Stage 2 fully. In stage 3 I changed the reader myself, with the tool before my eyes, in some twenty places, most about the line of a refusal. The shared part of the evidence is therefore the lines, not the documents.
- The author's own checks pass on the mended tool ([results/authors-checks.txt](results/authors-checks.txt)), and every text of the delivery and of my trial gives the same document as before.
