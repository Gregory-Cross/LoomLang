# The rule on refusals

**Verdict: the rule is right, and all judges do just this.** Three sentences on two pages needed a mend. No verdict of a judge changes.

| Question | Answer |
|---|---|
| Is the sentence clear? | Nearly. "Begins with `refused:`" decides every case if one compares bytes, but the page didn't say so. Python's text mode also ends a line at CR, and a shell on Windows can write UTF-16. Mend 2 says it in one sentence |
| Is every ending covered? | One wasn't: a refusal that is due and comes with exit 1 or 3. The page spoke only of exit 0 and 2. All judges say incomplete; now the page does too (mend 2) |
| Do all judges do just this? | Yes. SOURCE: 37 cases on standard error and 7 mixed endings, written from the page, against `run.py`, `a1_compare` and `stream_compare`: 0 wrong ([results/edges.txt](results/edges.txt)). `a4_set.py` is stricter, for our own images alone |
| Do all our programs keep it? | Those of edition 4 yes. **The evaluator in Rust doesn't**, and the set's README said it did (below) |

## The edges

| Standard error, with exit 2 and no output | Counts as a refusal |
|---|---|
| CR LF at the end; no end of line; nothing after the colon; a NUL or bytes that are no text behind it | yes |
| the line comes second, after a note, after bytes that are no text, or before a crash report | yes |
| `Refused:`, `REFUSED:`; a blank, tab, quotation mark, NUL or U+FEFF before the word; `refused :`; `refused` alone | no |
| UTF-16, with or without a mark | no |
| CR alone, form feed, vertical tab, 0x85 or U+2028 before the word | no: only LF ends a line |
| Reports of Python, Java, Go, OCaml and Rust | no |
| **`program: out of memory` from a C program of that name; `reader: error: unrecognized arguments` from Python's argparse in a program called `reader`** | **yes, wrongly.** No judge can know it. JUDGES.md of the delivery names the first. Nobody here has such a program |

## How our programs end

| Program | Ending | Exit, words |
|---|---|---|
| our evaluator | refusal, also of 8,000,001 bytes and of a walk above 100,000 entries | 2, `program: ...` |
| | wrong key, wrong observer | 1, `command: ...` |
| | too few or too many arguments, a wrong byte count, input shorter or longer than it | 2, `Fatal error: exception Invalid_argument(...)`: no answer |
| | no storage at the start | 2, `Fatal error: exception Out_of_memory`, or a signal: no answer |
| | its limit on digits | 4, `program: limit of this build: ...`: no answer, since the exit isn't 2 |
| a compiled program | screen, several grounds, catalogue, schedule | 2, `refused: ...`, then `m1 child: ...` |
| | another subject, profile or observer; empty input; no LF | 2, `m1 child: ...` alone: no answer |
| | **an offer that was cut, or has another format** | 2, `refused: invalid M1-offer-1 envelope`, **though the maker of the offer is at fault and not the document**. An image can't tell the two apart. The comparers bind the offer, so nothing is judged wrongly |
| the evaluator in Rust (edition 3) | refusal by the reader or the document | 2, `reader:` or `document:` |
| | **several grounds, an analysis as an operand, the walk** | 2, `grounds: 2 independent grounds`, `operand: ...`, `walk: ...`: **by the rule no refusal** |

The delivery ran the Rust evaluator over edition 4's documents alone. It turns those away at the profile, before it counts grounds, so the other words never came up. SOURCE: a start of edition 3 without `W` and without its handle shows them (`checks/edge.py`). No judge of edition 4 meets it. **Whoever teaches it edition 4 must put `refused:` before these three.**

## What a stranger would get wrong

1. PowerShell 5.1 as the wrapper: a message sent through `>` or `Write-Error` is UTF-16 or has other words before it.
2. A log library that puts the time or `ERROR` before each line.
3. Exit 1 for a refusal, as most languages do for an error. The runner says incomplete and names exit 2.
4. `Refused:` with a capital letter. The runner's message quotes the right word.
5. A name like `reader` for the program itself, together with a library that says `reader: error:` on a wrong option.
