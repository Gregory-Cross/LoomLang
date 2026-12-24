# Two more writers

Two fresh subagents, one told to be a mathematician who has never programmed, one a daily user of Python. Each had only `WRITE-TEXT.md`, the [task](trial/TASK.md) and a command that ran a text; they wrote both programs before running anything. D: how many divisors n has. F: where a value first stands in a tuple. Their notes: [m](trial/m/STOPS.md), [p](trial/p/STOPS.md).

| | mathematician | Python |
|---|---:|---:|
| Both programs right at the first run | yes | yes |
| On 15 + 15 inputs of mine (SOURCE: [results/trial.txt](results/trial.txt)) | 30 right | 30 right |
| Refusals met | 0 | 0 |
| Places where they stopped to think | 18 | 12 |

**This flatters the page.** Both are language models that have seen many programs, whatever part they play. Neither met a refusal, so nothing was learnt about the messages. The counts of stops are their own. No person has written with the form yet.

## Where they stopped

| Place | who | What I did in [mend/2-pages.patch](mend/2-pages.patch) |
|---|---|---|
| **The grant.** The page says 100 to 200 work a round. D takes 210 to 245 (m) and about 218 (p). 36 rounds × 200 = 7,200 would have run out; both had rounded up | both | now "100 to 250 work and 10 to 20 construction; a grant that is too large does no harm" |
| No figure at all for construction, and the word is explained only near the end | both | as above; the word is still explained late |
| "Add 1 if it divides." One used a `let` with an `if`, the other wrote the call twice | both | one line shows it |
| Wanted `main(<t, k>) = …` | m | the page now says no; wished for, see [the grammar](03-GRAMMAR.md) |
| Is `divmod(n, i)[1]` allowed? What does division by 0 give? | m, p | both said now |
| What stands below a guard: does it run when the guard holds? | p | said now |
| May the line `edition 4` stand below a remark? | both | yes; it says "at the top", and the place doesn't matter |
| May a call be an operand of `+`? | m | yes; not added |
| `input` is a parameter in `main(input)` and also the word of a line | both | nothing. A better name in the example would do |
| `option.0` or `option.0(<>)` as answer | both | the page had it, they found it |
| "JSON", "document", "record.jsonl", the box with `python3` | m | nothing. For such a reader the playground is the place, not a command line |
| `%`, `for`, `return None`, `found += 1` out of habit | p | none led astray |

The mended page has had no fresh reader.
