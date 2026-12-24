# Report: the written form, read by a second session

**Verdicts**
- **The form and its tool: take it, mended.** Nested text beside the document is right. For texts laid out as the page shows I found no wrong document. But the tool took seven kinds of text that tell the eye one thing and the machine another; [my patch](mend/README.md) refuses them.
- **The name rule: take theirs.** Before I opened the design I had leaned to the same rule on my own ([01](01-NAMES-BEFORE.md)). Three conditions: (1) fix it as written in [EXACT.md](EXACT.md), because until now it stood only in the code; (2) let the decision cover *all* names the tool makes, also those of values, of `p1`, `p2` and of the run; (3) promise that a text which says nothing is **form 1 for ever**, and that later changes get a line `form 2`. The third makes the dear question much less dear.
- **The playground: ready to try.** Two patches, 744 added lines, 656 of them one new file; the engine is untouched ([playground](playground/README.md)).

**Still open**
1. The owner's choices: [a second opinion on one screen](06-FOR-THE-OWNER.md). The six are the right ones; I miss two (form 1 for ever; refuse what can be misread) and find one cost too low (`<` and `>` serve twice).
2. **No person has written with it.** My two writers were language models too.
3. Nobody but me has read my mends, EXACT.md, or the changes I made in the second reader.
4. `option.1` without content fits every `option.1` in a `case`, but only the empty one on the left of a rule. The page says so now; whether the form should refuse it is undecided.
5. Two spellings of é in a quoted name still give two names. Guards count from 1, everything else from 0. The limits 400 (length of a name) and 250 (depth, mine) are placeholders.
6. One of 3,000 fresh damaged texts is refused by the two readers at neighbouring lines.

## What was asked, and what came out

| | Result |
|---|---|
| 1. Two rules before the design | [01-NAMES-BEFORE.md](01-NAMES-BEFORE.md), pushed as the first commit |
| 2. The name rule | [02-NAMES.md](02-NAMES.md). A new `let` changes no other name. A guard or a wrap changes 1 to 2 %, and in about half of these the old name then means *another* part, which nobody notices. A new first rule changes 20 % (10 edits only) |
| 3. The grammar | [03-GRAMMAR.md](03-GRAMMAR.md), with what must stay free. Free: new lines, modules, texts, sorts, tuple patterns. Taken: `-`, and `>` inside a tuple. New operation words may only be reserved from the edition that brings them |
| 4. The tool and a second reader | [04-TOOL.md](04-TOOL.md). All 764 lines read, 12 findings. From the author's pages alone the reader gave **not one** same document; from EXACT.md it gave **all** 2,000 drawn programs. Now 7,035 texts and 200 wrong ones agree, none differs |
| 5. The playground | Works in Chromium, 10 of 10; pictures in [pictures](pictures) |
| 6. Two writers | [05-TRIAL.md](05-TRIAL.md). Right at the first run, both programs, both writers; 18 and 12 stops. The worst: the page's figure for the grant was too low |
| 7. The owner's page | [06-FOR-THE-OWNER.md](06-FOR-THE-OWNER.md) |

**Who did what.** Subagents wrote the second reader (without sight of the tool) and played the two writers. I read and judged all of it, and settled the last differences in the reader myself, so its evidence is weaker for the *lines* of refusals than for the documents.

**Corrected on the way.** My first page said that old names mostly vanish after an edit; measured, about half are taken by another part. Two of my first four planted faults went unnoticed, since texts that the tool writes itself never contain `>` as a question or a bare `;`. So I added texts drawn from the grammar; all six faults are noticed now.

**NOT RUN:** Lean, Windows, compiled programs, Firefox, Safari, a telephone, the playground's `compare.mjs`, edition 4 once it is frozen. The evaluator is OCaml 4.14.1 on Linux, not the recorded build.

**Next, PROPOSED:** the owner decides question 3 together with "form 1 for ever"; somebody reads `mend/`; two or three people write a program each, best in the playground; then the pages of `docs/start`.

Lessons: a second reader written from the page alone tests the page more than the tool; and texts made by a tool's own writer never show what people write, so draw texts from the grammar too, and plant faults until each group of texts has caught one.
New ideas: PROPOSED (1) the line `form N`, for any text format we may have to change later (design); (2) count apart the names that vanish and the names that another part takes over, wherever records or proofs cite names (SkeinLab, record-diff); (3) let `draw_text.py` feed the comparison of the evaluator, the compiler and the Rust evaluator, since it uses all forms as people write them (tests); (4) the table "what each line has cost" for the JSON examples of the playground too.
