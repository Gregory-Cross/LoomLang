# Typing a program in the playground

**It stays small.** Two patches on top of patches 1 to 5 of `claude/cloud-2026-12-24-playground-four` at `65096fde`:

| Patch | Lines | What |
|---|---:|---|
| `1-reader.patch` | 656 | the new file `loomtext.js`, the second reader; it touches nothing old |
| `2-page.patch` | 88 added, 6 taken out | a box for the text, a button, a file opener; a table of the text with what each line has paid so far. In the README a line for the file |

The engine `loom.js` isn't touched. The text becomes a start document, and that goes the way of every other document; one can look at it in the box below. A wrong text is refused with its line. The price beside a line follows the steps, forward and back.

Pictures: [the box](../pictures/text-run.png), [the price beside the lines](../pictures/lines.png), [a refusal](../pictures/wrong.png).

SOURCE, run in Chromium from the disk: `checks/visit.cjs`, 10 of 10 ([output](../results/visit.txt)). With a planted fault (the sums aren't taken back when one steps back) it fails. The playground's own `edition4.mjs` and `check_pages.py` (105 as printed) pass as before.

**Not in it, PROPOSED for later**
- Showing an *old* document as text needs the way back, some 200 lines in Python and not written in JavaScript. Until then the page shows examples in its own notation and a visitor's text in the new one: two ways of writing on one page.
- An estimate before the run (`price`). The run itself is so quick that I don't miss it.
- `docs/start/WRITE.md` still says that Loom has no written syntax. It should change only when the owner has decided.

NOT RUN: Firefox, Safari, a telephone, the whole comparison `compare.mjs` (its engine is untouched).
