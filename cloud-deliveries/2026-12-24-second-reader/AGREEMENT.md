# Is a failure that both sides show an agreement?

Written 2026-12-24T11:40:11Z.

**PROPOSED: yes, an agreement.** Same exit 0, same bytes: the ending is as whole as a result. The comparer of long runs has to change, nothing else.

| Place | Says | |
|---|---|---|
| DESIGN.md 8.10 | the compiled run agrees when the requests are the same and the outcome is "the same failure with an equal payload, or a result ..." | SOURCE |
| `docs/spec/evaluator/COMPARISON.md`, first SOURCE paragraph | "Agreement: established only when both runs have returned **or ended in corresponding failures** and all requirements have been checked"; a run is *finished* when it returned or failed | SOURCE |
| edition 4, E4-e | exit 0 for a result, an unmatched call, a refusal and an interruption alike | SOURCE |
| edition 4, E4-f | "a run that ends in a **stop**, ordered or not, is never agreement for them". A failure is no stop: MEMBERS.md, "A call that no rule matches is no stop" | SOURCE |
| `compiler/m2/CONFORMANCE.md` | speaks of stack stops and allowance cuts, which aren't agreement. **It doesn't name a failure** | SOURCE |
| `compiler/m2/a1_compare.py`, `unfinished` | looks only for a stop in the last event, so a whole failure is agreement | SOURCE |
| `compiler/m2/development/stream_compare.py`, `Ending.result` | "a stop, a failure or a report is none" | SOURCE |

So the first comparer follows the design and the second is too strict. E4-f lets a judge claim less, so the second breaks no rule; but then two tools give two answers for the same bytes.

**Why the other answer is worse:** a stop leaves open what would have come next, and equal bytes settle only a beginning. After a failure nothing comes next. If it were no agreement, a program that is right to fail could never be shown right.

**The other two ways out:** calling it incomplete in both tools contradicts DESIGN 8.10; a third verdict, "agreement on a failure", says nothing that the frozen row doesn't say already.

## The patch

[AGREEMENT.patch](AGREEMENT.patch), 9 lines more and 5 less, in the comparer and its test. It applies to edition 4's series with or without part A.

- A failure now counts, a stop and a report still don't. The test of evidence has the new name "ended with a result or a failure, not a stop"; no other file has the old name.
- A long row still needs a result: `long_rows.py` asks for that itself, and it goes on doing so.
- RUN: `stream_compare_test.py` and `long_rows_test.py` pass. The changed test with the old comparer: 7 failures. With a comparer that lets a stop count too: 4 failures. NOT RUN: a real pair of runs, which needs Windows.

## What it doesn't do

`machine/a1_emit.py`, `completed`, still refuses a frozen row that ends in a failure ("ending of a later edition"), so `a1_compare.py` has never had to judge one. That needs a word of its own beside "return" in `completed` and `ENDINGS`, and belongs to the patch that freezes the first such row.
