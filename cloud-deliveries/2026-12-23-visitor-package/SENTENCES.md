# Sentences that only this session has read

SOURCE. The base is PAGES.patch, read by several. Every change in its pages is listed here, old line (-) and new line (+). No other page of PAGES.patch is changed.

```diff
+++ b/README.md
-Six short pages, in this order:
+Eight short pages, in this order:
+7. [A shelf of small programs](examples/README.md): 13 of them, from an addition to a certificate that a number is prime, each with its answers and prices.
+8. [A page for a language model](docs/start/MODEL.md): give it to a model, and let it write the program.
-The folder [playground](playground/README.md) is the exception: it is an outside contribution, and the paragraph above does not speak for it.
+The folders [playground](playground/README.md) and [examples](examples/README.md) are the exceptions: they are outside contributions, and the paragraph above does not speak for them.
+++ b/docs/start/RUN.md
+If none of them is there yet, this downloads about 250 MB.
-Tried on Ubuntu 24.04 only. On Windows and macOS, use the browser: this build wasn't tried there, and on Windows the script can't start.
+Tried on Ubuntu 24.04 only, from an empty system. Ubuntu 22.04 installs OCaml 4.13, which is older than what was tried. On Windows and macOS, use the browser. On Windows the script can't start. For macOS it was only read, never run: `brew install git python ocaml` should bring the tools, but macOS may refuse the memory limit that the script sets.
+++ b/docs/start/SHEET.md
-- **a, b** are the bits of the two numbers, not the numbers. m is the larger of a and b, and p = bits(2(a + b + 2)).
-- **h** is the bits of a number, and 1 for a tuple or a case. **j** is the number of fields, **s** the sum of their h.
+- **a, b** are the bits of the two numbers, not the numbers. a belongs to the first operand. m is the larger of a and b, and p = bits(2(a + b + 2)).
+- **h** is the bits of a number, and 1 for a tuple or a case. **j** is the number of fields, **s** the sum of their h. **i** is the position that `get` is given.
+- **`case_of`** has no price of its own: you pay for the subject S and for the one branch that is chosen.
+Next: [a shelf of small programs](../../examples/README.md).
+++ b/docs/start/WRITE.md
+If JSON is new to you: `{ }` holds pairs of a name and a value, in any order, with a colon between the two; `[ ]` holds a list, where the order counts. Commas stand between entries, never after the last. Names and texts are in double quotes, numbers are not. It is easiest to change a file that works.
-| `program` | the definitions, and in `entry` the one to begin with; it takes one input |
+| `program` | the definitions, and in `entry` the one to begin with; it takes one input. Several values go in as one tuple, and `get` reads them |
-That is a proper ending, not a mistake in your file: the addition of longer numbers costs more than what was left. The [price list](SHEET.md#expressions-and-prices) gives 41 work for this addition, and 1 each for entering `main` and for the two reads. Set `W` to 44 and run it again: 14.
+That is a proper ending, not a mistake in your file: the addition of longer numbers costs more than what was left. The [price list](SHEET.md#expressions-and-prices) gives 41 work for this addition, and 1 each for entering `main` and for the two reads. Set `W` to 44 and run it again: 14. (The 4 construction for it are covered by the 5 in `C`.)
+Programs to compare with, some of these among them, are on [the shelf](../../examples/README.md).
```

Whole pages that are mine:

- `examples/README.md` and the 13 pages below it. The mathematics was taken from the pages that had a reader and written again in the words of pages 1 to 6. The two readers of this session read them before the repairs; the parts on what a certificate must hold (08 to 13) were rewritten after that, and nobody else has read them. Each was tried: `checks/facts.py`.
- `docs/start/MODEL.md`: from the JSON form of the earlier sheet, with the sentence on `else` that the last review added. One fresh model worked from it; three sentences were added after that.
- `examples/07-exact-difference`: program, inputs and answers.

Changed code: `examples/run.py` (readable lines, a default place for the evaluator, `--json`, 30 seconds instead of 5, starts written without running), `examples/catalogue.json`, and the new `docs/start/check_pages.py`.

Left out of the shelf: `07-total-witness`, and `SOURCE.md`, which listed work records. `06-double-witness` is now `06-check-a-double`.
