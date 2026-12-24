# 4. The doubtful sentences of the page

SOURCE for what stands on the page and what the programs do. The new words are PROPOSED. They are one patch, [page/11-page-words.patch](page/11-page-words.patch), **off by default**: five places, in EDITION.md and MEMBERS.md. No price, answer, record, exit or program changes with them.

**Found by both parts: one sentence, the first.** "For any other limit no order is fixed" (A: which comes first at the same call, the limit or a refusal for work; B: contract 114 does fix an order). The others were found by one part each.

| | Sentence today | Found by | Smallest start | New words | What every evaluator and program does already | What changes for whom |
|---|---|---|---|---|---|---|
| 1 | E4-e: "For any other limit no order is fixed." | **both** | `d(p) = ⟨d(p)⟩`, room for 64 open calls, no work left for the next, or a stop ordered at its `hold` | before it: "The bound on open calls is met only at a call. It comes after a refusal of that call and after a stop ordered before its quote or at its `hold`, and before its Commit. `memory guard` doesn't come before a stop ordered at `hold` of the same event." | our compiled programs: the three starts `64-open-…` of the set; `calls-ordered` and `calls-late` of `a4_ends`. `memory guard`: every request for storage refused in turn at 16 kinds of event with an ordered `hold`, 2,030 runs, never there ([checks/order.py](checks/order.py)). Evaluators have neither limit | whoever writes a compiler loses a freedom that the contract never gave. See below |
| 2 | E4-e: "If the event is refused before the chosen `hold` or `commit` …" says nothing of `before-quote` | B | `d(p) = p`, W = 0, a stop before the quote of the entry | "A stop before the quote comes before every refusal of its event, the certified one too." | the `meets-…-before-…` starts: evaluator, compiled programs, Lean, and B's two evaluators made from the page | nobody |
| 3 | E4-e, row `commit`: doesn't say that the result isn't shown | B | `d(p) = p`, a stop at `commit` of the read | "The run ends here, also if this was its last event or a call that no rule fits: the projection has the cause, and neither `result` nor `failure`." | the same, with `meets-ruled-call-commit-no-rule` (no compiled image for that one) | nobody |
| 4 | MEMBERS: an event is "stopped by the schedule"; `after` is "of the schedule" | B | any `stack guard` | "or by one of two limits of the build"; "for a stop of the build `hold`" | both guards write `hold` | nobody |
| 5 | E4-e: "There is one exception." Its neighbour speaks of refusals, so to what? | A | – | "The record ends before the limit and says nothing of it, with one exception." | – | nobody |

**Why 1 is more than a doubt.** `two-reasons` writes that a program which tells its limit at a refused call "is told 'incomplete' there, and never 'different'". That isn't so. I gave our judges such a run ([checks/refused.py](checks/refused.py)):

| The call at the limit is | Runner of the set | `stream_compare.py` |
|---|---|---|
| refused for work | **established mismatch** | **established mismatch** |
| stopped before its quote, by order | **established mismatch** | **established mismatch** |
| stopped at `hold`, by order, with another cause | incomplete | incomplete |

So the page allows today what our own judges call a difference. **My lean (PROPOSED): take the patch**, for this sentence alone. If it is not taken, the page and the set disagree in a case that none of our programs reaches.

**A question for the owner, since a mend would change a judge:** shall a program that tells its limit on open calls at a call where the start orders a stop at `hold` be called a difference, where the judges now say "incomplete"? With the patch the page would say "a difference" by the letter, but it also lets a judge claim less, so nothing has to change tonight.

**A reader who had only the page** (a subagent, with the mended page and twelve questions) gave the intended answer to all twelve, exits and verdicts. I had not written the intended answers down beforehand. It changed the words of 5: my first wording spoke only of what the record says, and not of the lines after the limit. That reader saw the wording before this last change; the last wording was read by nobody but me.

**Left as they are.** From that reader, older than all of this, none on an exit or an answer: MEMBERS calls the projection "the last line of every run that entered", which an incomplete run hasn't; "can be told" leaves open whether a program *must* write the stop; with exit 0 and a right beginning E4-e says "incomplete" and E4-f "a difference", and E4-f is the one that our judges follow. From A and B: nothing left that both saw.
