# The edition 4 part, read by somebody else

Written 2026-12-24T23:38:29Z. SOURCE = read or run here, unless marked. Read at aeb2a378: `Assumed`, `Source`, `CText`, `Tree`, `Beside`, `Right`, `Model`, against [01-blind.md](01-blind.md) and the C text.

**It holds, with one supposition changed.** `r_hand` was false of the real runtime. The proof doesn't need the false part; the sentence is now weaker and everything is proved again.

## The five places

| | Against my list | True in every reachable state? |
|---|---|---|
| `At.over` | T2 to T4, H3: the driver goes on if the definition gave true and a call is handed over. Where no way fits, C calls `a1_lost`; `At` then has no rule, and the proof must show that this doesn't occur. That is the safe side | yes |
| `c_follow` | H6, H7: new empty frame, `pass` and the frames below untouched | yes |
| `r_hand` | H2. **It said that `pass` then holds the new arguments *and nothing else*.** `a1_receive` doesn't empty the array. After f(a,b) has handed over to g(c), `pass[1]` still has b's old cell, whose block may be freed | **no: 171 of 615 hand-overs** ([trial](trial/RESULT.md), 2). Now it speaks of the filled places only. Nobody reads the others: poison there changed nothing in 108 programs |
| `r_receive` | H3: argument 0 takes the call that was handed over. It is unconditional (`true`), though the C function can find a wrong entry; the layout excludes that | yes |
| `r_exit` | exit 0 excludes every limit. Each way out with false sets `fault`, `resource` or `transport_stop`, or is the guard without `controlled`; `m1_program_run` turns all four into 2 or 3 | yes |

`c_enter` had the same word "exactly" about `pass`; it is changed in the same way.

| `Source` | |
|---|---|
| `finished` | T5, T6: `a1_tail`, all but the arguments emptied, `a1_hand`, `return true`; never in `root` (T7) |
| `viaOf` | T2: a definition that hands anything over is called through a driver, any other directly |
| `driven` | T1, T3: each way goes to the definition of its row; whatever that one hands over has a way in the same driver; the array has room for the row of each way; no two drivers have one number. **The room must be checked here:** at run time an array that is too small is a write past its end, which no line of the runtime sees |

**Can a machine have all properties?** Yes: `model_assumed` proves it for a family of machines, and `strong` ends every accepted text with exit 0. With the changes here and one property more it is proved again. The machine shows that the properties don't contradict each other, not that they are true: `r_hand` was satisfiable and false.

## Where it says less than it seems

1. **The arithmetic is supposed, not proved.** `r_step` says of *each single payment* that its price and its value are those of the edition's table. So for the seven new operations the long product, the division and the shifts of `a4_nat.c` all stand inside one supposition. The old sentence lists the operations and then speaks of "26 things"; a reader takes it that the compiled division is proved right. What is proved is that the text asks for the right step on the right values in the right order.
2. **"Takes" was a word without a meaning.** Now it has one ([03-begins.md](03-begins.md)).
3. **The record** is what the lines *say*: site, visit, row and price of each payment, balances, end. That the bytes say it is part of `r_step` and `r_project`. Activations, names of values and origins aren't in it.

## The three weaker suppositions

**"Or the runtime notices, and the exit isn't 0" hides no case in which nobody notices.** Each `return false` of `a1_open`, `a1_return` and `a1_jump` (and of `a1_hand`) sets `fault`, thus exit 2: table in [trial/RESULT.md](trial/RESULT.md), 1. There is even a second net: 13 functions that I let give up *without a word* ended with exit 2 in all 463 cases, since `root` then finds neither a stop nor a value.
The danger lies in the other half of the sentence: the function gives true and the state is wrong. Of 352 such runs 75 ended with exit 0 and another record. The sentence doesn't hide it; it supposes that this doesn't happen.

## The public sentence, word by word

| Old words | The theorem | |
|---|---|---|
| "programs without rules" | now with rules, if one rule fits every call | wider |
| "and the seven operations ..." | the table gives price and value, by supposition | **must be said** |
| "a start of this program that the language admits" | input and plan needn't be asked for: a run begins only if they are admitted, `begun_admitted` | falls away |
| "and the run begins (a start can also be answered by a mere report)" | the last line tells | replaced by what one sees |
| "exactly the payments, the balances and the end" | `outcome` | right |
| "or it doesn't end with exit 0" | right. **Exit 0 must stay:** a run that meets the limit of nested calls also closes with a `public-projection` line, and exits with 3 | right |
| "26 things ... tried" | 27 and 3 | |
| "not proved: ... the digest" | `textcheck` compares it now | falls away |

The new sentence stands in [REPORT.md](REPORT.md).
