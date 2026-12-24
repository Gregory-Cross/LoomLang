# Sentence 3: exits other than 0 and 2 where a refusal is due

> Nor does any exit other than 0 and 2, also where a refusal is due. (E4-f: such a run gives no answer.)

**PROPOSED: keep it.** It decides one case that no other sentence of the page decides: a program that ends in an orderly way with exit 1, with or without the words `refused: x`, where the document must be refused. Without it one could defend *difference* as well as *incomplete*. All other cases below are settled already: a crash and a lack of storage "give no answer", a limit takes "neither 0 nor 2", a wrong record of bytes is a difference.

SOURCE = run on Linux by a subagent of this session, unless "read" stands there. Windows, the launcher and the gate: NOT RUN.

## Which of our programs can end so

"Due" = it can happen on a document that must be refused.

| Program | Exit | When | Due |
|---|---|---|---|
| our evaluator | 1 | the command names a wrong observer, or a wrong key | yes: the observer is checked before the document is read |
| | 3 | the record can't be written | not reached for a refused document |
| | 4 | the limit on digits, `program: limit of this build` | no: it comes at an event only |
| | 5 | standard error is closed or full, so the words can't be written | yes |
| | a signal; 127 | out of memory (4 million numbers in 256 MB); a stack of 16 KB; no memory to load it | yes |
| a compiled program | 3 | no storage for the document, the offer or the catalogue; a frame that is too long; no ready pipe | yes: 200,000 more pool entries at 48 MB |
| | 4 | planted builds only (read) | no |
| | a signal | a stack of 8 KB | yes |
| the writer `a1_bundle.py` | 1 | it refuses a wrong document with a traceback | yes, if somebody counts writer and image as one build |
| the evaluator in Rust (edition 3) | 1, 3, a signal | a wrong option; its own limits; memory | 1 and the signal yes |
| `linux-quickstart.py`, `stream-loop.py`, `run_sheet.py` | 1; 3 | they have exits of their own | they start a build and are none |

**With exit 2 and no word of refusal** our evaluator can end too: `Fatal error: exception Stack overflow` for a tuple of 176,000 slots or more in a document that must be refused, at the usual stack of 8 MB on Linux. That is the sentence before this one: no answer.

On Windows a crash is an exit such as 3221225477 (INFERENCE; given to the judges by hand here).

## What each judge says when a refusal is due

| Run | `tests/run.py` | `a1_compare.py`: conclusion · comparison | `a4_set.py` |
|---|---|---|---|
| exit 1, `refused: x` or no words | incomplete, "exit 1 where exit 2 is due" | none · harness failure | **DIFFERENT** |
| exit 3 with the words of a known limit | incomplete | incomplete · incomplete | **DIFFERENT** |
| exit 3 or 4, other words or none | incomplete | incomplete · **established mismatch** | **DIFFERENT** |
| a signal, 3221225477 | incomplete | none · harness failure | **DIFFERENT** |
| exit 1 with bytes of output | different | established mismatch | DIFFERENT |
| exit 0, nothing | different | established mismatch | DIFFERENT |
| exit 2, `refused: x` | match | incomplete or agreement, by the words | refused |

- `stream_compare.py` gets no document that must be refused, and E4-f says so. The gate judges the offer before a program runs. `long_rows.py` takes only right records (both read).
- **No judge ever counts such a run as agreement.** Two say more than the page: `a4_set.py`, which judges only our own images, and one member of `a1_compare.py`. Both end as a failure in either case. PROPOSED, after the freeze: say *incomplete* there too.
- Edition 3's runner calls all of these a fault. For `a4-pair` this page holds.
- `broken_off_test.py` has no row with exit 1, a crash or exit 0 where a refusal is due; `run_test.py` has one with exit 3. PROPOSED: three rows.

## Does it say too much?

No wrong match and no wrong difference comes from it. A wrapper that turns each failure into exit 1 makes a right refusal incomplete; the runner names the exit, so its author finds it. The page speaks of the exit that arrives.

## Without it

[no-third/README.md](no-third/README.md)

## A small fault beside it

`linux-quickstart.py` and `stream-loop.py` take every exit 2 as a refusal: on that big tuple they print `Refused: Fatal error: exception Stack overflow`. Main has it already; not mended here.
