# The public sentence and the suppositions of text-theorem-four

Written 2026-12-24T22:01:09Z. Read: `Assumed.lean`, `Source.lean`, `CText.lean`, `Beside.lean`, `Right.lean`, `Model.lean` at 13c3460c. SOURCE = read there or run here; INFERENCE and PROPOSED are marked.

**The proof is right and the theorem says what `Right` says.** I found no supposition that is false of the real runtime on a text that is accepted and whose run begins. The sentence for the public promises more than the theorem in five places. One of them matters: **exit 0 alone doesn't say that there was a run.**

## Word by word

| The sentence | The theorem | Does the sentence promise more? |
|---|---|---|
| "if a small checking program, whose yes is proved in Lean to be enough, accepts the C text" | `accepts D text p = true`, computed by the kernel for 14 texts, by compiled Lean for the others | No. But **p isn't the document**: `textcheck` makes p from the JSON by a reader of its own, and nothing is proved about that |
| "the C text that the compiler wrote" | any text that is accepted | No, it promises less |
| "that text, run on any input, any allowance and any planned interruption that the language admits" | "... **and that the computer takes**": `M.taken text o`, a word without any supposition that says when it holds | **Yes.** A start that is only *reported* ends with exit 0 and no run. The language does so for the starts that it refuses. If the runtime did it for one that the language admits, the sentence would be false and the theorem would still hold. SOURCE, run: with the unchanged text of `sum` three kinds of reported start end with exit 0 ([reader/reports.log](reader/reports.log)) |
| the same | the offer has the program's literals (`Has`), and is the one for this text | **Yes, slightly.** A text that carries another program's digest is accepted ([wrong-1](03-reader.md)). The runtime then takes that other program's starts, and the theorem speaks of p |
| "run" | on a machine with `M.depth = D`, the D of the check | **Yes.** The sentence doesn't say that the build must have the 64 frames that the check was told. Mended below: the condition isn't needed |
| "reports exactly the payments, the balances and the end" | `Memory.record`: site, visit, row, work and construction of each payment, the two balances, the end | **Yes, slightly.** Of the other things in a record (activation, names of values, origins, the lines of a `let` and of a choice) nothing is said. And `record` is a name for what the lines say: **no definition in Lean reads bytes.** That `a1_step` "sends the line that says this event" is a supposition |
| "or its last line says that calls were nested too deep for this build" | `guard = true` | No. The theorem says more: if a *plan* ordered a stop with the same word, the record is right |
| "or it doesn't end with exit 0" | `M.exit text o = 0` as a condition | No. It includes that the run crashes or never ends |
| "25 things ... tried" | 25 fields of `Assumed` | No. But it isn't 25 small things: `r_step` has every price and every value |

**The sentence as it may stand today for edition 3, with the change below (PROPOSED):**

> For Loom programs without rules, made of any number of definitions that call each other and themselves, of literals, `let`, addition, subtraction, comparison, tuples, cases and choices: if a small checking program, whose yes is proved in Lean to be enough, accepts a C text for such a program, and that text is run on a start of this program that the language admits, with any allowance and any planned interruption, **and the run begins (a start can also be answered by a mere report)**, then its record has exactly the payments, the balances and the end that the language prescribes; or its last line says that calls were nested too deep for this build; or it doesn't end with exit 0. This supposes, by name, 25 things about the C compiler and the runtime library that were tried and aren't proved. Not proved either: the way from the document to the program that is checked, and that the text carries this program's digest.

## The suppositions

**Can a machine have them all? Yes, SOURCE.** `model_assumed` proves it for a family of machines, and `strong` takes every offer and ends every accepted text with exit 0 (first `example` that says so in `Audit.lean`). I read `Model.lean` with one question: does `taken`, `At` or `exit` make something hold for want of a case? No: `taken` is always true there, and `exec` computes whole runs of the texts. The machine with `deep := 64` is the one that refuses calls as the real build does.

| | True of the runtime in every state to which a text leads? | How I know |
|---|---|---|
| `Machine.At` | A definition. It is C's meaning of the block, the chain and the return. It has no rule for a state in which C could do two things | read |
| `c_enter` | Yes | 10,002 calls, own harness |
| `c_leave` | Yes | 10,002 returns, true and false ones |
| `c_run` | Yes; too little C stack is the "limit" on its left | read; a crash gives no exit 0 |
| `r_call` | Yes. **My blind list was wrong here:** with a plan for `hold` at a call in the last frame I had expected the guard to win. The plan wins, as `pay` says | 15,406 calls; all orders of plan, work and guard at depths 1, 2, 3, 64 |
| `r_return`, `r_jump` | Yes, but they say it **unconditionally**: the C functions check their own account (ticket, set, producer) and could set a fault. That they never do rests on the emitter's order of lines and isn't seen in the sentence | 3,772 and 3,671, no fault |
| `r_open` | Yes, but only since `accepts` compares the tables with D | 16,949; with one place less it gives false, exit 2 |

The numbers are SOURCE from [trial/RESULT.md](trial/RESULT.md): a harness in C that predicts the whole state (frames, cells, balances, visits, open sets), made by a subagent that was told not to open the old checking scripts. 1,195,468 checks, no difference, 23 of 23 planted faults seen. I repeated it with 5 frames (52,401 checks) and planted one of my own (for edition 4), which was seen.

**New against the old trials:** the edge of the tables *is* reached. With id(id(id x)) the emitter's number of open sets is needed exactly, and one less fails, also with 64 frames. text-theorem-four had it as "not reached". SOURCE, [trial/logs/e3-edge.txt](trial/logs/e3-edge.txt).

## Which I would weaken, and did

**1. `r_open`: "or a limit is met".** A full table gives false, sets `r->fault` and ends with exit 2. With this the theorem needs no word about frames: `Right` loses its D, `Machine` its `depth`, and the text holds for **every** build, whatever its limit of nested calls is. The check of the tables stays in `accepts` for edition 3, but nothing rests on it.

**2. `r_return` and `r_jump`: "or a fault, which counts as a limit".** Then the theorem no longer supposes that the runtime's account of owners is never broken, only that the runtime ends with an exit other than 0 *if it finds it broken*. That is one line of `m1_program_run`: `if (r.fault) status=M1_INVALID`.

Both are done and proved: [e3/E3-text.patch](e3/E3-text.patch) takes the place of the patch at 13c3460c; [e3/changes.diff](e3/changes.diff) is what differs. The build has no warning, the audit passes, 700 theorems on Lean's three axioms. Three new example machines meet a limit just there. Also new: a table size must be below 2^63 (a text with 2^64+1 tickets was accepted).

**Not weakened, INFERENCE:** the same could be done for `r_receive`, `r_release` and `r_move`. For the first two it needs one more way out of a function (`return false` at once).
