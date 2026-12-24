# 7. What the checker can't see

An accept is a sentence about the C text. Between it and a record stand:

| | What | Who looks at it today |
|---|---|---|
| 1 | **The runtime.** K1 to K21 are assumed | tests, see RUNTIME.md. The next thing to prove |
| 2 | **The C compiler and the linker.** An accepted text can become wrong machine code | `check_image.py` compares the code with the plan, for the pinned compiler |
| 3 | **The build's settings.** The text needs the prefix `LOOM_A1`, `LOOM_A2`, `LOOM_A3`, one `a1.h`, `A1_DEPTH` 64, no planted fault. The checker gets the text without the prefix | `production_profile.py` |
| 4 | **The C stack.** 64 frames must fit. The checker counts cells, not bytes | the bound in `a1_bundle.py` |
| 5 | **Memory running out.** The run stops with `memory guard`, exit 3. Records then end early | the runtime's own account |
| 6 | **A line over 4,000,000 bytes.** The runtime stops with "record bytes". The evaluator has no such limit | nobody has to: the exit says it |
| 7 | **Numbers beyond a machine word:** 2^62 events or visits, a price sum over 2^64 | the runtime faults |
| 8 | **The operating system:** a pipe that breaks, a process that is killed, a file that another program changes | exit and digests |
| 9 | **The machine:** a bit that flips | nobody |
| 10 | **The evaluator.** "The evaluator's record" is what is reproduced. If the evaluator errs, so does the text | the Lean text, the second evaluator |
| 11 | **The start.** The reader has accepted it. The checker refuses many bad starts, but doesn't promise to | the reader |
| 12 | **The checker itself,** about 400 lines of Python, and Python | 76 faults, an attack ([ATTACK.md](ATTACK.md)); a second reader: not yet |

It also doesn't look at: the order in which a stop empties the cells (no record shows it; the emitter's check asks for it), and the words of diagnostics beyond their form.
