# Where it should live, and what may be said of it

**PROPOSED: `contrib/text-checker/`**, beside `record-diff`, with `checker.py`, `test_checker.py`, `holes/` and a README of the words below. Not under `compiler/`: nothing there may depend on it, and no gate may count a yes as a pass. Not before somebody has read my 32 lines.

Is it worth having? INFERENCE: yes, as a second opinion. It finds in milliseconds, without a C compiler, a wrong text that a test must happen to run into. But every reading so far found wrong yeses, so what it is good for is finding faults, not for vouching.

## The sentence beside it

> Reads the C text that the compiler of edition 3 wrote for a program without rules, and a start that the evaluator has admitted for the same observer. A yes comes with the whole record that the run must print, if the runtime in `compiler/m2/runtime`, the C compiler and the machine do what the file assumes. A no says nothing about the program. It is not proved, and nothing relies on it.

What must not be said:

- "proved", "verified" or "trusted";
- "checks the compiler": it checks one text with one start, and an arm that this start doesn't take may name wrong cells;
- "to read in an afternoon". It has 808 lines, but 58 KB, and many lines hold ten statements. INFERENCE: a careful reader needs days, and the three readers who had the runtime beside them found what the two who had the file alone couldn't.

**It must be told about changes.** The file names no version of the runtime it assumes. PROPOSED: a line in the README with the Git name of `compiler/m2/runtime` (`beb58f4` on main), and a test that compares it, so that a change of the runtime asks for a new reading. Edition 4 is refused already, by its profile.

## What a program with rules would need

239 of the 1,443 stored texts have rules, 6 of the 24 inputs of the shelf too: all get a no today. SOURCE for the parts is `a1_rules.h` and the emitter's text; the sizes are INFERENCE.

| Part | What |
|---|---|
| Tables | `tags_N`, `heads_N`, `ruled`, the row `RULES` with its number of parameters in `choice` and of rules in `alternative`; all of `valid_rules` from the start, not in part |
| Source | the binders `f.rK.x`, patterns into tags from outside to inside, the encoding of rules in the digest |
| Body | `b=a1_match(...)`, one branch for each rule, and the releases of a head's variables from last to first, also before a jump |
| Machine | the search: first rule that fits, reads down each argument, variables that become owners; tickets for them in the capacities |
| Record | the line `rule-selection` with rejected rules, reasons and bindings, also the `unreached` one when the call can't be paid; the source of a read of a head's variable |
| The end | a call that no rule matches: a result `failure` that waits in tuples, cases and subjects. Today's machine has no such value |

About 200 lines more, in the present style. I would first split what is there: reading the text, the source, the body, the machine, the printer. Then rules are one more case in each, and each part can be read by itself. The machine and the printer, some 430 lines, are a third evaluator in Python; the first half alone, "this text is the emitter's text for this program", already refuses 23 of the 25 holes (24 and 25 are limits of the run) and needs no steps, no margin and no admitted start. It must then demand the emitter's own cells: today a clash of cells on the path that is taken is found by the machine alone. PROPOSED: make that half a file of its own, and add rules there first.
