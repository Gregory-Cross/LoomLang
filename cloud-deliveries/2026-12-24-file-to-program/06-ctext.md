# 6. Does this close point 4 of text-theorem-five?

*"The way from the document to the program isn't proved."* **For one document it is closed, for all of them nearly.** SOURCE unless marked.

**Closed, for one document.** Program 01 has an accepted C text there. [Patch 22](series/22-text-from-file.patch) adds `Doc.right`: *a computer that has the 26 suppositions, takes this text with this document's offer, and ends with exit 0, writes the record of a run of these bytes; and these bytes have no other run.* The kernel checks it in under 2 s. This is the first theorem that goes from the bytes of a document to the record of a C text.

**Not closed for the tool.** `textcheck4` reads the document with a reader of its own (`sourceOf`, 60 lines), which nothing connects with the rules. Two ways, both PROPOSED:

1. prove `sourceOf` against `Written.lean` as I did the reader. About 250 lines (INFERENCE): the rules are there, and it is a smaller reader without states;
2. or, cheaper: let `textcheck4` compare the program of its `Source` with the one that the proved reader hands over, and refuse if they differ. Some 20 lines, no proof about `sourceOf` at all.

**One thing in the way that nobody had written down: the definitions stand in another order.** The text theorem numbers them with the entry first and the others by name; the reader numbers them as the file has them. For 7 of the shelf's 15 programs, 08 to 14, and for the ten of edition 4 in `E4-shelf/data`, these are *different programs*, and `=` between them is false. It does no harm, and that is now proved: `Reorder.same_runs` and `runs_back` (`LoomE4/Reorder.lean`): the same events, prices, balances and end; only a failure names its definition by its number, which is renumbered. In edition 4's own set 889 of 891 documents have the same order, so tests on it hardly touch this.

## What remains between a file and an accepted C text

| | |
|---|---|
| `sourceOf`, for every document | open, see above |
| that the text carries this document's digest | `text-theorem-six` says that it compares it now; I didn't read that |
| the 26 suppositions on the C compiler and the runtime | believed, tried |
| that the runtime reads the *start* as the reader does. It gets the document too, for the input and the allowance | believed: `taken` with this offer. **A third reader**, in C; nothing here speaks of it |
| the emitter | need not be believed: the check judges its text |

I built `Text.Real` of text-theorem-five on the changed reader (53 s); its own audit and planted faults were NOT RUN again.
